"""Exercise reservation visibility and crash recovery on a fresh Docker volume."""

import argparse
import io
import json
from pathlib import Path
import selectors
import subprocess
import sys
import tarfile
from uuid import uuid4

SOURCE_FILES = (
    'app/core/config.py',
    'app/core/errors.py',
    'app/core/i18n.py',
    'app/core/logging.py',
    'app/services/temporary_storage.py',
    'app/services/temporary_reservations.py',
    'scripts/probe_temporary_reservations.py',
)


def source_archive():
    backend = Path(__file__).resolve().parents[1]
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode='w') as bundle:
        for name in SOURCE_FILES:
            bundle.add(backend / name, arcname=name, recursive=False)
    return archive.getvalue()


def docker(*args, data=None, check=True):
    return subprocess.run(
        ['docker', *args], input=data, capture_output=True, timeout=30, check=check,
    )


def probe(image):
    volume = 'videomind-reservation-smoke-' + uuid4().hex
    checks = {}
    containers = []
    holder = None
    created = False
    cleanup_complete = True

    def command(role, code):
        name = f'{volume}-{role}'
        containers.append(name)
        return [
            'docker', 'run', '-i', '--name', name, '--pull=never', '--network=none',
            '--read-only', '--mount', f'type=volume,src={volume},dst=/probe,volume-nocopy',
            '--workdir', '/probe', '--env', 'PYTHONDONTWRITEBYTECODE=1',
            '--entrypoint', 'python', image, '-c', code,
        ]

    def run(role, code, data=None):
        return subprocess.run(
            command(role, code), input=data, capture_output=True, timeout=30, check=True,
        ).stdout

    def request(mode):
        return (json.dumps({'registry': '/probe/registry', 'output': '/probe/output', 'mode': mode}) + '\n').encode()

    worker = 'from scripts.probe_temporary_reservations import _worker; _worker()'
    # Fix just the sampled free space for a deterministic admission boundary.
    # The volume, reservation records and cross-container locks remain real.
    admission = '''
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from app.services import temporary_reservations as reservations
reservations.settings.media_reservation_dir = '/probe/registry'
reservations.settings.min_media_free_space_mb = 0
with patch.object(reservations.shutil, 'disk_usage', return_value=SimpleNamespace(free=1)):
    try:
        with reservations.reserve_temporary_space(Path('/probe/output'), 1):
            print(json.dumps({'admitted': True}))
    except reservations.ApiError as exc:
        if exc.status_code != 507:
            raise
        print(json.dumps({'admitted': False}))
'''
    try:
        docker('volume', 'create', volume)
        created = True
        run('setup', '''
from pathlib import Path
import sys
import tarfile
with tarfile.open(fileobj=sys.stdin.buffer, mode='r|*') as bundle:
    bundle.extractall(filter='data')
from scripts.probe_temporary_reservations import MARKER
Path('registry').mkdir(mode=0o700)
Path('output').mkdir(mode=0o700)
Path('output/keep').write_bytes(MARKER)
''', source_archive())
        holder = subprocess.Popen(command('holder', worker), stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        holder.stdin.write(request('hold'))
        holder.stdin.flush()
        # The auditor container can only see the extra byte while the holder
        # is alive. Wait for its explicit ready frame before sampling.
        with selectors.DefaultSelector() as selector:
            selector.register(holder.stdout, selectors.EVENT_READ)
            if not selector.select(timeout=30) or holder.stdout.readline(128) != b'{"ready": true}\n':
                raise ValueError('Holder did not acquire a reservation')
        checks['cross_container_visibility'] = json.loads(run('audit', worker, request('audit'))) == {'active_bytes': 2}
        checks['competing_admission_denied'] = (
            json.loads(run('contender', admission)) == {'admitted': False}
        )
        docker('kill', '--signal', 'KILL', f'{volume}-holder')
        checks['holder_killed'] = holder.wait(timeout=10) == 137
        checks['recovered_after_container_exit'] = (
            json.loads(run('recovery', admission)) == {'admitted': True}
        )
        run('verify', '''
from pathlib import Path
from scripts.probe_temporary_reservations import MARKER
if Path('output/keep').read_bytes() != MARKER or set(Path('registry').iterdir()) != {Path('registry/.lock')}:
    raise ValueError('Unexpected marker or registry state')
''')
        checks['marker_preserved_and_registry_drained'] = True
    except (OSError, ValueError, subprocess.SubprocessError):
        checks['probe_completed'] = False
    finally:
        for name in reversed(containers):
            try:
                removal = docker('rm', '-f', name, check=False)
                if removal.returncode and b'No such container' not in removal.stderr:
                    cleanup_complete = False
            except (OSError, subprocess.SubprocessError):
                cleanup_complete = False
        if holder is not None:
            try:
                holder.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                holder.kill()
                holder.communicate()
                cleanup_complete = False
        if created:
            try:
                docker('volume', 'rm', volume)
            except (OSError, subprocess.SubprocessError):
                cleanup_complete = False
    return {'checks': checks, 'cleanup_complete': cleanup_complete,
            'status': 'passed' if checks and all(checks.values()) and cleanup_complete else 'failed'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True, help='Locally available VideoMind backend image with dependencies')
    args = parser.parse_args()
    if not args.image or args.image.startswith('-'):
        parser.error('Expected a local image reference')
    result = probe(args.image)
    print(json.dumps(result, sort_keys=True))
    return 0 if result['status'] == 'passed' else 2


if __name__ == '__main__':
    sys.exit(main())
