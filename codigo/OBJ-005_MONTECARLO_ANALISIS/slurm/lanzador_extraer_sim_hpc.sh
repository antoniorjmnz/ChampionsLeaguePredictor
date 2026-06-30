#!/bin/bash
#SBATCH --job-name=extraer_sim_hpc
#SBATCH --output=logs/extraer_sim_hpc_%j.out
#SBATCH --error=logs/extraer_sim_hpc_%j.err
#SBATCH --time=02:00:00
#SBATCH --partition=standard
#SBATCH --ntasks=1
#SBATCH --mem=2G

echo "============================================="
echo "EXTRACCIÓN SIMULACIÓN HPC — Sim #8.403.396"
echo "TIEMPO DE INICIO: $(date)"
echo "============================================="

mkdir -p logs

module load Python/3.11.5-GCCcore-13.2.0 || python3 --version

/usr/bin/time -v python3 extraer_sim_hpc.py

echo "============================================="
echo "PROCESO TERMINADO"
echo "TIEMPO DE FINALIZACIÓN: $(date)"
echo "============================================="
echo ""
echo "📦 Archivo generado: simulaciones_extremas_hpc.json"
echo "📋 Descarga este archivo y pásalo a Claude para integrarlo en la web"
