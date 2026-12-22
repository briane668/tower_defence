"""Print selected parts of index.html, so nobody has to read the whole file.

  python3 tools/peek.py hitEnemy tripWarg   print whole functions or constants
  python3 tools/peek.py --list warg         names and line numbers that match
  python3 tools/peek.py --grep 'e.kneel'    matching lines, clipped around the match
"""
import argparse
import re
from pathlib import Path

LINES = (Path(__file__).resolve().parent.parent / "index.html").read_text().split("\n")
START = re.compile(r"^(?:async )?(?:function\*? |(?:const|let) )([A-Za-z_$][\w$]*)")
CLIP = 1500


def definitions():
    """A top-level definition runs until the next top-level line that starts a new one."""
    found = []
    for i, line in enumerate(LINES):
        match = START.match(line)
        if match:
            found.append((match[1], i))
    for name, i in found:
        end = i + 1
        while end < len(LINES) and (not LINES[end] or LINES[end][0] in " }]);"):
            end += 1
            if LINES[end - 1][:1] in "}])" and LINES[end - 1][:1]:
                break
        # One-line definitions stand alone.
        if LINES[i].count("{") == LINES[i].count("}") and LINES[i].rstrip().endswith((";", "}")):
            end = i + 1
        yield name, i, end


def show(i):
    line = LINES[i]
    if len(line) > CLIP:
        line = line[:CLIP] + f" …[+{len(line) - CLIP} chars]"
    print(f"{i + 1}\t{line}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--list", metavar="REGEX")
    parser.add_argument("--grep", metavar="REGEX")
    args = parser.parse_args()
    known = list(definitions())
    if args.list is not None:
        for name, start, end in known:
            if re.search(args.list, name, re.I):
                print(f"{name}:{start + 1}-{end}")
    if args.grep:
        for i, line in enumerate(LINES):
            match = re.search(args.grep, line)
            if match:
                print(f"{i + 1}\t{line[max(0, match.start() - 60):match.end() + 100].strip()}")
    for wanted in args.names:
        hits = [(s, e) for n, s, e in known if n == wanted]
        if not hits:
            print(f"{wanted}: not found, try --list or --grep")
        for start, end in hits:
            for i in range(start, end):
                show(i)


if __name__ == "__main__":
    main()
