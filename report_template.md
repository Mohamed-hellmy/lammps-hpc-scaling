# Report: HPC Assignment 1 and Assignment 2

Matriculation number: `XXXXXXXX`

## Results (machine-readable)

Fill in every key. Numbers without units; efficiencies as fractions; see the assignment text for the exact meaning of each key.

```results
# General
matriculation:
# Test runs (cpu partition)
jobid_test_scaling:
jobid_test_twonode:
# Task 1
jobid_hello:
sockets:
cores_per_socket:
threads_per_core:
jobid_warmup:
jobid_binding:
# Task 2
jobid_scaling:
import_width:
eff_drop_ranks:
amdahl_f:
amdahl_s28:
# Task 3 (large system)
jobid_A:
jobid_B:
jobid_C:
xfer_atoms:
xfer_time_us:
# Task 4
wait_max_s:
wait_max_jobid:
```

## Test runs (cpu partition)

#### Q0.1

(One or two sentences: what did the tests show, what did you fix?)

## Task 1: First job

#### Q1.1

(Table: node name | sockets | cores per socket | threads per core. Then map node, socket and core onto the MPI Terminology slide.)

#### Q1.2

(The three output files; difference between job ID, array job ID and array task ID.)

#### Q1.3

(Your `SRUN_OPTS` line, the job output and the `lscpu -e` output; what happens without the options?)

#### Q1.4

(a) Five categories, placement of `pair_style` and `run`, meaning of `boundary p p p` and `units lj`.

(b) Why minimization in the tutorial, why not needed in `in.lj`.

## Task 2: Single-node strong scaling

#### Q2.1

(Your `srun` launch and placement options and why. `--mpi=pmix` is a fixed cluster requirement;
focus the justification on the placement options.)

#### Q2.2

(Table, one row per rank count, columns: ranks | grid (e.g. 1x2x7) | Loop time | speedup | efficiency. The first cell of each row is the rank count. Then the figure: speedup and efficiency.)

#### Q2.3


#### Q2.4


## Task 3: One node vs. two nodes (large system)

#### Q3.1

(Table, one row per layout, columns: layout (A, B or C) | Loop time | Comm share | R = T_C / T_B (in the row of C). Output of `srun hostname | sort | uniq -c` for layout C.)

#### Q3.2


#### Q3.3


#### Q3.4


## Task 4: Resources, accounting and scheduling

#### Q4.1

(Table, one row each for the jobs `1rank`, `layout B` and `layout C`, columns: job | Elapsed (s) | NCPUS | core-hours | CPU efficiency. Then the explanation.)

#### Q4.2

(List of the wait time of every job, then the explanation.)
