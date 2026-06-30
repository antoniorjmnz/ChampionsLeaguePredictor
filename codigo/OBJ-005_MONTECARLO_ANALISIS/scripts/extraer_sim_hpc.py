"""
extraer_sim_hpc.py
==================
Extrae la clasificación completa de una simulación concreta del CSV de 71 GB
y la convierte al formato JSON que espera simulaciones_extremas_muestras.json.

Uso en Hércules:
    python3 extraer_sim_hpc.py

Prerequisito: TFG_DATASET_CLASIFICACIONES.csv en el directorio de trabajo
              (el CSV de 71 GB generado por integrador_masivo.py)

Salida: simulaciones_extremas_hpc.json  (mismo directorio de trabajo)
"""

import csv
import json
import os
import sys

# ── SIMULACIONES A EXTRAER ────────────────────────────────────────────────────
SIM_OBJETIVO = {
    8403396: "max_pts_eliminado",   # Liverpool 12 pts eliminado (rk 25)
}

# ── RUTA AL CSV ───────────────────────────────────────────────────────────────
POSIBLES_RUTAS = [
    "TFG_DATASET_CLASIFICACIONES.csv",
    os.path.join(os.path.dirname(__file__), "..", "datos", "2_SALIDA", "TFG_DATASET_CLASIFICACIONES.csv"),
    "dataset_clasificaciones_10M.csv",
]

# ── BOMBOS ───────────────────────────────────────────────────────────────────
BOMBOS = {
    "Manchester City": 1, "Real Madrid": 1, "Bayern München": 1, "Paris Saint-Germain": 1,
    "Liverpool": 1, "Inter": 1, "Chelsea": 1, "Borussia Dortmund": 1, "Barcelona": 1,
    "Arsenal": 2, "Bayer Leverkusen": 2, "Atlético de Madrid": 2, "Benfica": 2,
    "Atalanta": 2, "Villarreal": 2, "Juventus": 2, "Eintracht Frankfurt": 2, "Club Brugge": 2,
    "Tottenham": 3, "PSV": 3, "Ajax": 3, "Napoli": 3, "Sporting CP": 3, "Olympiacos": 3,
    "Slavia Praha": 3, "Bodo/Glimt": 3, "Marseille": 3,
    "FC Copenhagen": 4, "Monaco": 4, "Galatasaray": 4, "Union Saint-Gilloise": 4,
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4,
}
ALIAS = {
    "Bayern Munich": "Bayern München", "Atletico Madrid": "Atlético de Madrid",
    "Man City": "Manchester City", "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid", "Copenhagen": "FC Copenhagen",
}

def bombo(team):
    t = ALIAS.get(team, team)
    return BOMBOS.get(t, 4)

def zona(rk):
    if rk <= 8:  return "top8"
    if rk <= 24: return "playoff"
    return "elim"

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    archivo = None
    for ruta in POSIBLES_RUTAS:
        if os.path.exists(ruta):
            archivo = ruta
            break

    if not archivo:
        print("ERROR: No se encuentra el CSV de 71 GB.")
        print("Rutas buscadas:")
        for r in POSIBLES_RUTAS:
            print(f"  {r}")
        sys.exit(1)

    print(f"CSV encontrado: {archivo}")
    print(f"Buscando simulaciones: {list(SIM_OBJETIVO.keys())}")

    sims_encontradas = {}   # sim_id -> lista de filas
    pendientes = set(SIM_OBJETIVO.keys())
    lineas = 0

    with open(archivo, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        headers = next(reader)

        try:
            idx_sim  = headers.index("sim_id")
            idx_rk   = headers.index("Rk")
            idx_team = headers.index("team")
            idx_pts  = headers.index("pts")
            idx_w    = headers.index("W")
            idx_t    = headers.index("T")
            idx_l    = headers.index("L")
        except ValueError as e:
            print(f"ERROR: columna no encontrada en el CSV: {e}")
            print(f"Columnas disponibles: {headers}")
            sys.exit(1)

        for row in reader:
            lineas += 1
            if lineas % 10_000_000 == 0:
                print(f"  ... {lineas:,} filas leídas | pendientes: {pendientes}")
                if not pendientes:
                    break

            try:
                sim_id = int(row[idx_sim])
            except (ValueError, IndexError):
                continue

            if sim_id not in pendientes:
                continue

            try:
                rk   = int(row[idx_rk])
                team = row[idx_team].strip()
                pts  = int(row[idx_pts])
                w    = int(row[idx_w])
                t    = int(row[idx_t])
                l    = int(row[idx_l])
            except (ValueError, IndexError):
                continue

            if sim_id not in sims_encontradas:
                sims_encontradas[sim_id] = []

            sims_encontradas[sim_id].append({
                "rk":     rk,
                "equipo": team,
                "bombo":  bombo(team),
                "pts":    pts,
                "w":      w,
                "d":      t,
                "l":      l,
                "gf":     0,
                "gc":     0,
                "dg":     0,
                "zona":   zona(rk),
            })

            # Si ya tenemos los 36 equipos de esta sim, la damos por completa
            if len(sims_encontradas[sim_id]) == 36:
                sims_encontradas[sim_id].sort(key=lambda x: x["rk"])
                pendientes.discard(sim_id)
                print(f"  Sim #{sim_id} extraída ({SIM_OBJETIVO[sim_id]})")
                if not pendientes:
                    break

    print(f"\nTotal filas leídas: {lineas:,}")

    # ── Construir JSON de salida ──────────────────────────────────────────────
    resultado = {}

    for sim_id, clave in SIM_OBJETIVO.items():
        if sim_id not in sims_encontradas:
            print(f"AVISO: sim #{sim_id} no encontrada en el CSV.")
            continue

        clasif = sims_encontradas[sim_id]

        if clave == "max_pts_eliminado":
            # El protagonista es el equipo con más pts entre los eliminados (rk > 24)
            eliminados = [e for e in clasif if e["rk"] > 24]
            protagonista = max(eliminados, key=lambda e: e["pts"])
            resultado[clave] = {
                "titulo":      f"Eliminado con {protagonista['pts']} pts (HPC real)",
                "descripcion": (
                    f"{protagonista['equipo']} (B{protagonista['bombo']}) acumuló "
                    f"{protagonista['pts']} puntos en {protagonista['w']}V-{protagonista['d']}E-{protagonista['l']}D "
                    f"pero quedó eliminado en el puesto {protagonista['rk']}. "
                    f"Simulación HPC #{sim_id}."
                ),
                "protagonista": protagonista["equipo"],
                "clasificacion": clasif,
            }

    salida = "simulaciones_extremas_hpc.json"
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"\nJSON guardado: {salida}")
    for clave, datos in resultado.items():
        print(f"  {clave}: {datos['titulo']}")
        print(f"    Clasificación: {len(datos['clasificacion'])} equipos")

if __name__ == "__main__":
    main()
