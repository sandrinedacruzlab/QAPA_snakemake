#!/bin/bash -l
#SBATCH --account=lp_big_wice_cpu
#SBATCH --partition=dedicated_big_bigmem
#SBATCH --clusters=wice
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --mem=7G
#SBATCH --cpus-per-task=2
#SBATCH --time=8:00:00
#SBATCH --job-name=qapa_snakemake_containers
#SBATCH --output=slurm_logs/%j.pull_containers.out
#SBATCH --error=slurm_logs/%j.pull_containers.err
#SBATCH --get-user-env

# Load base conda environment containing Snakemake installation
start_conda bioinfo

echo "Current directory: $PWD"

# Set SNAKEMAKE_PROFILE if not already set
export SNAKEMAKE_PROFILE="${SNAKEMAKE_PROFILE:-/staging/leuven/stg_00130/Projects/sbs_config/snakemake/profile/default}"
echo "Using Snakemake profile: $SNAKEMAKE_PROFILE"

# Check for positional argument (config file)
if [ -z "$1" ]; then
    echo "Error: No config file provided."
    echo "Usage: sbatch this_script.sh <config_file.yaml>"
    exit 1
fi

CONFIG_FILE="$1"
echo "Using config file: $CONFIG_FILE"

# Run the Snakemake pipeline
snakemake -p \
    --sdm apptainer \
    --configfile "$CONFIG_FILE" \
    --executor local \
    --cores 2 --resources mem_mb=3500 \
    --apptainer-args "--bind /staging,/lustre1,/data,/vsc-hard-mounts,/local_scratch,/scratch,/user" \
    --nolock \
    --verbose \
    --conda-create-envs-only

#    snakemake -p \
#        --sdm apptainer \
#        --configfile "$config_file" \
#        --executor slurm \
#        -j 10 \
#        --apptainer-args "--bind /staging,/lustre1,/data,/vsc-hard-mounts,/local_scratch,/scratch,/user" \
#        --rerun-triggers mtime \
#        --keep-going \
#        --verbose \
#        --nolock \
 #       --max-jobs-per-timespan "5/1m" \
 #       --conda-create-envs-only
