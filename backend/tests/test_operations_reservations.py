import json
import os
from types import SimpleNamespace

import pytest

from app.core.config import settings
from app.services import operations_monitoring as monitor
from app.services.operations_monitoring import OperationsThresholds
from app.services.temporary_reservations import reserve_temporary_space
from test_operations_monitoring import queue as _queue, NOW, MB

queue = _queue


@pytest.fixture
def registry(tmp_path, monkeypatch):
    root = tmp_path / 'registry'
    root.mkdir(mode=0o700)
    monkeypatch.setattr(settings, 'media_reservation_dir', str(root))
    monkeypatch.setattr(settings, 'max_media_stage_mb', 1)
    monkeypatch.setattr(settings, 'min_media_free_space_mb', 0)
    monkeypatch.setattr(monitor.shutil, 'disk_usage', lambda _: SimpleNamespace(free=2 * MB))
    return root


def check(factory, roots):
    return monitor.operations_snapshot(factory, roots=roots, now=NOW, thresholds=OperationsThresholds(
        max_queued_seconds=301, max_expired_leases=1, max_failures_last_hour=1, min_free_mb=0))


def test_disabled_remains_healthy_without_registry_reads(queue, tmp_path):
    assert check(queue[0], [tmp_path])['checks']['reservations']['status'] == 'disabled'


def test_active_reservation_changes_operational_health_without_disk_low_alert(queue, registry, tmp_path):
    # Fixture queue patches disk usage before registry sets the final 2MiB value.
    with reserve_temporary_space(tmp_path, MB + 1):
        before = {p.name: p.read_bytes() for p in registry.iterdir()}
        result = check(queue[0], [tmp_path])
        assert result['status'] == 'attention'
        assert result['alerts'] == ['reservation_capacity_below_stage']
        assert result['checks']['local_disk']['status'] == 'ok'
        assert result['checks']['reservations']['reserved_bytes'] == MB + 1
        assert {p.name: p.read_bytes() for p in registry.iterdir()} == before
        assert str(registry) not in json.dumps(result)
    assert check(queue[0], [tmp_path])['status'] == 'ok'


@pytest.mark.parametrize('state', ['uninitialized', 'corrupt', 'busy'])
def test_unknown_reservation_state_is_unavailable_not_healthy(queue, registry, tmp_path, state):
    descriptor = None
    try:
        if state != 'uninitialized':
            descriptor = os.open(registry / '.lock', os.O_RDWR | os.O_CREAT, 0o600)
            if state == 'busy':
                import fcntl
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            else:
                (registry / 'unknown').write_text('keep')
        result = check(queue[0], [tmp_path])
        assert result['status'] == 'unavailable' and result['unavailable'] == ['reservation_read_failed']
        assert result['checks']['queue']['status'] == 'ok'
    finally:
        if descriptor is not None:
            os.close(descriptor)


def test_reservation_alert_survives_unavailable_database(registry, tmp_path):
    def broken():
        raise RuntimeError('private-db-url')
    with reserve_temporary_space(tmp_path, MB + 1):
        result = check(broken, [tmp_path])
    assert result['status'] == 'unavailable'
    assert result['unavailable'] == ['queue_read_failed']
    assert result['alerts'] == ['reservation_capacity_below_stage']
    assert 'private-db-url' not in json.dumps(result)


def test_other_media_filesystem_is_not_claimed_covered(queue, registry, tmp_path, monkeypatch):
    real = monitor._existing_directory
    class OtherDevice:
        def stat(self):
            return SimpleNamespace(st_dev=registry.stat().st_dev + 1)
    monkeypatch.setattr(monitor, '_existing_directory', lambda path: OtherDevice() if path.name == 'other' else real(path))
    result = check(queue[0], [tmp_path, tmp_path / 'other'])
    assert result['status'] == 'unavailable'
    assert result['unavailable'] == ['reservation_read_failed']
