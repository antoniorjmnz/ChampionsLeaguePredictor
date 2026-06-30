# Datasets

Esta version publica del repositorio no incluye los datasets masivos generados
en Hercules.

## Incluido

- `datos_ejemplo/dataset_historico_limpio.csv`: historico limpio usado para
  construir la matriz de probabilidades.
- `datos_ejemplo/matriz_probabilidades.csv`: matriz empirica V/E/D por cruce
  de bombos.
- `datos_ejemplo/json_web_pequenos/`: JSON agregados y muestras reducidas para
  ejecutar la web en local.

## No incluido

- `dataset_10M_completo.csv`: dataset bruto de calendarios, aproximadamente
  71 GB.
- `TFG_DATASET_CLASIFICACIONES.csv`: dataset final de clasificaciones,
  aproximadamente 11 GB.
- `TFG_DATASET_CLASIFICACIONES.csv.gz`: version comprimida, aproximadamente
  1.6-1.7 GB.
- `resultados_10M/`: salidas parciales de los 200 lotes de SLURM.

Estos archivos se excluyen por tamano y porque no son adecuados para GitHub.

