#!/bin/bash
# Activate fsm_env conda environment
# Usage: source activate_env.sh

# Find conda installation
if [ -f "$HOME/miniconda3/bin/conda" ]; then
    CONDA_PATH="$HOME/miniconda3"
elif [ -f "$HOME/anaconda3/bin/conda" ]; then
    CONDA_PATH="$HOME/anaconda3"
else
    echo "Error: Conda not found!"
    exit 1
fi

# Initialize conda for bash
eval "$($CONDA_PATH/bin/conda shell.bash hook)"

# Activate environment
conda activate fsm_env

echo "✅ fsm_env environment activated!"
echo "Python version: $(python --version)"
echo "Python path: $(which python)"
