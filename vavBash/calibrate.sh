#!/bin/bash
#SBATCH --job-name=trajseed
#SBATCH --partition= < FILL ME IN! >
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --output=trajseed-%j.out

set -euo pipefail
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENMM_CPU_THREADS="$SLURM_CPUS_PER_TASK"

cd <Parent directory of your project, NOT your project directory.>

echo 60 | <The python enviornment you have the trajseeder package in> calibrate proj_exemplars --parallelize 8


# Usage
# sbatch calibrate.sh