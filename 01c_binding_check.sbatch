#!/usr/bin/env bash
# Task 1.3: where do your MPI ranks run? Find the srun placement options you need in Tasks 2 and 3.
# Fill in the TODO, submit with: sbatch 01c_binding_check.sbatch, and read the output.

#SBATCH --job-name=binding
#SBATCH --partition=rz-cpu-large
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --exclusive
#SBATCH --time=00:02:00
#SBATCH --output=logs/binding_%j.out

mkdir -p logs

# TODO: placement options for srun. Requirements:
#   (a) one rank per physical core, no hyper-threads,
#   (b) every rank is bound (pinned) to its core,
#   (c) ranks fill the first socket before the second one is used.
# Hint: `man srun`. Three options are relevant: --hint, --cpu-bind, --distribution.
# Hint: compare the output with `lscpu -e` (which CPU numbers are hyper-thread siblings of each
#       other, which belong to socket 0?). Try with and without options and look at the difference.
# This job only tests placement and runs bash, so --mpi=pmix is not needed here.
# LAMMPS in Tasks 2 and 3 is launched with it (see the assignment hints).
SRUN_OPTS="--hint=nomultithread --cpu-bind=verbose --distribution=block:block"

if sed -e '/^[[:space:]]*#SBATCH/!{/^[[:space:]]*#/d}' "$0" | grep -q 'TO''DO'; then echo "Fill in all placeholders first" >&2; exit 1; fi

echo "Placement test with SRUN_OPTS=$SRUN_OPTS"
srun $SRUN_OPTS bash -c 'echo "rank $SLURM_PROCID on $(hostname): allowed CPUs $(taskset -cp $$ | cut -d: -f2)"'
lscpu -e=CPU,CORE,SOCKET
