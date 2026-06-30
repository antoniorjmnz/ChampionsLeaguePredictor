#!/bin/bash
#SBATCH --job-name=Audit_10M
#SBATCH --partition=standard
#SBATCH --output=logs/auditoria_%j.out
#SBATCH --error=logs/auditoria_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=12:00:00

# Cargar Python
module load Python/3.11.5-GCCcore-13.2.0

echo "============================================="
echo "TIEMPO DE INICIO AUDITORÍA: $(date)"
echo "VERIFICANDO LA INTEGRIDAD DE 1.44 BILLONES DE DATOS"
echo "============================================="

/usr/bin/time -v python auditoria_10M.py

echo "============================================="
echo "TIEMPO DE FINALIZACIÓN AUDITORÍA: $(date)"
echo "============================================="
