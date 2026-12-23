"""Run every automatic check in parallel and print one line for each.

  python3 tools/check.py          all checks, including the 30-wave campaign
  python3 tools/check.py --quick  skip the campaign while iterating
"""
import json
from pathlib import Path
import subprocess
import sys

SIM = Path(__file__).resolve().parent / "sim.py"
CHECKS = [["--reactions"], ["--touch"], ["--builds"], ["--progression"], ["--flow"]]
if "--quick" not in sys.argv:
    CHECKS += [["--waves", "30"], ["--waves", "15", "--guided"]]

runs = [(c, subprocess.Popen([sys.executable, "-B", str(SIM), *c], text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for c in CHECKS]
failed = False
for check, run in runs:
    lines = run.communicate()[0].strip().split("\n")
    ok, note = run.returncode == 0, lines[-1][:100]
    if ok and check[0] == "--waves":
        last = json.loads(lines[-1])
        ok = last["n"] == int(check[1]) and last["victory"]
        note = f"wave {last['n']} victory={last['victory']} hp {last['hpEnd']}/{last['max']} lv {last['lv']} kills {last['kills']}"
    elif not ok:
        note = next((x for x in lines if "Error" in x and "Traceback" not in x), lines[-1])[:600]
    failed |= not ok
    print("PASS" if ok else "FAIL", " ".join(check), "|", note)
sys.exit(failed)
