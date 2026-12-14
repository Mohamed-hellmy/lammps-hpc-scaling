# LAMMPS HPC Scaling

I benchmarked a Lennard-Jones molecular dynamics simulation on TH Deggendorf’s HexHPC cluster. I used Slurm to schedule the runs, MPI to distribute the work, and Python to analyze and plot the results.

## Single-node scaling

I kept the workload fixed at 296,352 atoms and 5,000 simulation steps and varied the number of MPI ranks on one node. Speedup is measured relative to the run with one rank.

| MPI ranks | Loop time (s) | Speedup |
| --------: | ------------: | ------: |
| 1         | 905.783       | 1.00×   |
| 2         | 451.859       | 2.00×   |
| 4         | 237.193       | 3.82×   |
| 14        | 79.600        | 11.38×  |
| 28        | 37.684        | 24.04×  |

![Measured speedup and parallel efficiency by MPI rank count](figures/task2_scaling.png)

With 28 ranks, the simulation loop took about 38 seconds compared with about 15 minutes on one rank. That gave a 24× speedup at roughly 86% parallel efficiency.

## One node vs. two nodes

For a larger simulation with about 1 million atoms, I kept the workload and total MPI rank count fixed. I compared 28 ranks on one node with 14 ranks on each of two nodes.

| Layout   | MPI ranks per node | Loop time (s) | Communication share |
| -------- | -----------------: | ------------: | ------------------: |
| One node | 28                 | 138.372       | 6.44%               |
| Two nodes | 14                | 144.984       | 12.37%              |

The two-node run was about 5% slower. LAMMPS reported that communication took a larger share of the runtime across two nodes, which helps explain the difference in this benchmark.

## Course context

I completed this project for the Optimization Methods course at TH Deggendorf, using course-provided templates and simulation inputs.