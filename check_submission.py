#!/usr/bin/env python3
"""Format check for your submission folder (assignments/assignment_01).

Usage: python3 check_submission.py [folder]      (default: current directory)

It checks that the expected files exist, that the ``results`` block in report.md is complete,
that the tables of Tasks 2 to 4 have the expected rows, that no TODO is left in your job scripts
and that your job IDs appear in jobs.txt. It does NOT
check whether your numbers are correct.
"""
import csv
import re
import sys
from pathlib import Path

RANKS = [1, 2, 4, 14, 28]
LAYOUTS = ("A", "B", "C")
SBATCH_FILES = [
    "01_hello.sbatch",
    "01b_array_warmup.sbatch",
    "01c_binding_check.sbatch",
    "02_scaling.sbatch",
    "03_twonode.sbatch",
]
REQUIRED_FILES = ["report.md", "params.env", "in.lj", "jobs.txt", "results.csv"] + SBATCH_FILES
REQUIRED_DIRS = ["scripts", "figures", "logs"]


def required_keys():
    """All keys of the ``results`` block in report.md."""
    keys = ["matriculation"]
    keys += ["jobid_test_scaling", "jobid_test_twonode"]
    keys += ["jobid_hello", "sockets", "cores_per_socket", "threads_per_core"]
    keys += ["jobid_warmup", "jobid_binding"]
    keys += ["jobid_scaling", "import_width", "eff_drop_ranks", "amdahl_f", "amdahl_s28"]
    keys += ["jobid_%s" % l for l in LAYOUTS]
    keys += ["xfer_atoms", "xfer_time_us"]
    keys += ["wait_max_s", "wait_max_jobid"]
    return keys


def parse_results(text):
    """Parse the fenced ```results block (lines 'key: value', '#' starts a comment)."""
    m = re.search(r"```results[^\n]*\n(.*?)```", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = re.sub(r"\s+#.*$", "", value).strip()
        out[key.strip()] = value
    return out


def load_jobs(path):
    """Read sacct -P output. Returns {JobID: row} without job steps (JobIDs with a dot)."""
    try:
        lines = Path(path).read_text(errors="replace").splitlines()
    except OSError:
        return None
    start = next((i for i, l in enumerate(lines) if l.startswith("JobID|")), None)
    if start is None:
        return None
    rows = csv.DictReader(lines[start:], delimiter="|")
    return {r["JobID"]: r for r in rows if r.get("JobID") and "." not in r["JobID"]}


def table_rows(text):
    """Rows of all markdown tables as lists of cells (the results block is ignored)."""
    text = re.sub(r"```results.*?```", "", text, flags=re.S)
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", line):
            rows.append([c.strip().strip("`*") for c in line.strip("|").split("|")])
    return rows


def find_row(rows, *labels):
    """First table row whose first cell equals one of the labels (case and spaces ignored)."""
    norm = lambda x: re.sub(r"[\s_*`]", "", x.lower())
    return next((r for r in rows if r and norm(r[0]) in {norm(l) for l in labels}), None)


def numbers_in(row):
    return [c for c in row[1:] if re.search(r"\d", c)]


def check_tables(text, need):
    """The tables of Tasks 2 to 4 must have the row labels used by the automatic grading."""
    rows = table_rows(text)
    bad = [n for n in RANKS if not (r := find_row(rows, str(n))) or len(numbers_in(r)) < 4]
    need(not bad, "Task 2 table: one row per rank count (first cell = ranks; missing/incomplete: %s)" % bad)
    bad = [n for n in RANKS if (r := find_row(rows, str(n))) and not any(re.fullmatch(r"\d+x\d+x\d+", c.replace(" ", "")) for c in r[1:])]
    need(not bad, "Task 2 table: processor grid written like 1x2x7 (missing: %s)" % bad)
    bad = [l for l in LAYOUTS if not (r := find_row(rows, l)) or len(numbers_in(r)) < 2]
    need(not bad, "Task 3 table: one row per layout A, B, C (first cell = letter; missing/incomplete: %s)" % bad)
    bad = [t for t, labels in (("1rank", ("1rank", "1-rank")), ("layout B", ("layoutB",)), ("layout C", ("layoutC",)))
           if not (r := find_row(rows, *labels)) or len(numbers_in(r)) < 4]
    need(not bad, "Task 4 table: rows 1rank, layout B, layout C with 4 numbers each (missing/incomplete: %s)" % bad)


def non_comment_text(path):
    """Content of a script without comment lines (but #SBATCH lines are returned separately)."""
    code, directives = [], []
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.strip()
        if s.startswith("#SBATCH"):
            directives.append(s)
        elif s.startswith("#"):
            continue
        else:
            code.append(line)
    return "\n".join(code), directives


def has_todo(path):
    code, directives = non_comment_text(path)
    return "TODO" in code or any("TODO" in d for d in directives)


def job_rows(jobs, jid):
    """Rows of a job (or of all elements of an array job) in jobs.txt."""
    return [r for k, r in jobs.items() if k == jid or k.startswith(jid + "_")]


def check_test_jobs(results, jobs, need):
    """Test jobs: on partition cpu, completed, submitted before the first measurement job."""
    prod = []
    for key in ("jobid_scaling",) + tuple("jobid_%s" % l for l in LAYOUTS):
        for r in job_rows(jobs, results.get(key, "")):
            prod.append(r.get("Submit", ""))
    first_prod = min(prod) if prod else None
    for key in ("jobid_test_scaling", "jobid_test_twonode"):
        rows = job_rows(jobs, results.get(key, ""))
        if not rows:
            continue  # unknown ID is reported above
        need(all(r.get("Partition") == "cpu" for r in rows), "%s ran on partition cpu" % key)
        need(all(r.get("State") == "COMPLETED" for r in rows), "%s is COMPLETED" % key)
        need(first_prod is None or max(r.get("Submit", "") for r in rows) < first_prod,
             "%s was submitted before the first measurement job" % key)


def check_folder(folder):
    folder = Path(folder)
    problems = []

    def need(ok, msg):
        print(("OK       " if ok else "PROBLEM  ") + msg)
        if not ok:
            problems.append(msg)

    for name in REQUIRED_FILES:
        need((folder / name).is_file(), "file %s" % name)
    for name in REQUIRED_DIRS:
        d = folder / name
        need(d.is_dir() and any(d.iterdir()), "folder %s/ (not empty)" % name)

    for name in SBATCH_FILES:
        p = folder / name
        if p.is_file():
            need(not has_todo(p), "%s has no TODO left" % name)

    report = folder / "report.md"
    results = parse_results(report.read_text(errors="replace")) if report.is_file() else None
    need(results is not None, "report.md contains a ```results block")
    if report.is_file():
        check_tables(report.read_text(errors="replace"), need)
    if results is not None:
        missing = [k for k in required_keys() if not results.get(k)]
        need(not missing, "results block complete (missing/empty: %s)" % ", ".join(missing[:8]))
        jobs = load_jobs(folder / "jobs.txt")
        need(jobs is not None, "jobs.txt has the header line of 'sacct -P' (starts with JobID|)")
        if jobs is not None:
            ids = [v for k, v in results.items() if k.startswith("jobid_") and v]
            unknown = []
            for jid in ids:
                if jid not in jobs and not any(j.startswith(jid + "_") for j in jobs):
                    unknown.append(jid)
            need(not unknown, "all job IDs of the results block are in jobs.txt (unknown: %s)" % unknown)
            check_test_jobs(results, jobs, need)

    logs = folder / "logs"
    expected = ["scaling_n%d.log" % n for n in RANKS]
    expected += ["layout_%dx%d.log" % (nn, pp) for nn, pp in ((1, 14), (1, 28), (2, 14))]
    missing_logs = [n for n in expected if not (logs / n).is_file()]
    need(not missing_logs, "expected LAMMPS logs present (missing: %s)" % missing_logs)
    need(any(logs.glob("test_scaling_n*.log")), "test log logs/test_scaling_n*.log present")
    need(any(logs.glob("test_layout_*.log")), "test log logs/test_layout_*.log present")

    print()
    print("Result: %s" % ("everything looks fine" if not problems else "%d problem(s)" % len(problems)))
    print("(This only checks the format, not whether your numbers are correct.)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(check_folder(sys.argv[1] if len(sys.argv) > 1 else "."))
