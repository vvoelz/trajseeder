#!/bin/bash
#SBATCH --job-name=trajseeder-verify
#SBATCH --partition= < FILL ME IN! >
#SBATCH --cpus-per-task=8
#SBATCH --mem=8G
#SBATCH --output=trajseed-%A_%a.out

PROJECT_DIR="${1:?usage: verify.sh <project_dir> <max_number>}"

echo "Verifying job ${SLURM_ARRAY_TASK_ID} in ${PROJECT_DIR}"
trajseeder verify "$PROJECT_DIR" "$SLURM_ARRAY_TASK_ID"


# USAGE:
# sbatch --array=0-100 verifyBash.sh traj_project