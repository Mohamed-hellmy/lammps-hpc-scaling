#!/usr/bin/env bash
# Task 2: strong scaling on one node, as a job array.
# Each array element runs the same simulation with a different number of MPI ranks.
# Fill in every line marked TODO. Submit with: sbatch 02_scaling.sbatch
# Make sure params.env exists first (./params.sh <matriculation number>).
#
# TEST RUN (mandatory, before the real submission): the same script, with a tiny system on the small
# `cpu` partition (ncell 6, 20 steps; only the first three array elements = 1, 2 and 4 ranks):
#   TEST=1 sbatch --partition=cpu --ntasks=4 --array=0-2 --time=00:10:00 \
#       --output=logs/test_scaling_%A_%a.out 02_scaling.sbatch
# Test timings are not measurements. Do not use them in the report.

#SBATCH --job-name=scaling
#SBATCH --partition=rz-cpu-large
#SBATCH --nodes=1
# TODO: --ntasks. Hint: all array elements get the same allocation, so it must be big enough for the
#       LARGEST case. `srun -n` below starts only as many ranks as one element needs.
#SBATCH --ntasks=28
#SBATCH --exclusive
# TODO: --array. Hint: 5 rank counts -> 5 indices. Add the suffix %1 (e.g. 0-4%1) so that only one
#       element runs at a time, which is friendlier to the other students; see `man sbatch`.
#SBATCH --array=0-4%1
#SBATCH --time=01:00:00
#SBATCH --output=logs/scaling_%A_%a.out

# Do NOT increase --time. Jobs are limited to 1 hour on purpose.

if sed -e '/^[[:space:]]*#SBATCH/!{/^[[:space:]]*#/d}' "$0" | grep -q 'TO''DO'; then echo "Fill in all placeholders first" >&2; exit 1; fi

mkdir -p logs
source params.env

STEPS=5000
PREFIX=scaling
if [ "${TEST:-0}" = 1 ]; then NCELL=6; STEPS=20; PREFIX=test_scaling; fi

# Rank counts of the scaling series: 1 2 4 14 28
# TODO: the list, in the order of the array indices (bash array: RANKS=(a b c)).
RANKS=(1 2 4 14 28)
N=${RANKS[$SLURM_ARRAY_TASK_ID]}

# TODO: module load ... (see `module avail`)
module load openmpi/5.0.8-kcoldfz/gcc/15.2.0/lammps/20250722.3 || exit 1

# TODO: the srun placement options you found in Task 1.3 (01c_binding_check.sbatch).
# The cluster also requires the PMIx launcher for LAMMPS: keep --mpi=pmix in SRUN_OPTS
# (check `srun --mpi=list`). Explain your placement choice in the report.
SRUN_OPTS="--mpi=pmix --hint=nomultithread --cpu-bind=verbose --distribution=block:block"

echo "Running on $(hostname) with $N ranks"
srun -n "$N" $SRUN_OPTS lmp -in in.lj \
    -var ncell "$NCELL" -var rho "$RHO" -var seed "$SEED" -var steps "$STEPS" \
    -log logs/${PREFIX}_n${N}.log
