#!/bin/bash
#SBATCH --job-name=Fusion_10M
#SBATCH --partition=standard
#SBATCH --output=logs/fusion_%j.out
#SBATCH --error=logs/fusion_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=12:00:00

# 1. Cargar el entorno Python del clúster Hércules
module load Python/3.11.5-GCCcore-13.2.0

echo "============================================="
echo "TIEMPO DE INICIO FUSIÓN: $(date)"
echo "INICIANDO FUSIÓN DEL DATASET (10 MILLONES)"
echo " -> Memoria Solicitada: 32 GB"
echo "============================================="

# 2. Ejecutamos el script de fusión en puro Python sin Pandas iterando en memoria temporal.
# Además, volvemos a usar time -v para perfilar la memoria del nodo final.
/usr/bin/time -v python fusionar_10M.py

echo "============================================="
echo "PROCESO TERMINADO - DATASET LISTO."
echo "TIEMPO DE FINALIZACIÓN FUSIÓN: $(date)"
echo "============================================="
