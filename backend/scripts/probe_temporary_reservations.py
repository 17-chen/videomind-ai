"""Active local-mount probe; writes only a fresh, private probe subdirectory.

No application configuration, database, existing registry or business file is
changed. Run in the same UID/mount namespace as the intended API or Worker.
"""

import argparse
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys
from uuid import uuid4

from app.services import temporary_reservations as reservations

MARKER = b'VideoMind synthetic mount probe\n'
WORKER_COMMAND = [sys.executable, '-c', 'from scripts.probe_temporary_reservations import _worker; _worker()']


def _frame(value):
    print(json.dumps(value), flush=True)


def _worker():
    request = json.loads(sys.stdin.readline(4096))
    root, output = Path(request['registry']), Path(request['output'])
    reservations.settings.media_reservation_dir = str(root)
    reservations.settings.min_media_free_space_mb = 0
    mode = request['mode']
    if mode == 'audit':
        with reservations.reserve_temporary_space(output, 1):
            descriptor = reservations._open_root(root)
            lock = None
            try:
                lock = reservations._open_record(descriptor, '.lock', os.O_RDONLY)
                with reservations._admission_lock(lock):
                    active = reservations._active_bytes(descriptor, os.fstat(descriptor).st_dev)
            finally:
                if lock is not None:
                    os.close(lock)
                os.close(descriptor)
        _frame({'active_bytes': active})
        return
    if mode == 'hold':
        with reservations.reserve_temporary_space(output, 1):
            _frame({'ready': True})
            sys.stdin.readline(128)  # EOF also releases after controller exit.
        _frame({'released': True})
        return
    if mode != 'inherit':
        raise ValueError('Invalid probe mode')
    child = None
    try:
        with reservations.reserve_temporary_space(output, 1):
            child = subprocess.Popen(
                [sys.executable, '-c', 'import sys; print("ready", flush=True); sys.stdin.read()'],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                pass_fds=reservations.reservation_descriptors(),
            )
            if child.stdout.readline(128) != b'ready\n':
                raise ValueError('Inherited child did not start')
        # The owner context is CLOSED here. Only the child retains the lease.
        _frame({'ready': True})
        sys.stdin.readline(128)
        child.communicate(input=b'finish', timeout=5)
        if child.returncode:
            raise ValueError('Inherited child failed')
        _frame({'released': True})
    finally:
        if child is not None and child.returncode is None:
            child.kill()
            child.communicate(timeout=5)


def _open_target(path):
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('Parent components are not supported')
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in path.parts[1:]:
            following = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = following
        return descriptor, path
    except BaseException:
        os.close(descriptor)
        raise


def _start(registry, output, mode):
    process = subprocess.Popen(WORKER_COMMAND, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        process.stdin.write((json.dumps({'registry': str(registry), 'output': str(output), 'mode': mode}) + '\n').encode())
        process.stdin.flush()
    except BaseException:
        _stop(process)
        raise
    return process


def _read(process, timeout):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        if not selector.select(timeout=timeout):
            raise TimeoutError('Probe worker did not respond')
    data = process.stdout.readline(1025)
    if not data.endswith(b'\n') or len(data) > 1024:
        raise ValueError('Invalid probe response')
    return json.loads(data)


def _stop(process):
    if process.returncode is None:
        # Never reap before stopping the owned group: its PID must not be reused.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=5)
    if process.stdin is not None:
        process.stdin.close()
    if process.stdout is not None:
        process.stdout.close()


def _finish(process, timeout):
    process.stdin.write(b'finish\n')
    process.stdin.flush()
    if _read(process, timeout) != {'released': True}:
        raise ValueError('Probe release failed')
    if process.wait(timeout=timeout):
        raise ValueError('Probe worker failed')


def _audit(registry, output, timeout, processes):
    process = _start(registry, output, 'audit')
    processes.append(process)
    result = _read(process, timeout)
    if process.wait(timeout=timeout):
        raise ValueError('Probe audit failed')
    return result


def _cleanup(target, name, probe, registry, output):
    # No recursive deletion: only owned, expected entries may be removed.
    if probe is None:
        os.rmdir(name, dir_fd=target)
        return
    parts = set(os.listdir(probe))
    if not parts <= {'registry', 'output'}:
        raise ValueError('Unexpected probe entries')
    if registry is not None:
        descriptors = []
        try:
            with os.scandir(registry) as entries:
                for entry in entries:
                    if len(descriptors) >= 16 or (entry.name != '.lock' and not re.fullmatch(r'reservation-[0-9a-f]{32}', entry.name)):
                        raise ValueError('Unexpected registry entry')
                    descriptor = reservations._open_record(registry, entry.name, os.O_RDONLY)
                    descriptors.append((entry.name, descriptor))
                    reservations.fcntl.flock(descriptor, reservations.fcntl.LOCK_EX | reservations.fcntl.LOCK_NB)
            for entry, _ in descriptors:
                os.unlink(entry, dir_fd=registry)
        finally:
            for _, descriptor in descriptors:
                os.close(descriptor)
    if output is not None:
        if not set(os.listdir(output)) <= {'keep'}:
            raise ValueError('Unexpected output entries')
        if 'keep' in os.listdir(output):
            descriptor = reservations._open_record(output, 'keep', os.O_RDONLY)
            try:
                if os.read(descriptor, 129) != MARKER:
                    raise ValueError('Synthetic marker changed')
                os.unlink('keep', dir_fd=output)
            finally:
                os.close(descriptor)
    for part in parts:
        os.rmdir(part, dir_fd=probe)
    os.rmdir(name, dir_fd=target)


def probe_mount(target_root, *, timeout=10):
    report = {'status': 'failed', 'checks': {}, 'probe_files_created': False,
              'cleanup_complete': True, 'configuration_changed': False}
    if sys.platform != 'linux' or reservations.fcntl is None:
        return {**report, 'reason': 'unsupported_platform'}
    if not 1 <= timeout <= 30:
        return {**report, 'reason': 'invalid_timeout'}
    target = probe = registry = output = None
    processes = []
    name = '.reservation-probe-' + uuid4().hex
    try:
        target, path = _open_target(target_root)
        os.mkdir(name, mode=0o700, dir_fd=target)
        report['probe_files_created'] = True
        probe = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=target)
        for part in ('registry', 'output'):
            os.mkdir(part, mode=0o700, dir_fd=probe)
        registry = os.open('registry', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=probe)
        output = os.open('output', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=probe)
        marker = os.open('keep', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=output)
        try:
            if os.write(marker, MARKER) != len(MARKER):
                raise OSError('Incomplete marker')
        finally:
            os.close(marker)
        registry_path, output_path = path / name / 'registry', path / name / 'output'
        holder = _start(registry_path, output_path, 'hold')
        processes.append(holder)
        if _read(holder, timeout) != {'ready': True} or _audit(registry_path, output_path, timeout, processes) != {'active_bytes': 2}:
            raise ValueError('Cross-process reservation not visible')
        report['checks']['cross_process_visibility'] = True
        _stop(holder)  # Actual abnormal exit, not a fake PID/age/lease clock.
        if _audit(registry_path, output_path, timeout, processes) != {'active_bytes': 1}:
            raise ValueError('Dead reservation not reclaimed')
        report['checks']['process_exit_recovery'] = True
        inherited = _start(registry_path, output_path, 'inherit')
        processes.append(inherited)
        if _read(inherited, timeout) != {'ready': True} or _audit(registry_path, output_path, timeout, processes) != {'active_bytes': 2}:
            raise ValueError('Inherited reservation not visible')
        report['checks']['inherited_descriptor_retention'] = True
        _finish(inherited, timeout)
        if _audit(registry_path, output_path, timeout, processes) != {'active_bytes': 1}:
            raise ValueError('Released reservation not reclaimed')
        report['checks']['release_recovery'] = True
        report['status'] = 'passed'
    except Exception:
        report['reason'] = 'mount_probe_failed' if report['probe_files_created'] else 'target_unavailable'
    finally:
        for process in processes:
            try:
                _stop(process)
            except Exception:
                report.update(status='failed', reason='probe_process_cleanup_failed', cleanup_complete=False)
        if report['probe_files_created'] and report['cleanup_complete']:
            try:
                _cleanup(target, name, probe, registry, output)
            except Exception:
                report.update(status='failed', reason='probe_file_cleanup_failed', cleanup_complete=False)
        for descriptor in (output, registry, probe, target):
            if descriptor is not None:
                os.close(descriptor)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target-root', type=Path, required=True, help='Existing intended media filesystem; creates only a fresh private probe directory')
    parser.add_argument('--timeout', type=int, choices=range(1, 31), default=10, help='Per-protocol-step seconds, 1-30; not a hard filesystem I/O deadline')
    args = parser.parse_args(argv)
    result = probe_mount(args.target_root, timeout=args.timeout)
    print(json.dumps(result, sort_keys=True))
    return 0 if result['status'] == 'passed' else 2


if __name__ == '__main__':
    raise SystemExit(main())
