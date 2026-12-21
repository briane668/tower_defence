"""Summarize the per-wave JSON lines emitted by sim.py."""
import json
import sys

for line in sys.stdin:
    if not line.startswith("{"):
        print(line.strip()[:200])
        continue
    r = json.loads(line)
    arrows = r.get("arrows", 0)
    power = r.get("power", 0) / arrows if arrows else 0
    outcome = "WIN" if r.get("victory") else "LOST" if r["over"] else ""
    print(
        r["n"], r["sec"], "hp", r["hpStart"], "min", r["minHp"], "/", r["max"],
        "dmg", r["dmg"], "gold", r["gold"], "lv", r["lv"], "fl", r["fl"],
        "cLv", r["cLv"], "arrows", arrows, "avgPower", round(power, 1),
        "blasts", r.get("blast", 0), "splash", r.get("splash", 0),
        outcome, r["left"][:200],
    )
