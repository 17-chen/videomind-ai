"""Read-only reservation capacity snapshot. Never prunes or initializes state."""
import json
import os
import re
import shutil

from app.core.config import settings
from app.services import temporary_reservations as r
from app.services.temporary_storage import stage_limit_bytes


def reservation_snapshot():
    report = {'status': 'disabled', 'mutations_performed': False}
    if not settings.media_reservation_dir:
        return report
    root = lock = None
    try:
        if r.fcntl is None:
            raise ValueError('Unsupported locking')
        root = r._open_root(settings.media_reservation_dir)
        try:
            lock = r._open_record(root, '.lock', os.O_RDONLY)
        except FileNotFoundError:
            return {**report, 'status': 'uninitialized'}
        if os.fstat(lock).st_size:
            raise ValueError('Invalid admission lock')
        # Nonblocking, serialized observation: never wait indefinitely or create a
        # second lock inode. Admissions use an exclusive lock on this same file.
        r.fcntl.flock(lock, r.fcntl.LOCK_EX | r.fcntl.LOCK_NB)
        active = stale = reserved = seen = 0
        device = os.fstat(root).st_dev
        with os.scandir(root) as entries:
            for entry in entries:
                if entry.name == '.lock':
                    continue
                seen += 1
                if seen > r.MAX_RECORDS or not re.fullmatch(r'reservation-[0-9a-f]{32}', entry.name):
                    raise ValueError('Unknown registry entry')
                descriptor = r._open_record(root, entry.name, os.O_RDONLY)
                try:
                    raw = os.pread(descriptor, 129, 0)
                    fields = raw.decode('ascii').split()
                    if len(raw) > 128 or len(fields) != 3 or fields[0] != 'v1' or not all(v.isdecimal() for v in fields[1:]):
                        raise ValueError('Invalid record')
                    recorded_device, size = map(int, fields[1:])
                    if size > 2**63 - 1:
                        raise ValueError('Invalid size')
                    try:
                        r.fcntl.flock(descriptor, r.fcntl.LOCK_EX | r.fcntl.LOCK_NB)
                    except BlockingIOError:
                        if recorded_device != device:
                            raise ValueError('Changed device') from None
                        active += 1
                        reserved += size
                    else:
                        stale += 1  # Observe only; no unlink, even for valid stale metadata.
                finally:
                    os.close(descriptor)
        free = shutil.disk_usage(root).free
        required = stage_limit_bytes() + settings.min_media_free_space_mb * 1024 * 1024
        available = free - reserved
        return {**report, 'status': 'observed', 'active_records': active, 'inactive_records': stale,
                'reserved_bytes': reserved, 'free_bytes': free, 'unreserved_free_bytes': available,
                'required_stage_and_floor_bytes': required, 'maximum_stage_fits': available >= required}
    except Exception:
        return {**report, 'status': 'unavailable', 'reason': 'reservation_read_failed'}
    finally:
        if lock is not None:
            os.close(lock)
        if root is not None:
            os.close(root)


def main():
    report = reservation_snapshot()
    print(json.dumps(report, sort_keys=True))
    return 2 if report['status'] in ('unavailable', 'uninitialized') else 0


if __name__ == '__main__':
    raise SystemExit(main())
