"""
Generar 3 simulaciones extremas para mostrar como muestras clickeables en la web.
Criterios:
  1. Clasificación Top 8 con mínimos puntos posibles (buscar equipo B4 en Top 8 con <= 8 pts)
  2. Eliminación con máximos puntos posibles (buscar equipo eliminado rk>=25 con >= 12 pts)
  3. Empate masivo en el corte del Play-Off (>= 10 equipos con mismos pts en rk 24)

Output: simulaciones_extremas_muestras.json con la clasificación completa de cada caso.
"""

import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Importar motor del script de simulaciones especiales
from extraer_simulaciones_especiales import construir_pares_base, simular_torneo

MAX_ITERS = 500_000
resultados = {"min_pts_top8": None, "max_pts_eliminado": None, "empate_extremo": None}

# Track bests
best_min_pts = 999
best_max_elim = 0
best_empate = 0

print("Buscando 3 simulaciones extremas...")
pares = construir_pares_base()

for i in range(1, MAX_ITERS + 1):
    r = simular_torneo(pares)
    c = r["clasificacion"]

    # 1. Clasificación con mínimos puntos
    for e in c[:8]:  # Top 8
        if e["pts"] < best_min_pts:
            best_min_pts = e["pts"]
            resultados["min_pts_top8"] = {
                "titulo": f"Clasificación Top 8 con {e['pts']} pts",
                "descripcion": f"{e['equipo']} (B{e['bombo']}) se clasificó directamente a octavos con solo {e['pts']} puntos, terminando en el puesto {e['rk']}.",
                "protagonista": e["equipo"],
                "clasificacion": c
            }
            print(f"  [{i:,}] Mejor min Top 8: {e['equipo']} con {e['pts']} pts (rk {e['rk']})")

    # 2. Eliminación con máximos puntos
    for e in c[24:]:  # Eliminados
        if e["pts"] > best_max_elim:
            best_max_elim = e["pts"]
            resultados["max_pts_eliminado"] = {
                "titulo": f"Eliminado con {e['pts']} pts",
                "descripcion": f"{e['equipo']} (B{e['bombo']}) acumuló {e['pts']} puntos pero fue eliminado directamente en el puesto {e['rk']}.",
                "protagonista": e["equipo"],
                "clasificacion": c
            }
            print(f"  [{i:,}] Mejor max eliminado: {e['equipo']} con {e['pts']} pts (rk {e['rk']})")

    # 3. Empate masivo en corte 24
    pts_24 = c[23]["pts"]
    empatados = sum(1 for e in c if e["pts"] == pts_24)
    if empatados > best_empate:
        best_empate = empatados
        resultados["empate_extremo"] = {
            "titulo": f"{empatados} equipos empatados a {pts_24} pts",
            "descripcion": f"{empatados} equipos terminaron con exactamente {pts_24} puntos en la barrera del Play-Off. Solo el goal average decide quién pasa.",
            "pts_corte": pts_24,
            "num_empatados": empatados,
            "clasificacion": c
        }
        print(f"  [{i:,}] Mejor empate masivo: {empatados} equipos a {pts_24} pts")

    if i % 100_000 == 0:
        print(f"  ... {i:,} iters | min_top8={best_min_pts} | max_elim={best_max_elim} | max_emp={best_empate}")

output = os.path.join(os.path.dirname(__file__), '..', 'webapp_resultados', 'simulaciones_extremas_muestras.json')
with open(output, 'w', encoding='utf-8') as f:
    json.dump(resultados, f, ensure_ascii=False, indent=2)

print(f"\n📦 JSON guardado: {output}")
print(f"   min_top8={best_min_pts} | max_elim={best_max_elim} | max_emp={best_empate}")
