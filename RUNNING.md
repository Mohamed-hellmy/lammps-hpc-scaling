# Assignment 1 materials

Work on the cluster inside a clone of your course Git repository, in the folder
`assignments/assignment_01/`.

1. Unpack this archive there (copy the files of `materials/` into that folder).
2. Run `./params.sh <your 8-digit matriculation number>` (keep leading zeros). This writes `params.env`.
3. Fill in the TODOs in the sbatch templates as described in the assignment PDF.
   LAMMPS must be launched with `srun --mpi=pmix` on this cluster; see the `SRUN_OPTS` TODO in the
   templates. Test Tasks 2 and 3 first with `TEST=1` on the `cpu` partition (command line in the
   script headers).
4. Collect results with `python3 scripts/parse_log.py logs/*.log > results.csv`.
5. Write your report starting from `report_template.md` (save it as `report.md`); fill in the `results` block.
6. Run `python3 check_submission.py` in your folder before you submit.
7. Commit regularly and push; see the assignment PDF for the required folder content.

Files

| File | Purpose |
| --- | --- |
| `in.lj` | LAMMPS input (Lennard-Jones crystal). Parameters are passed with `-var`. |
| `params.sh` | Derives your personal parameters from your matriculation number. |
| `01_hello.sbatch` | Template for Task 1. |
| `01b_array_warmup.sbatch` | Warm-up job array (Task 1.2). |
| `01c_binding_check.sbatch` | Find the placement options (Task 1.3). |
| `02_scaling.sbatch` | Template for Task 2 (job array). |
| `03_twonode.sbatch` | Template for Task 3. |
| `scripts/parse_log.py` | Extracts timings, ghost atoms and the time breakdown from LAMMPS logs. |
| `check_submission.py` | Checks the format of your submission folder (files, results block, job IDs). |
| `report_template.md` | Skeleton for your report. |
| `gitignore.example` | Example `.gitignore` (LAMMPS dumps, office documents, archives). Copy it to `.gitignore`. |

Templates refuse to run while a `TODO` is left in them. Do not change `--time` or `--partition` in
the production runs of Tasks 2 and 3 (the test runs override them on the command line).
