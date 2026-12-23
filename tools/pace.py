"""Measure the first-run campaign over several seeds: length, danger and spare gold.

  python3 tools/pace.py            aim errors 0.12 and 0.25, five seeds each
The bot never fumbles, so read the trend, not the difficulty for people.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

SIM = Path(__file__).resolve().parent / "sim.py"
SEEDS = [3, 5, 17, 29, 41]


def play(job):
    error, seed = job
    out = subprocess.run([sys.executable, "-B", str(SIM), str(error), "--seed", str(seed), "--waves", "15", "--guided"],
                         text=True, capture_output=True)
    if out.returncode:
        raise SystemExit(out.stderr[-600:])
    return error, seed, [json.loads(x) for x in out.stdout.splitlines()]


jobs = [(e, s) for e in (.12, .25) for s in SEEDS]
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
    for error, seed, waves in pool.map(play, jobs):
        late = [w for w in waves if w["n"] > 5]
        low = min((w["minHp"] / w["max"] for w in late), default=0)
        print(f"err {error} seed {seed:2} | {'WIN ' if waves[-1]['victory'] else 'LOST'} wave {waves[-1]['n']:2}"
              f" | {sum(w['sec'] for w in waves) / 60:4.1f} min | hurt waves 6+ {sum(w['dmg'] > 0 for w in late)}"
              f", lowest wall {low:4.0%} | last boss {waves[-1]['boss']:3}s | cards {waves[-1]['cards']}"
              f" | gold {[w['gold'] for w in waves][4::5]}")
