#!/bin/bash
#SBATCH --job-name=diag_tfg
#SBATCH --output=logs/diag_%j.out
#SBATCH --error=logs/diag_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --partition=standard

echo "--- 🚀 INICIANDO DIAGNÓSTICO DE DATOS ---"
echo "Fecha: $(date)"

module load Python/3.11.5-GCCcore-13.2.0

python3 diagnostico_nombres.py

echo "--- ✅ DIAGNÓSTICO FINALIZADO ---"
