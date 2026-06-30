import csv
import json
import os
import re
import sys
import time
from collections import defaultdict

ARCHIVO_DATOS = "dataset_10M_completo.csv"
ARCHIVO_DATOS_ALT = os.path.abspath(os.path.join(
    os.path.dirname(__file__), '..', 'datos', '2_SALIDA', 'TFG_DATASET_CLASIFICACIONES.csv'
))
ARCHIVOS_WEB = [
    os.path.abspath(os.path.join(
        os.path.dirname(__file__), '..', 'webapp_resultados', 'histogramas_crudos_v2.json'
    )),
    os.path.abspath(os.path.join(
        os.path.dirname(__file__), '..', 'webapp_tfg', 'public', 'histogramas_crudos_v2.json'
    )),
]
EXPECTED_RANKS = set(range(1, 37))

BOMBOS_DATA = {
    "Manchester City": 1, "Real Madrid": 1, "Bayern München": 1, "Paris Saint-Germain": 1,
    "Liverpool": 1, "Inter": 1, "Chelsea": 1, "Borussia Dortmund": 1, "Barcelona": 1,
    "Arsenal": 2, "Bayer Leverkusen": 2, "Atlético de Madrid": 2, "Benfica": 2,
    "Atalanta": 2, "Villarreal": 2, "Juventus": 2, "Eintracht Frankfurt": 2, "Club Brugge": 2,
    "Tottenham": 3, "PSV": 3, "Ajax": 3, "Napoli": 3, "Sporting CP": 3, "Olympiacos": 3,
    "Slavia Praha": 3, "Bodo/Glimt": 3, "Marseille": 3,
    "FC Copenhagen": 4, "Monaco": 4, "Galatasaray": 4, "Union Saint-Gilloise": 4,
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4
}
ALIAS_DATA = {
    "Bayern Munich": "Bayern München",
    "Atletico Madrid": "Atlético de Madrid",
    "Man City": "Manchester City",
    "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid",
    "Copenhagen": "FC Copenhagen",
}


_BOMBOS_CANONICOS = {
    "Manchester City": 1, "Real Madrid": 1, "Bayern München": 1, "Paris Saint-Germain": 1,
    "Liverpool": 1, "Inter": 1, "Chelsea": 1, "Borussia Dortmund": 1, "Barcelona": 1,
    "Arsenal": 2, "Bayer Leverkusen": 2, "Atlético de Madrid": 2, "Benfica": 2,
    "Atalanta": 2, "Villarreal": 2, "Juventus": 2, "Eintracht Frankfurt": 2, "Club Brugge": 2,
    "Tottenham": 3, "PSV": 3, "Ajax": 3, "Napoli": 3, "Sporting CP": 3, "Olympiacos": 3,
    "Slavia Praha": 3, "Bodo/Glimt": 3, "Marseille": 3,
    "FC Copenhagen": 4, "Monaco": 4, "Galatasaray": 4, "Union Saint-Gilloise": 4,
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4
}
_ALIAS_CANONICOS = {
    "Bayern Munich": "Bayern München",
    "Bayern MÃ¼nchen": "Bayern München",
    "Atletico Madrid": "Atlético de Madrid",
    "AtlÃ©tico de Madrid": "Atlético de Madrid",
    "Man City": "Manchester City",
    "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid",
    "Copenhagen": "FC Copenhagen",
}
BOMBOS_DATA = _BOMBOS_CANONICOS
ALIAS_DATA = _ALIAS_CANONICOS

def normalizar_nombre(team):
    limpio = re.sub(r'\d+$', '', str(team)).strip()
    if limpio in BOMBOS_DATA:
        return limpio
    if limpio in ALIAS_DATA:
        return ALIAS_DATA[limpio]
    for alias, canonico in ALIAS_DATA.items():
        if alias.lower() == limpio.lower():
            return canonico
    return limpio


def obtener_bombo(team):
    return BOMBOS_DATA.get(normalizar_nombre(team), 4)


def limpiar_y_validar_sim(rows):
    limpia = []
    ranks = set()
    teams = set()

    for row in rows:
        rk = row["rk"]
        pts = row["pts"]
        losses = row["l"]
        team = normalizar_nombre(row["team"])

        if team not in BOMBOS_DATA:
            return None
        if rk < 1 or rk > 36 or pts < 0 or pts > 24 or losses < 0 or losses > 8:
            return None
        if rk in ranks or team in teams:
            return None

        ranks.add(rk)
        teams.add(team)
        limpia.append({
            "rk": rk,
            "team": team,
            "pts": pts,
            "l": losses,
            "bombo": obtener_bombo(team),
        })

    if len(limpia) != 36 or ranks != EXPECTED_RANKS:
        return None

    limpia.sort(key=lambda x: x["rk"])
    return limpia


def procesar_simulacion(sim_id, rows, state):
    clasif = limpiar_y_validar_sim(rows)
    if clasif is None:
        state["skipped_simulations"] += 1
        return

    state["sim_count"] += 1

    rank1 = clasif[0]
    rank8 = clasif[7]
    rank9 = clasif[8]
    rank24 = clasif[23]
    rank36 = clasif[-1]

    state["hist_corte_8"][rank8["pts"]] += 1
    state["hist_corte_24"][rank24["pts"]] += 1
    state["hist_pts_puesto1"][rank1["pts"]] += 1
    state["hist_pts_puesto36"][rank36["pts"]] += 1
    state["hist_gap_8_9"][rank8["pts"] - rank9["pts"]] += 1

    pot1_in_top8 = sum(1 for e in clasif[:8] if e["bombo"] == 1)
    pot4_in_top24 = sum(1 for e in clasif[:24] if e["bombo"] == 4)
    empatados_corte_24 = sum(1 for e in clasif if e["pts"] == rank24["pts"])
    eliminados_mismo_corte = sum(1 for e in clasif[24:] if e["pts"] == rank24["pts"])

    state["hist_pot1_top8"][pot1_in_top8] += 1
    state["hist_pot4_top24"][pot4_in_top24] += 1
    state["hist_empate_corte_24"][empatados_corte_24] += 1
    state["total_corte_por_pts"][rank24["pts"]] += 1
    state["eliminados_con_puntos_corte"][rank24["pts"]] += eliminados_mismo_corte
    if eliminados_mismo_corte > 0:
        state["sims_con_eliminados_corte"][rank24["pts"]] += 1

    if rank8["pts"] < state["min_pts_top8"]["pts"]:
        state["min_pts_top8"] = {"pts": rank8["pts"], "sim_id": sim_id, "equipo": rank8["team"]}

    peor_eliminado = max(clasif[24:], key=lambda e: e["pts"])
    if peor_eliminado["pts"] > state["max_pts_eliminado"]["pts"]:
        state["max_pts_eliminado"] = {
            "pts": peor_eliminado["pts"],
            "sim_id": sim_id,
            "equipo": peor_eliminado["team"],
            "rk": peor_eliminado["rk"]
        }

    for equipo in clasif:
        pts = equipo["pts"]
        rk = equipo["rk"]
        bombo = equipo["bombo"]
        team = equipo["team"]

        state["equipo_total"][team] += 1
        if rk <= 8:
            state["equipo_top8"][team] += 1
        if rk <= 24:
            state["equipo_top24"][team] += 1

        state["puntos_bombo_acum"][bombo] += pts
        state["conteo_bombo_acum"][bombo] += 1

        if rk <= 8 and bombo == 4:
            state["pot4_in_top8"] += 1

        if pts == 24:
            state["fases_perfectas"] += 1

        if 0 <= pts <= 24:
            state["hist_posicion_por_puntos"][pts][rk] += 1


def main():
    if os.path.exists(ARCHIVO_DATOS):
        archivo = ARCHIVO_DATOS
    elif os.path.exists(ARCHIVO_DATOS_ALT):
        archivo = ARCHIVO_DATOS_ALT
    else:
        print("Error: No se encuentra el dataset.")
        print(f"Buscado en: {ARCHIVO_DATOS}")
        print(f"Y en: {ARCHIVO_DATOS_ALT}")
        sys.exit(1)

    print("ESTUDIO DE ANOMALIAS v2 - Extraccion Exhaustiva")
    print(f"Archivo: {archivo}")
    print(f"Tamaño: {os.path.getsize(archivo) / (1024 ** 3):.1f} GB")

    state = {
        "hist_corte_8": defaultdict(int),
        "hist_corte_24": defaultdict(int),
        "hist_posicion_por_puntos": {p: defaultdict(int) for p in range(25)},
        "hist_pot1_top8": defaultdict(int),
        "hist_pot4_top24": defaultdict(int),
        "hist_empate_corte_24": defaultdict(int),
        "hist_gap_8_9": defaultdict(int),
        "hist_pts_puesto1": defaultdict(int),
        "hist_pts_puesto36": defaultdict(int),
        "eliminados_con_puntos_corte": defaultdict(int),
        "total_corte_por_pts": defaultdict(int),
        "sims_con_eliminados_corte": defaultdict(int),
        "puntos_bombo_acum": {1: 0, 2: 0, 3: 0, 4: 0},
        "conteo_bombo_acum": {1: 0, 2: 0, 3: 0, 4: 0},
        "equipo_top8": defaultdict(int),
        "equipo_top24": defaultdict(int),
        "equipo_total": defaultdict(int),
        "min_pts_top8": {"pts": 24, "sim_id": None, "equipo": None},
        "max_pts_eliminado": {"pts": 0, "sim_id": None, "equipo": None, "rk": None},
        "fases_perfectas": 0,
        "pot4_in_top8": 0,
        "sim_count": 0,
        "skipped_simulations": 0,
        "line_count": 0,
    }

    start_time = time.time()

    with open(archivo, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.reader(f)
        try:
            headers = next(reader)
            idx_sim = headers.index('sim_id')
            idx_rk = headers.index('Rk')
            idx_team = headers.index('team')
            idx_pts = headers.index('pts')
            idx_l = headers.index('L')
        except ValueError:
            print(f"Cabecera incorrecta. Encontrado: {headers}")
            sys.exit(1)

        current_sim_id = None
        current_rows = []

        for row in reader:
            state["line_count"] += 1
            if state["line_count"] % 50000000 == 0:
                elapsed = time.time() - start_time
                print(f"Procesadas {state['line_count']:,} filas ({elapsed:.0f}s)")

            try:
                sim_id = int(row[idx_sim])
                rk = int(row[idx_rk])
                team = row[idx_team]
                pts = int(row[idx_pts])
                l = int(row[idx_l])
            except (ValueError, IndexError):
                continue

            if current_sim_id is not None and current_sim_id != sim_id:
                procesar_simulacion(current_sim_id, current_rows, state)
                current_rows = []

            current_sim_id = sim_id
            current_rows.append({"rk": rk, "team": team, "pts": pts, "l": l})

        if current_sim_id is not None and current_rows:
            procesar_simulacion(current_sim_id, current_rows, state)

    elapsed = time.time() - start_time
    print(f"Procesamiento completado: {state['line_count']:,} filas, {state['sim_count']:,} simulaciones validas en {elapsed:.1f}s")
    print(f"Simulaciones descartadas: {state['skipped_simulations']:,}")

    os.makedirs("resultados_v2", exist_ok=True)

    histogramas = {
        "hist_corte_8": dict(state["hist_corte_8"]),
        "hist_corte_24": dict(state["hist_corte_24"]),
        "hist_pot1_top8": dict(state["hist_pot1_top8"]),
        "hist_pot4_top24": dict(state["hist_pot4_top24"]),
        "hist_empate_corte_24": dict(state["hist_empate_corte_24"]),
    }

    for pts_val in range(25):
        dist = state["hist_posicion_por_puntos"][pts_val]
        if sum(dist.values()) > 100:
            histogramas[f"hist_posicion_{pts_val}pts"] = dict(dist)

    histogramas["hist_gap_8_9"] = dict(state["hist_gap_8_9"])
    histogramas["hist_pts_puesto1"] = dict(state["hist_pts_puesto1"])
    histogramas["hist_pts_puesto36"] = dict(state["hist_pts_puesto36"])

    elim_empate = {}
    for pts_val in sorted(state["total_corte_por_pts"].keys()):
        total_sims_con_corte = state["total_corte_por_pts"][pts_val]
        eliminados = state["eliminados_con_puntos_corte"].get(pts_val, 0)
        sims_con_eliminados = state["sims_con_eliminados_corte"].get(pts_val, 0)
        if total_sims_con_corte > 100:
            elim_empate[str(pts_val)] = {
                "sims_con_este_corte": total_sims_con_corte,
                "equipos_eliminados_con_mismos_pts": eliminados,
                "media_eliminados_por_sim": round(eliminados / total_sims_con_corte, 3),
                "pct_sims_con_eliminados": round(sims_con_eliminados / total_sims_con_corte * 100, 2)
            }
    histogramas["estudio_eliminacion_empate"] = elim_empate

    prob_equipo = {}
    for team_name in sorted(BOMBOS_DATA.keys()):
        total = state["equipo_total"].get(team_name, 0)
        if total > 0:
            prob_equipo[team_name] = {
                "bombo": BOMBOS_DATA[team_name],
                "pct_top8": round(state["equipo_top8"].get(team_name, 0) / total * 100, 3),
                "pct_top24": round(state["equipo_top24"].get(team_name, 0) / total * 100, 3),
                "pct_eliminado": round((total - state["equipo_top24"].get(team_name, 0)) / total * 100, 3),
            }
    histogramas["prob_por_equipo"] = prob_equipo

    puntos_medios_bombo = {}
    for bombo in [1, 2, 3, 4]:
        if state["conteo_bombo_acum"][bombo] > 0:
            puntos_medios_bombo[str(bombo)] = round(
                state["puntos_bombo_acum"][bombo] / state["conteo_bombo_acum"][bombo], 3
            )
    histogramas["puntos_medios_por_bombo"] = puntos_medios_bombo

    total_sims = state["sim_count"]
    prob_top8 = {}
    prob_top24 = {}
    for pts_val in range(25):
        q8 = sum(v for k, v in state["hist_corte_8"].items() if int(k) <= pts_val)
        q24 = sum(v for k, v in state["hist_corte_24"].items() if int(k) <= pts_val)
        prob_top8[str(pts_val)] = round(q8 / total_sims * 100, 4)
        prob_top24[str(pts_val)] = round(q24 / total_sims * 100, 4)
    histogramas["prob_clasificacion_top8"] = prob_top8
    histogramas["prob_clasificacion_top24"] = prob_top24

    histogramas["metadata_v2"] = {
        "total_simulaciones": state["sim_count"],
        "simulaciones_descartadas": state["skipped_simulations"],
        "total_filas": state["line_count"],
        "tiempo_cpu_segundos": round(elapsed, 1),
        "fases_perfectas": state["fases_perfectas"],
        "milagros_pot4_top8": state["pot4_in_top8"],
        "min_pts_top8": state["min_pts_top8"],
        "max_pts_eliminado": state["max_pts_eliminado"],
        "version": "v2.1"
    }

    output_path = "resultados_v2/histogramas_crudos_v2.json"
    with open(output_path, "w", encoding='utf-8') as jf:
        json.dump(histogramas, jf, indent=2, ensure_ascii=False)

    for archivo_web in ARCHIVOS_WEB:
        os.makedirs(os.path.dirname(archivo_web), exist_ok=True)
        with open(archivo_web, "w", encoding='utf-8') as jf_web:
            json.dump(histogramas, jf_web, indent=2, ensure_ascii=False)

    print(f"JSON generado: {output_path}")
    for archivo_web in ARCHIVOS_WEB:
        print(f"JSON web actualizado: {archivo_web}")
    print(f"Tamaño: {os.path.getsize(output_path) / 1024:.1f} KB")
    print(f"Claves: {len(histogramas)}")


if __name__ == "__main__":
    main()
