#!/bin/bash
#SBATCH --job-name=muestras_vercel
#SBATCH --output=logs/muestras_vercel_%j.out
#SBATCH --error=logs/muestras_vercel_%j.err
#SBATCH --time=06:00:00
#SBATCH --partition=standard
#SBATCH --ntasks=1
#SBATCH --mem=4G

mkdir -p logs
module load Python/3.11.5-GCCcore-13.2.0 || python3 --version
python3 extraer_muestras_vercel.py --n 22000 --chunk 500
