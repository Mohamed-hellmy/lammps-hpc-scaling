#!/usr/bin/env bash
# Task 1.2: a first job array (warm-up for Task 2).
# An array starts several copies of this script; each copy gets its own $SLURM_ARRAY_TASK_ID.
# Fill in every line marked TODO. Submit with: sbatch 01b_array_warmup.sbatch

#SBATCH --job-name=warmup
#SBATCH --partition=rz-cpu-large
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=00:02:00
#SBATCH --array=0-2
#SBATCH --output=logs/warmup_%A_%a.out
# TODO (hint): `man sbatch`, option --array. We want three array elements with the indices 0, 1, 2.
# %A in the output name is the array job ID, %a the index of the element.

# Stop with a clear message if a TODO was left in this file.
if sed -e '/^[[:space:]]*#SBATCH/!{/^[[:space:]]*#/d}' "$0" | grep -q 'TO''DO'; then echo "Fill in all placeholders first" >&2; exit 1; fi

mkdir -p logs

# The same index selects a different value for every element:
WORDS=(alpha beta gamma)
echo "Array job $SLURM_ARRAY_JOB_ID, element $SLURM_ARRAY_TASK_ID on $(hostname): ${WORDS[$SLURM_ARRAY_TASK_ID]}"
