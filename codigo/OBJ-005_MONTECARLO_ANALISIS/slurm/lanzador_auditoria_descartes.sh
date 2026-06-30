#!/bin/bash
#SBATCH --job-name=aud_descartes
#SBATCH --output=logs/aud_descartes_%j.out
#SBATCH --error=logs/aud_descartes_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=04:00:00
#SBATCH --partition=standard

mkdir -p logs

module load Python/3.11.5-GCCcore-13.2.0 || python3 --version

echo "============================================="
echo "AUDITORIA DE DESCARTES DEL CSV DE CLASIFICACIONES"
echo "TIEMPO DE INICIO: $(date)"
echo "============================================="

/usr/bin/time -v python3 auditar_descartes_clasificaciones.py

echo "============================================="
echo "AUDITORIA FINALIZADA: $(date)"
echo "============================================="
