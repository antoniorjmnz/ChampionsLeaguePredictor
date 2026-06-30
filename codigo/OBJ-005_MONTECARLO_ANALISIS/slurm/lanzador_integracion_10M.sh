#!/bin/bash
#SBATCH --job-name=MCarlo_10M
#SBATCH --output=logs/mc_fase3_%j.out
#SBATCH --error=logs/mc_fase3_%j.err
#SBATCH --time=12:00:00        
#SBATCH --mem=32G              
#SBATCH --cpus-per-task=1
#SBATCH --partition=standard

# Cargar Python moderno en el clúster Hércules
module load Python/3.11.5-GCCcore-13.2.0

echo "============================================="
echo "TIEMPO DE INICIO FASE 3: $(date)"
echo "LANZANDO MOTOR MONTE CARLO - INTEGRADOR MASIVO"
echo "============================================="

# Si el script y las carpetas están donde toca, lanzamos Python con rastreo de tiempo
/usr/bin/time -v python integrador_masivo.py

echo "============================================="
echo "TIEMPO DE FINALIZACIÓN FASE 3: $(date)"
echo "DATASET FINAL COMPLETADO EN: 2_SALIDA/TFG_DATASET_CLASIFICACIONES.csv"
echo "============================================="
