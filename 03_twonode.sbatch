#!/usr/bin/env bash
# Task 3: the same number of ranks on one node and distributed over two nodes.
# This script is submitted several times with different options on the command line:
#   sbatch --nodes=<n> --ntasks-per-node=<r> 03_twonode.sbatch
# The three measurement jobs (layouts A, B, C; see the assignment):
#   sbatch --nodes=1 --ntasks-per-node=14 03_twonode.sbatch    # A
#   sbatch --nodes=1 --ntasks-per-node=28 03_twonode.sbatch    # B
#   sbatch --nodes=2 --ntasks-per-node=14 03_twonode.sbatch    # C
# Note down the job ID printed by each sbatch for the report. The log name contains the layout,
# e.g. logs/layout_2x14.log. Everything else (partition, --exclusive, --time) is set below.
# Fill in every line marked TODO.
#
# TEST RUN (mandatory, before the real submissions): tiny system on the small `cpu` partition, which
# allows one node per job, so layout C is only emulated with 2 ranks on one node:
#   TEST=1 sbatch --partition=cpu --nodes=1 --ntasks-per-node=2 --time=00:10:00 \
#       --output=logs/test_layout_%j.out 03_twonode.sbatch
# Test timings are not measurements. Do not use them in the report.

#SBATCH --job-name=layout
#SBATCH --partition=rz-cpu-large
#SBATCH --exclusive
#SBATCH --time=01:00:00
#SBATCH --output=logs/layout_%j.out

# Do NOT increase --time. Jobs are limited to 1 hour on purpose.

if sed -e '/^[[:space:]]*#SBATCH/!{/^[[:space:]]*#/d}' "$0" | grep -q 'TO''DO'; then echo "Fill in all placeholders first" >&2; exit 1; fi

mkdir -p logs
source params.env

# Large system: NCELL * 3 / 2 cells per side (integer division).
CELLS=$((NCELL * 3 / 2))

STEPS=5000
PREFIX=layout
if [ "${TEST:-0}" = 1 ]; then CELLS=6; STEPS=20; PREFIX=test_layout; fi

# TODO: module load ... (as in Task 2)
module load openmpi/5.0.8-kcoldfz/gcc/15.2.0/lammps/20250722.3 || exit 1

# TODO: the same launcher and placement options as in Tasks 1.3 and 2.
# Keep --mpi=pmix (required by the cluster) in SRUN_OPTS.
SRUN_OPTS="--mpi=pmix --hint=nomultithread --cpu-bind=verbose --distribution=block:block"

# Proof of where your ranks really run (keep this output for the report).
srun hostname | sort | uniq -c

srun $SRUN_OPTS lmp -in in.lj \
    -var ncell "$CELLS" -var rho "$RHO" -var seed "$SEED" -var steps "$STEPS" \
    -log logs/${PREFIX}_${SLURM_JOB_NUM_NODES}x${SLURM_NTASKS_PER_NODE}.log
