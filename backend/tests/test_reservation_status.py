import json
import os
import sys
from types import SimpleNamespace

import pytest

from app.core.config import settings
from app.services.temporary_reservations import reserve_temporary_space
from scripts import reservation_status as status

pytestmark = pytest.mark.skipif(sys.platform != 'linux', reason='POSIX registry observation')
MB = 1024 * 1024
REAL_DISK_USAGE = status.shutil.disk_usage


@pytest.fixture
def registry(tmp_path, monkeypatch):
    root = tmp_path / 'registry'
    root.mkdir(mode=0o700)
    monkeypatch.setattr(settings, 'media_reservation_dir', str(root))
    monkeypatch.setattr(settings, 'max_media_stage_mb', 1)
    monkeypatch.setattr(settings, 'min_media_free_space_mb', 1)
    monkeypatch.setattr(status.shutil, 'disk_usage', lambda _: SimpleNamespace(free=3 * MB))
    return root


def test_disabled_does_not_read_or_create(monkeypatch):
    monkeypatch.setattr(status.r, '_open_root', lambda _: pytest.fail('No read'))
    assert status.reservation_snapshot() == {'status': 'disabled', 'mutations_performed': False}


def test_uninitialized_does_not_create_lock(registry):
    assert status.reservation_snapshot()['status'] == 'uninitialized'
    assert not list(registry.iterdir())


def test_active_budget_is_deducted_and_stale_metadata_is_preserved(registry, tmp_path):
    stale = registry / ('reservation-' + 'a' * 32)
    # Create stale record AFTER admission so normal admission does not prune it.
    with reserve_temporary_space(tmp_path, 2 * MB):
        stale.write_text('v1 999999 99\n')
        stale.chmod(0o600)
        before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in registry.iterdir()}
        report = status.reservation_snapshot()
        assert report['active_records'] == 1 and report['inactive_records'] == 1
        assert report['reserved_bytes'] == 2 * MB and report['unreserved_free_bytes'] == MB
        assert not report['maximum_stage_fits'] and report['status'] == 'observed'
        assert {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in registry.iterdir()} == before
    assert stale.exists()
    assert status.reservation_snapshot()['maximum_stage_fits']


@pytest.mark.parametrize('kind', ['unknown', 'corrupt', 'symlink', 'fifo', 'public'])
def test_invalid_registry_is_unavailable_without_deletion(registry, tmp_path, kind):
    (registry / '.lock').touch(mode=0o600)
    p = registry / ('unknown' if kind == 'unknown' else 'reservation-' + 'b' * 32)
    if kind == 'symlink':
        p.symlink_to(tmp_path / 'missing')
    elif kind == 'fifo':
        os.mkfifo(p, 0o600)
    else:
        p.write_bytes(b'invalid')
        p.chmod(0o644 if kind == 'public' else 0o600)
    assert status.reservation_snapshot()['status'] == 'unavailable'
    assert p.lstat() is not None


def test_busy_admission_lock_is_unavailable_not_zero(registry):
    import fcntl
    descriptor = os.open(registry / '.lock', os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert status.reservation_snapshot()['status'] == 'unavailable'
    finally:
        os.close(descriptor)


def test_cli_reports_fixed_error_without_path_or_exception(registry, monkeypatch, capsys):
    def broken(*args):
        raise OSError('synthetic-private-path')
    monkeypatch.setattr(status.r, '_open_root', broken)
    assert status.main() == 2
    text = capsys.readouterr().out
    assert json.loads(text)['reason'] == 'reservation_read_failed'
    assert str(registry) not in text and 'synthetic-private-path' not in text


def test_real_filesystem_free_space_uses_open_directory_descriptor(registry, monkeypatch):
    (registry / '.lock').touch(mode=0o600)
    monkeypatch.setattr(status.shutil, 'disk_usage', REAL_DISK_USAGE)
    report = status.reservation_snapshot()
    assert report['status'] == 'observed' and report['free_bytes'] >= 0
    assert report['reserved_bytes'] == 0


def test_observers_cannot_misclassify_each_others_record_locks(registry, monkeypatch):
    (registry / '.lock').touch(mode=0o600)
    record = registry / ('reservation-' + 'c' * 32)
    record.write_text('v1 999999 12\n')
    record.chmod(0o600)
    original = status.r._open_record
    nested = []
    def observe(root, name, flags):
        descriptor = original(root, name, flags)
        if name.startswith('reservation-') and not nested:
            nested.append(None)
            nested[0] = status.reservation_snapshot()['status']
        return descriptor
    monkeypatch.setattr(status.r, '_open_record', observe)
    report = status.reservation_snapshot()
    assert report['status'] == 'observed' and report['inactive_records'] == 1
    assert nested == ['unavailable']
