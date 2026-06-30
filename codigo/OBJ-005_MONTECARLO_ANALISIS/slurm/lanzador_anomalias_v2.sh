#!/bin/bash
#SBATCH --job-name=anomalias_v2
#SBATCH --output=logs/anomalias_v2_%j.out
#SBATCH --error=logs/anomalias_v2_%j.err
#SBATCH --time=12:00:00
#SBATCH --partition=standard
#SBATCH --ntasks=1
#SBATCH --mem=8G

echo "============================================="
echo "ESTUDIO DE ANOMALÍAS v2 — Extracción Exhaustiva"
echo "TIEMPO DE INICIO: $(date)"
echo " -> Memoria Solicitada: 8 GB"
echo "============================================="

# Crear directorio de logs si no existe
mkdir -p logs
mkdir -p resultados_v2

# Cargar Python
module load Python/3.11.5-GCCcore-13.2.0 || python3 --version

# Ejecutar script v2
/usr/bin/time -v python3 estudio_anomalias_v2.py

echo "============================================="
echo "PROCESO TERMINADO"
echo "TIEMPO DE FINALIZACIÓN: $(date)"
echo "============================================="
echo ""
echo "📦 Archivo generado: resultados_v2/histogramas_crudos_v2.json"
echo "📋 Copia este archivo a webapp_resultados/ y renómbralo a histogramas_crudos.json"
