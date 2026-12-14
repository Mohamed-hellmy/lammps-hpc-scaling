#!/usr/bin/env bash
# Task 1: your first job.
# Fill in every line marked TODO, then submit with: sbatch 01_hello.sbatch
# Which partition? Find out with `sinfo` and the rules in the assignment (Section 2).

#SBATCH --job-name=hello
#SBATCH --partition=rz-cpu-large
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=00:02:00
#SBATCH --output=logs/hello_%j.out

# Stop with a clear message if a TODO was left in this file.
if sed -e '/^[[:space:]]*#SBATCH/!{/^[[:space:]]*#/d}' "$0" | grep -q 'TO''DO'; then echo "Fill in all placeholders first" >&2; exit 1; fi

mkdir -p logs

echo "Job $SLURM_JOB_ID on $(hostname)"
lscpu
scontrol show job "$SLURM_JOB_ID"

module load openmpi/5.0.8-kcoldfz/gcc/15.2.0/lammps/20250722.3 || exit 1
lmp -h | head -n 15
