"""Print a read-only reservation snapshot; observed does not imply healthy."""
import json

from app.services.reservation_monitoring import reservation_snapshot
from app.services.reservation_monitoring import r, shutil  # noqa: F401 - preserve existing script-level test hooks

def main():
    report = reservation_snapshot()
    print(json.dumps(report, sort_keys=True))
    return 2 if report['status'] in ('unavailable', 'uninitialized') else 0


if __name__ == '__main__':
    raise SystemExit(main())
