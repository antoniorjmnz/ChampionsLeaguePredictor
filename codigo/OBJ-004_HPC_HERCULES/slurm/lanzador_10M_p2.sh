#!/bin/bash
#SBATCH --job-name=10M_Draws
#SBATCH --partition=standard
#SBATCH --output=logs/10M_%A_%a.out
#SBATCH --error=logs/10M_%A_%a.err
#SBATCH --array=1-100
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=24:00:00                # Tiempo ampliado a 24h para prever colisiones

# 1. Cargar Python 
module load Python/3.11.5-GCCcore-13.2.0

# 2. Crear carpetas de salida
mkdir -p logs
mkdir -p resultados_10M/lote_${SLURM_ARRAY_TASK_ID}

# 3. MATEMÁTICAS DEL ARRAY (50.000 simulaciones por tarea)
# Truco: Sumamos 100 al TASK ID actual para que simule ser del 101 al 200.
REAL_TASK_ID=$(( SLURM_ARRAY_TASK_ID + 100 ))

SEMILLA_BASE=$(( 5000000 + (REAL_TASK_ID * 100000) ))

# ID INICIAL: Ahora cada lote suma de 50.000 en 50.000
ID_INICIAL=$(( 1 + (REAL_TASK_ID - 1) * 50000 ))

echo "============================================="
echo "INICIO DEL PROCESO: $(date)"
echo "Lanzando Lote ${REAL_TASK_ID} / 200 (Bloque 2)"
echo " -> Simulaciones (Calendarios): 50000"
echo " -> Rango de IDs: $ID_INICIAL hasta $((ID_INICIAL + 49999))"
echo " -> Semilla Base: $SEMILLA_BASE"
echo "============================================="

# 4. EJECUTAR Y MEDIR RECURSOS PARA EL PROFESOR
/usr/bin/time -v python hercules_batch.py \
    --nsims 50000 \
    --seed $SEMILLA_BASE \
    --start_id $ID_INICIAL \
    --timeout 2.0 \
    --cooldown 0.05 \
    --max-retries 50 \
    --outdir resultados_10M/lote_${REAL_TASK_ID}

echo "============================================="
echo "FIN DEL PROCESO: $(date)"
echo "============================================="