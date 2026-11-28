import json
import os
import sys

import pytest

from app.core.config import settings
from scripts import probe_temporary_reservations as probe

pytestmark = pytest.mark.skipif(sys.platform != 'linux', reason='Real Linux process-group/descriptor probe')


def test_probe_passes_and_preserves_existing_files_and_configuration(tmp_path):
    sentinel = tmp_path / 'existing.bin'
    sentinel.write_bytes(b'keep')
    before = sentinel.stat().st_mtime_ns
    config = settings.media_reservation_dir, settings.min_media_free_space_mb
    report = probe.probe_mount(tmp_path)
    assert report == {'status': 'passed', 'checks': {'cross_process_visibility': True,
        'process_exit_recovery': True, 'inherited_descriptor_retention': True, 'release_recovery': True},
        'probe_files_created': True, 'cleanup_complete': True, 'configuration_changed': False}
    assert list(tmp_path.iterdir()) == [sentinel]
    assert sentinel.read_bytes() == b'keep' and sentinel.stat().st_mtime_ns == before
    assert (settings.media_reservation_dir, settings.min_media_free_space_mb) == config
    assert str(tmp_path) not in json.dumps(report)


@pytest.mark.parametrize('kind', ['missing', 'file', 'symlink', 'ancestor', 'parent'])
def test_unsafe_target_never_creates_probe(tmp_path, kind):
    target = tmp_path / 'target'
    if kind == 'file':
        target.write_bytes(b'keep')
    elif kind == 'symlink':
        target.symlink_to(tmp_path, target_is_directory=True)
    elif kind == 'ancestor':
        link = tmp_path / 'linked'
        link.symlink_to(tmp_path, target_is_directory=True)
        target = link / 'target'
    elif kind == 'parent':
        target = tmp_path / '..' / tmp_path.name
    result = probe.probe_mount(target)
    assert result['reason'] == 'target_unavailable' and result['status'] == 'failed'
    assert not result['probe_files_created'] and result['cleanup_complete']
    assert not list(tmp_path.glob('.reservation-probe-*'))


@pytest.mark.parametrize('timeout', [0, 31])
def test_invalid_timeout_does_not_write(tmp_path, timeout):
    assert probe.probe_mount(tmp_path, timeout=timeout)['reason'] == 'invalid_timeout'
    assert not list(tmp_path.iterdir())


def test_missing_lock_support_does_not_fall_back(tmp_path, monkeypatch):
    monkeypatch.setattr(probe.reservations, 'fcntl', None)
    assert probe.probe_mount(tmp_path)['reason'] == 'unsupported_platform'
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('fault', ['protocol', 'timeout'])
def test_bad_protocol_or_timeout_stops_owned_workers_and_cleans(tmp_path, monkeypatch, fault):
    processes = []
    start = probe._start
    def track(*args):
        process = start(*args)
        processes.append(process)
        return process
    def bad_read(*args):
        if fault == 'timeout':
            raise TimeoutError('synthetic-private-error')
        return {'unexpected': 'synthetic-private-error'}
    monkeypatch.setattr(probe, '_start', track)
    monkeypatch.setattr(probe, '_read', bad_read)
    result = probe.probe_mount(tmp_path)
    assert result['status'] == 'failed' and result['cleanup_complete']
    assert result['reason'] == 'mount_probe_failed' and not list(tmp_path.iterdir())
    assert processes and all(process.returncode is not None for process in processes)
    assert 'synthetic-private-error' not in json.dumps(result)


def test_partial_initialization_is_cleaned(tmp_path, monkeypatch):
    mkdir = os.mkdir
    def fail(path, *args, **kwargs):
        if path == 'output':
            raise PermissionError('synthetic-private-error')
        return mkdir(path, *args, **kwargs)
    monkeypatch.setattr(probe.os, 'mkdir', fail)
    result = probe.probe_mount(tmp_path)
    assert result['status'] == 'failed' and result['cleanup_complete']
    assert not list(tmp_path.iterdir())


def test_unknown_entry_is_preserved_without_recursive_cleanup(tmp_path, monkeypatch):
    cleanup = probe._cleanup
    def inject(target, name, root, registry, output):
        descriptor = os.open('unknown', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=root)
        os.write(descriptor, b'keep-unknown')
        os.close(descriptor)
        cleanup(target, name, root, registry, output)
    monkeypatch.setattr(probe, '_cleanup', inject)
    monkeypatch.setattr(probe, '_read', lambda *args: {'bad': True})
    result = probe.probe_mount(tmp_path)
    assert result['status'] == 'failed' and not result['cleanup_complete']
    assert result['reason'] == 'probe_file_cleanup_failed'
    left = list(tmp_path.glob('.reservation-probe-*'))
    assert len(left) == 1 and (left[0] / 'unknown').read_bytes() == b'keep-unknown'


def test_cli_returns_sanitized_failure(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(probe, 'probe_mount', lambda *args, **kwargs: {'status': 'failed', 'reason': 'target_unavailable'})
    assert probe.main(['--target-root', str(tmp_path)]) == 2
    output = capsys.readouterr().out
    assert str(tmp_path) not in output and json.loads(output)['reason'] == 'target_unavailable'


def test_cli_validates_timeout_before_work(monkeypatch, capsys):
    monkeypatch.setattr(probe, 'probe_mount', lambda *args, **kwargs: pytest.fail('No probe'))
    with pytest.raises(SystemExit) as error:
        probe.main(['--target-root', '/synthetic', '--timeout', '31'])
    assert error.value.code == 2
    capsys.readouterr()
