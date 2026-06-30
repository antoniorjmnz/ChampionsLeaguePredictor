#!/bin/bash
#SBATCH --job-name=Analisis_TFG
#SBATCH --output=logs/analisis_%j.out
#SBATCH --error=logs/analisis_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --partition=standard

# Intentar cargar Python 3 (usa el comando que funcionó en los otros lanzadores)
module load Python/3.11.5-GCCcore-13.2.0 || python3 --version

echo "============================================="
echo "INICIANDO ANÁLISIS DE EXTREMOS (10M)"
echo "TIEMPO: $(date)"
echo "============================================="

# Ejecutar el script
python analizar_extremos.py

echo "============================================="
echo "ANÁLISIS FINALIZADO: $(date)"
echo "============================================="
