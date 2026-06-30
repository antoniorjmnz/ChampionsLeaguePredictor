# Simulador del nuevo formato de la UEFA Champions League

Trabajo Fin de Grado de Antonio Ruiz Jimenez, Universidad Pablo de Olavide, 2026.

Web desplegada: https://champions-tfg.vercel.app/

Repositorio publico preparado para documentar el proyecto, facilitar la revision del codigo y permitir la reproduccion de sus fases principales sin incluir datasets masivos.

## Resumen

Este proyecto estudia el nuevo formato de fase liga de la UEFA Champions League mediante simulacion masiva. El sistema genera calendarios validos mediante satisfaccion de restricciones, resuelve partidos de forma probabilistica a partir de una matriz historica victoria/empate/derrota y analiza millones de clasificaciones simuladas para estimar cortes de Top 8, Top 24, influencia de los bombos y escenarios extremos.

La ejecucion completa se realizo en el supercomputador Hercules del CICA, con cerca de 10 millones de simulaciones validas. La version publica incluye el codigo fuente, la memoria, la aplicacion web y datos pequenos de ejemplo, pero no los CSV masivos generados durante la ejecucion HPC.

## Estructura

```text
memoria/
  RuizJimenezAMemoria.pdf

codigo/
  OBJ-001_GENERADOR_TEMPORADA/       Generador CSP de calendarios
  OBJ-002_HISTORICO_FBREF/           ETL del historico FBref
  OBJ-003_MATRIZ_PROBABILIDADES/     Matriz empirica V/E/D
  OBJ-004_HPC_HERCULES/              Scripts SLURM y ejecucion en HPC
  OBJ-005_MONTECARLO_ANALISIS/       Integracion Monte Carlo y analisis

web/
  webapp_tfg/                        Aplicacion React/Vite

datos_ejemplo/
  dataset_historico_limpio.csv
  matriz_probabilidades.csv
  json_web_pequenos/
```

## Pipeline

1. OBJ-001: genera calendarios con 36 equipos, 8 rivales por club, 2 por bombo, restricciones de pais y reparto global 4/4 local-visitante.
2. OBJ-002: procesa HTML descargados de FBref, normaliza nombres de equipos y construye un historico limpio.
3. OBJ-003: calcula una matriz de probabilidades victoria/empate/derrota por cruce de bombos.
4. OBJ-004: lanza la generacion masiva en Hercules mediante SLURM.
5. OBJ-005: resuelve partidos por Monte Carlo, integra clasificaciones, audita descartes y genera JSON de resultados.
6. OBJ-006: publica los resultados en una aplicacion web.

## Ejecucion local del codigo Python

Requisitos recomendados:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install pandas beautifulsoup4 unidecode
```

Ejemplos:

```bash
cd codigo/OBJ-001_GENERADOR_TEMPORADA/scripts
python main.py
```

```bash
cd codigo/OBJ-003_MATRIZ_PROBABILIDADES/scripts
python matriz_probabilidades.py
```

La ejecucion completa de 10 millones de simulaciones no esta pensada para un ordenador local. Para eso se usaron los lanzadores SLURM incluidos en `codigo/OBJ-004_HPC_HERCULES/`.

## Ejecutar la web

```bash
cd web/webapp_tfg
npm install
npm run dev
```

La web publica esta disponible en:

https://champions-tfg.vercel.app/

## Datasets no incluidos

No se incluyen los datasets masivos:

- `dataset_10M_completo.csv` (~71 GB)
- `TFG_DATASET_CLASIFICACIONES.csv` (~11 GB)
- `TFG_DATASET_CLASIFICACIONES.csv.gz` (~1.6-1.7 GB)
- `resultados_10M/`
- `simulaciones_muestras.json` completo (~86 MB)

En su lugar se incluyen datos pequenos de ejemplo y una muestra reducida para que la web pueda ejecutarse en local.

## Resultados principales

- Simulaciones validas finales: 9.996.757
- Partidos simulados: 1.439.533.008
- Corte medio Top 8: 14,92 puntos
- Corte medio Top 24: 9,34 puntos
- Puntos medios por bombo: 14,536 / 12,192 / 10,353 / 7,700

## Limitaciones

- El modelo simula victoria, empate o derrota; no modela goles reales para desempates.
- La localia se equilibra globalmente como 4 partidos en casa y 4 fuera, pero no exige exactamente uno en casa y uno fuera contra cada bombo.
- Se permite un maximo de 3 rivales de una misma federacion extranjera, mientras que la regla UEFA real es mas restrictiva.
- Algunos JSON de la web son muestras interactivas y no sustituyen a los resultados agregados del experimento HPC.

## Licencias

El codigo se publica bajo licencia MIT. La memoria y documentacion academica se publican bajo CC BY-NC-ND 4.0.

