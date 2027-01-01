"""Run the ring and rate tests on Linux or under QEMU: python3 scripts/test-monitor.py [emulator ...] /path/to/test-monitor"""
import json
import subprocess
import sys

for seconds in [900, 3600, 21600, 86400, 604800]:
    data = json.loads(subprocess.check_output([*sys.argv[1:], str(seconds)]))
    rows = data['rows']
    assert len(rows) <= 482
    assert seconds - data['step'] <= rows[0][0] < seconds
    assert all(a[0] > b[0] for a, b in zip(rows, rows[1:]))
    assert all(r[1] == 20 and r[4:6] == [None, None] for r in rows)
    assert rows[-1] == [0, 20, 47, 34, None, None, 3000, 1024, 2048, 3072, 4096]
    print(seconds, 'seconds:', len(rows), 'points, step', data['step'])
