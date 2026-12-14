# Report: HPC Assignment 1 and Assignment 2

Matriculation number: `12503239`

## Results (machine-readable)

Fill in every key. Numbers without units; efficiencies as fractions; see the assignment text for the exact meaning of each key.

```results
# General
matriculation: 12503239
# Test runs (cpu partition)
jobid_test_scaling: 6821
jobid_test_twonode: 6824
# Task 1
jobid_hello: 6738
sockets: 2
cores_per_socket: 14
threads_per_core: 2
jobid_warmup: 6763
jobid_binding: 6775
# Task 2
jobid_scaling: 6849
import_width: 2.8
eff_drop_ranks: 14
amdahl_f: 0.01772
amdahl_s28: 18.94
# Task 3 (large system)
jobid_A: 7004
jobid_B: 7006
jobid_C: 7007
xfer_atoms: 106522
xfer_time_us: 2045.22
# Task 4
wait_max_s: 1691
wait_max_jobid: 6849_4
```

## Test runs (cpu partition)

#### Q0.1

Both tests completed 20 steps with 864 atoms using expected number of MPI ranks: 1, 2, 4 for task 2 and 2 on one node for task 3 and i did not need to change scripts after tests.

## Task 1: First job

#### Q1.1

| Node name | Sockets | Cores per socket | Threads per core |
| --- | ---: | ---: | ---: |
| ant30 | 2 | 14 | 2 |

The job ran on `ant30`. A node is one computer. It has two CPU sockets, with 14 physical cores in each socket. Each core has two hardware threads. [Slide: “MPI Terminology”]

#### Q1.2

The array job id was 6763, the array job id identifies whole group and the array task id is index of one element (0, 1, 2), in sacct every element identified by group id and its index for example 6763_0

Slurm also gives each array element its own job ID.

- logs/warmup_6763_0.out: alpha on ant30
- logs/warmup_6763_1.out: beta on ant30
- logs/warmup_6763_2.out: gamma on ant31

#### Q1.3

I used these options in job 6775 on ant30:

```bash
SRUN_OPTS="--hint=nomultithread --cpu-bind=verbose --distribution=block:block"
```

| Rank   | Allowed CPU | Core | Socket |
| ------ | ----------- | ---- | ------ |
| Rank 0 | 0           | 0    | 0      |
| Rank 1 | 2           | 2    | 0      |
| Rank 2 | 4           | 4    | 0      |
| Rank 3 | 6           | 6    | 0      |

```text
rank 3 on ant30: allowed CPUs  6
rank 2 on ant30: allowed CPUs  4
rank 1 on ant30: allowed CPUs  2
rank 0 on ant30: allowed CPUs  0
```

Relevant lines from `lscpu -e` for job 6775:

```text
CPU CORE SOCKET
  0    0      0
  2    2      0
  4    4      0
  6    6      0
 28    0      0
 30    2      0
 32    4      0
 34    6      0
```

I matched each allowed CPU to the core and socket shown by lscpu, each rank was bound to a different physical core on socket number 0.

In job 6776 i ran same test without these options and all four ranks showed allowed CPU 0-55 so none was bound to a specific core.

#### Q1.4

(a) The five parts are initialization, system definition, settings, monitoring, and run. 'pair_style' goes in settings because it tells LAMMPS how atoms interact with each others. 'run' starts the simulation. 'boundary p p p' makes box periodic in all three directions. 'units lj' uses reduced lennard jones units.

(b) In tutorial atoms starts at random positions so some can be too close. Minimization helps lower energy before run. In 'in.lj' atoms start on ordered FCC lattice so this setup does not need same step.

## Task 2: Single-node strong scaling

#### Q2.1

I ran LAMMPS with `srun -n "$N" --mpi=pmix --hint=nomultithread --cpu-bind=verbose --distribution=block:block`.
I used `--hint=nomultithread` to use only one hardware thread per physical core and `--distribution=block:block` to keep ranks together on same socket where possible.
I used `--cpu-bind=verbose` to print CPU binding so i could check where each rank ran.

#### Q2.2

| Ranks | Grid  | Loop time (s) | Speedup | Efficiency |
| ----: | ----- | ------------: | ------: | ---------: |
|     1 | 1x1x1 |       905.783 |   1.000 |      1.000 |
|     2 | 1x1x2 |       451.859 |   2.005 |      1.002 |
|     4 | 1x2x2 |       237.193 |   3.819 |      0.955 |
|    14 | 1x2x7 |       79.6003 |  11.379 |      0.813 |
|    28 | 2x2x7 |       37.6836 |  24.037 |      0.858 |

![Measured and ideal speedup and efficiency](figures/task2_scaling.png)

Figure: Strong scaling on one node with NCELL = 42 (296,352 atoms).

#### Q2.3

The import region is 2.8 σ wide and i added cutoff(2.5 σ) and the neighbor skin (0.3 σ) from `in.lj`.

#### Q2.4

Efficiency first fell below 90% at 14 ranks going from 95.5% at 4 ranks to 81.3% at 14 ranks for each component i calculated the average time per rank as its share times loop time then muliplied by the number of ranks to get rank seconds.

| Ranks | Pair (s/rank) | Neigh (s/rank) | Comm (s/rank) | Pair (rank-s) | Neigh (rank-s) | Comm (rank-s) |
| ----: | ------------: | -------------: | ------------: | ------------: | -------------: | ------------: |
|     4 |        195.76 |          28.51 |          7.00 |        783.02 |         114.04 |         27.99 |
|    14 |         62.76 |           8.61 |          5.53 |        878.71 |         120.58 |         77.45 |
|    28 |         29.56 |           4.25 |          2.95 |        827.65 |         119.02 |         82.62 |

From 4 to 14 ranks communication increased by about 49 rank seconds but pair calculation increased by about 96 rank seconds so communication explains only part of drop. From 14 to 28 ranks efficiency increased to 85.8% even communication grew slightly.

Pair and neighbor work took fewer rank seconds and using second socket may reduced competition for memory bandwidth but timings alone can not confirm that.

Using only measured 14 rank speedup i solved Amdahl's law `f = (1/S(14) - 1/14) / (1 - 1/14) = 0.01772` this predicts a 28 rank speedup of 18.94 below the measured 24.037.

## Task 3: One node vs. two nodes (large system)

#### Q3.1

| Layout | Loop time (s) | Comm share (%) | R = T_C / T_B |
| ------ | ------------: | -------------: | ------------: |
| A      |       302.793 |           6.28 |               |
| B      |       138.372 |           6.44 |               |
| C      |       144.984 |          12.37 |         1.048 |

Rank placement for layout C:

```text
14 ant30
14 ant31
```

#### Q3.2

Layout C took 6.612 seconds longer than layout B so it was 4.78% slower and the main difference was communication where the average commucnication time increased from 8.918 seconds to 17.928 seconds and pair time fell from 106.870 seconds to 106.000 seconds and Neigh time changed only slightly from 14.518 seconds to 14.588 seconds.

#### Q3.3

I used layout A as a reference. It took 302.793 seconds with 14 ranks on one socket. If doubling  ranks gave exactly twice the speed I would expect 151.397 seconds. Layout B took 138.372 seconds about 13 seconds less than that estimate. I saw a similar result in task 2 where going from 14 to 28 ranks on one node gave a 2.11× speedup.

B uses two sockets on one node while C uses one socket on each of two nodes. Since changing the socket layout already affected performance on one node I can not treat the full 6.612 seconds difference between B and C as network overhead.

#### Q3.4

The box side length is `L = (1000188 / 0.86)^(1/3) = 105.16 σ`. Each layer has area `L²` and is `2.8 σ` thick. With two boundaries and two directions. I get `4 × L² × 2.8 × 0.86 ≈ 106522` atoms sent per step.

Each atom uses 24 bytes so at 10 Gbit/s the transfer takes about 2045 µs per step and in layout C the log gives `17.928 s / 5000 = 3586 µs` of communication per step and estimated transfer time is already more than half of the measured time so bandwidth likely matters. The log also includes communication within each node so it does not show how much of the remaining time is due to network latency.

## Task 4: Resources, accounting and scheduling

#### Q4.1

| Job      | Elapsed (s) | NCPUS | Core-hours | CPU efficiency |
| -------- | ----------: | ----: | ---------: | -------------: |
| 1rank    |         908 |    56 |     14.124 |         0.0178 |
| layout B |         146 |    56 |      2.271 |         0.4736 |
| layout C |         158 |   112 |      4.916 |         0.2289 |

The 1 rank job used only one MPI rank  but --exclusive reserved the whole node. Slurm counted 56 CPUs so the CPU efficiency was only 1.78%. For a benchmark reserving the node keeps other jobs from affecting the timing. For a regular run it wastes resources if most of the CPUs are not used.

#### Q4.2

- `6738`: 0 s
- `6763_0`: 0 s
- `6763_1`: 1 s
- `6763_2`: 1 s
- `6775`: 1 s
- `6776`: 1 s
- `6821_0` (test): 0 s
- `6821_1` (test): 1 s
- `6821_2` (test): 1 s
- `6824` (test): 0 s
- `6849_0`: 0 s
- `6849_1`: 908 s
- `6849_2`: 1361 s
- `6849_3`: 1605 s
- `6849_4`: 1691 s
- `7004`: 0 s
- `7005`: 1 s
- `7006`: 0 s
- `7007`: 0 s

6849_4 waited the longest at 1691 seconds. The %1 limit let only one array element run at a time so it waited for the four earlier elements to finish. With backfill Slurm can start a job in a free slot if its time limit fits and it does not delay a higher priority job. A realistic time limit can help my job start sooner.
