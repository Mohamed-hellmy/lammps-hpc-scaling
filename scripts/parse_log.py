#!/usr/bin/env python3
"""Extract the numbers needed for the report from LAMMPS log files.

Usage: python3 scripts/parse_log.py logs/*.log > results.csv
Logs named test_*.log (test runs) are skipped.
"""
import csv
import re
import sys
from pathlib import Path

LOOP = re.compile(r"Loop time of ([\d.eE+-]+) on (\d+) procs for (\d+) steps with (\d+) atoms")
GRID = re.compile(r"(\d+) by (\d+) by (\d+) MPI processor grid")
NLOCAL = re.compile(r"Nlocal:\s+([\d.eE+-]+) ave")
NGHOST = re.compile(r"Nghost:\s+([\d.eE+-]+) ave")
BUILDS = re.compile(r"Neighbor list builds\s*=\s*(\d+)")
TABLE = re.compile(r"^(Pair|Neigh|Comm|Output|Modify|Other)\s*\|.*\|\s*([\d.]+)\s*$")

FIELDS = [
    "file", "ranks", "grid", "atoms", "steps", "loop_time_s", "steps_per_s",
    "nlocal_ave", "nghost_ave", "neigh_builds",
    "pair_pct", "neigh_pct", "comm_pct", "output_pct", "modify_pct", "other_pct",
]


def parse(path: Path) -> dict:
    row = {"file": path.name}
    for line in path.read_text(errors="replace").splitlines():
        if m := LOOP.search(line):
            row.update(
                ranks=int(m[2]), steps=int(m[3]), atoms=int(m[4]), loop_time_s=float(m[1])
            )
            row["steps_per_s"] = round(row["steps"] / row["loop_time_s"], 3)
        elif m := GRID.search(line):
            row["grid"] = f"{m[1]}x{m[2]}x{m[3]}"
        elif m := NLOCAL.search(line):
            row["nlocal_ave"] = float(m[1])
        elif m := NGHOST.search(line):
            row["nghost_ave"] = float(m[1])
        elif m := BUILDS.search(line):
            row["neigh_builds"] = int(m[1])
        elif m := TABLE.match(line):
            row[f"{m[1].lower()}_pct"] = float(m[2])
    return row


def main(paths: list) -> None:
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS)
    writer.writeheader()
    for p in sorted(paths):
        if Path(p).name.startswith("test_"):
            continue  # test runs on the cpu partition are not measurements
        writer.writerow(parse(Path(p)))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
