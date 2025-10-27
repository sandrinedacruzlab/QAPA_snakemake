#!/bin/bash

# Create log directory
mkdir -p screen_logs

# Generate timestamp for screen output log file
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="screen_logs/${TIMESTAMP}_screen_debug.log"

# Redirect all output to a log file for debugging
exec > >(tee -a $LOG_FILE)
exec 2>&1

# Check for positional argument (config file)
if [ -z "$1" ]; then
    echo "Error: No config file provided."
    echo "Usage: $0 <config_file.yaml>"
    exit 1
fi
CONFIG_FILE="$1"
echo "Using config file: $CONFIG_FILE"

# Set SNAKEMAKE_PROFILE if not already set
export SNAKEMAKE_PROFILE="${SNAKEMAKE_PROFILE:-/staging/leuven/stg_00130/Projects/sbs_config/snakemake/profile/default}"
echo "Using Snakemake profile: $SNAKEMAKE_PROFILE"

# Create log directory
mkdir -p slurm_logs

# This function runs on the compute node
run_snakemake() {
    local config_file=$1
    source ~/.bashrc
    start_conda bioinfo
    echo "SNAKEMAKE_PROFILE - $SNAKEMAKE_PROFILE"
    echo "CONFIG_FILE - $config_file"
    
    snakemake -p \
        --use-singularity \
        --configfile "$config_file" \
        --executor slurm \
        -j 10 \
        --singularity-args "--bind /staging,/lustre1,/data,/vsc-hard-mounts,/local_scratch,/scratch" \
        --rerun-triggers mtime \
        --keep-going \
	--verbose \
	--nolock \
	--max-jobs-per-timespan "5/1m"
    
    echo 'Snakemake completed.'
}

# Export the function and variables so salloc can see them
export -f run_snakemake
export SNAKEMAKE_PROFILE
export CONFIG_FILE

run_snakemake $CONFIG_FILE

# Request allocation and run the function
#salloc -A lp_big_wice_cpu \
#    -p dedicated_big_bigmem \
#    --clusters=wice \
#    --time=2:00:00 \
#    --mem=8G \
#    --cpus-per-task=1 \
#    --ntasks-per-node=1 \
#    --nodes=1 \
#    --job-name=qapa_snakemake_run \
#    bash -c "run_snakemake '$CONFIG_FILE'"
