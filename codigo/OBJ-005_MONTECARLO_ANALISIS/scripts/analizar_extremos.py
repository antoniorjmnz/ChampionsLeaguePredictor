import csv
import json
import os
import re

CARPETA_SIMULACION = os.path.abspath(os.path.dirname(__file__))
CARPETA_OUTPUT = os.path.abspath(os.path.join(CARPETA_SIMULACION, '..', 'datos', '2_SALIDA'))
ARCHIVO_CLASIFICACIONES = os.path.join(CARPETA_OUTPUT, "TFG_DATASET_CLASIFICACIONES.csv")
ARCHIVOS_JSON_WEB = [
    os.path.abspath(os.path.join(CARPETA_SIMULACION, '..', 'webapp_resultados', 'estadisticas_dashboard.json')),
    os.path.abspath(os.path.join(CARPETA_SIMULACION, '..', 'webapp_tfg', 'public', 'estadisticas_dashboard.json')),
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
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4,
}
ALIAS_DATA = {
    "Bayern Munich": "Bayern München",
    "Atletico Madrid": "Atlético de Madrid",
    "Man City": "Manchester City",
    "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid",
    "Copenhagen": "FC Copenhagen",
}


def limpiar_nombre_corrupto(nombre):
    return re.sub(r'\d+$', '', str(nombre)).strip()


_BOMBOS_CANONICOS = {
    "Manchester City": 1, "Real Madrid": 1, "Bayern München": 1, "Paris Saint-Germain": 1,
    "Liverpool": 1, "Inter": 1, "Chelsea": 1, "Borussia Dortmund": 1, "Barcelona": 1,
    "Arsenal": 2, "Bayer Leverkusen": 2, "Atlético de Madrid": 2, "Benfica": 2,
    "Atalanta": 2, "Villarreal": 2, "Juventus": 2, "Eintracht Frankfurt": 2, "Club Brugge": 2,
    "Tottenham": 3, "PSV": 3, "Ajax": 3, "Napoli": 3, "Sporting CP": 3, "Olympiacos": 3,
    "Slavia Praha": 3, "Bodo/Glimt": 3, "Marseille": 3,
    "FC Copenhagen": 4, "Monaco": 4, "Galatasaray": 4, "Union Saint-Gilloise": 4,
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4,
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
    limpio = limpiar_nombre_corrupto(team)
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
        team = normalizar_nombre(row["team"])

        if team not in BOMBOS_DATA:
            return None
        if rk < 1 or rk > 36 or pts < 0 or pts > 24:
            return None
        if rk in ranks or team in teams:
            return None

        ranks.add(rk)
        teams.add(team)
        limpia.append({
            "rk": rk,
            "team": team,
            "pts": pts,
            "pot": obtener_bombo(team),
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
    points_freq = {}

    for equipo in clasif:
        team = equipo["team"]
        pts = equipo["pts"]
        rk = equipo["rk"]

        state["team_points_sum"][team] += pts
        state["team_appearances"][team] += 1

        if pts <= 24:
            state["qualify_prob_by_pts"][pts]["total"] += 1
            if rk <= 8:
                state["qualify_prob_by_pts"][pts]["top8"] += 1
            if rk <= 24:
                state["qualify_prob_by_pts"][pts]["top24"] += 1

        if rk <= 8:
            state["pot_dist_top8"][equipo["pot"]] += 1

        points_freq[pts] = points_freq.get(pts, 0) + 1

    rank8 = clasif[7]
    rank9 = clasif[8]
    rank24 = clasif[23]

    state["pts_sum_rank8"] += rank8["pts"]
    state["rank8_points_dist"][rank8["pts"]] = state["rank8_points_dist"].get(rank8["pts"], 0) + 1
    if rank8["pts"] < state["min_pts_top8"]:
        state["min_pts_top8"] = rank8["pts"]
        state["min_pts_top8_sim_id"] = sim_id

    state["pts_sum_rank24"] += rank24["pts"]
    state["rank24_points_dist"][rank24["pts"]] = state["rank24_points_dist"].get(rank24["pts"], 0) + 1
    if rank24["pts"] < state["min_pts_top24"]:
        state["min_pts_top24"] = rank24["pts"]
        state["min_pts_top24_sim_id"] = sim_id

    if rank9["pts"] > state["max_pts_rank9"]:
        state["max_pts_rank9"] = rank9["pts"]
        state["max_pts_rank9_sim_id"] = sim_id

    for pts, freq in points_freq.items():
        if freq > state["max_empates_masivos"]:
            state["max_empates_masivos"] = freq
            state["max_empates_puntos"] = pts
            state["max_empates_sim_id"] = sim_id

    if sim_id in state["sample_sim_ids"]:
        state["samples"][sim_id] = [
            {"rk": e["rk"], "team": e["team"], "pts": e["pts"], "pot": e["pot"]}
            for e in clasif
        ]


def main():
    print("--- ANALIZADOR DE ESTADISTICAS Y EXTREMOS AVANZADO ---")

    if not os.path.exists(ARCHIVO_CLASIFICACIONES):
        print(f"Error: No se encuentra el dataset final {ARCHIVO_CLASIFICACIONES}")
        return

    sample_sim_ids = [1000, 5000000, 9999999]
    state = {
        "team_points_sum": {team: 0 for team in BOMBOS_DATA},
        "team_appearances": {team: 0 for team in BOMBOS_DATA},
        "pts_sum_rank8": 0,
        "pts_sum_rank24": 0,
        "sim_count": 0,
        "skipped_simulations": 0,
        "min_pts_top8": 24,
        "min_pts_top8_sim_id": None,
        "min_pts_top24": 24,
        "min_pts_top24_sim_id": None,
        "max_empates_masivos": 0,
        "max_empates_puntos": 0,
        "max_empates_sim_id": None,
        "max_pts_rank9": 0,
        "max_pts_rank9_sim_id": None,
        "rank8_points_dist": {},
        "rank24_points_dist": {},
        "qualify_prob_by_pts": {p: {"top8": 0, "top24": 0, "total": 0} for p in range(25)},
        "pot_dist_top8": {1: 0, 2: 0, 3: 0, 4: 0},
        "sample_sim_ids": sample_sim_ids,
        "samples": {sid: [] for sid in sample_sim_ids},
    }

    try:
        print(f"Escaneando {ARCHIVO_CLASIFICACIONES} por simulaciones...")
        with open(ARCHIVO_CLASIFICACIONES, 'r', encoding='utf-8', errors='replace') as format_csv:
            reader = csv.reader(format_csv, delimiter=',')
            headers = next(reader)

            idx_sim = headers.index('sim_id')
            idx_rk = headers.index('Rk')
            idx_team = headers.index('team')
            idx_pts = headers.index('pts')

            current_sim_id = None
            current_rows = []
            line_count = 0

            for row in reader:
                line_count += 1
                if line_count % 10000000 == 0:
                    print(f"{line_count} filas procesadas...")

                try:
                    sim_id = int(row[idx_sim])
                    rk = int(row[idx_rk])
                    team = row[idx_team]
                    pts = int(row[idx_pts])
                except (ValueError, IndexError):
                    continue

                if current_sim_id is not None and current_sim_id != sim_id:
                    procesar_simulacion(current_sim_id, current_rows, state)
                    current_rows = []

                current_sim_id = sim_id
                current_rows.append({"rk": rk, "team": team, "pts": pts})

            if current_sim_id is not None and current_rows:
                procesar_simulacion(current_sim_id, current_rows, state)

    except Exception as e:
        print(f"Error durante el streaming: {e}")
        return

    sim_count = state["sim_count"]
    if sim_count == 0:
        print("No se ha encontrado ninguna simulacion valida.")
        return

    dashboard_data = {
        "metadata": {
            "total_simulations": sim_count,
            "simulated_matches": sim_count * 144,
            "skipped_simulations": state["skipped_simulations"],
        },
        "averages": {
            "cut_top8": round(state["pts_sum_rank8"] / sim_count, 2),
            "cut_top24": round(state["pts_sum_rank24"] / sim_count, 2),
            "team_ranking": sorted(
                [
                    {
                        "team": team,
                        "avg_pts": round(state["team_points_sum"][team] / state["team_appearances"][team], 2)
                    }
                    for team in BOMBOS_DATA
                    if state["team_appearances"][team] > 0
                ],
                key=lambda x: x["avg_pts"],
                reverse=True
            )
        },
        "distributions": {
            "rank8_histogram": state["rank8_points_dist"],
            "rank24_histogram": state["rank24_points_dist"],
            "qualification_probabilities": state["qualify_prob_by_pts"],
            "pot_distribution_top8": {
                bombo: round(count / sim_count, 2)
                for bombo, count in state["pot_dist_top8"].items()
            }
        },
        "extremes": {
            "min_points_top8": {"points": state["min_pts_top8"], "sim_id": state["min_pts_top8_sim_id"]},
            "min_points_top24": {"points": state["min_pts_top24"], "sim_id": state["min_pts_top24_sim_id"]},
            "max_pts_rank9": {"points": state["max_pts_rank9"], "sim_id": state["max_pts_rank9_sim_id"]},
            "giant_tie": {
                "teams": state["max_empates_masivos"],
                "pts": state["max_empates_puntos"],
                "sim_id": state["max_empates_sim_id"]
            }
        },
        "samples": state["samples"]
    }

    print("\n=============================================")
    print("RESULTADOS FINALES MONTE CARLO")
    print("=============================================")
    print(f"Simulaciones validas: {sim_count:,}")
    print(f"Simulaciones descartadas: {state['skipped_simulations']:,}")
    print(f"Media Corte Top 8:  {dashboard_data['averages']['cut_top8']} pts")
    print(f"Media Corte Top 24: {dashboard_data['averages']['cut_top24']} pts")

    try:
        for archivo_json in ARCHIVOS_JSON_WEB:
            os.makedirs(os.path.dirname(archivo_json), exist_ok=True)
            with open(archivo_json, 'w', encoding='utf-8') as json_file:
                json.dump(dashboard_data, json_file, indent=4, ensure_ascii=False)
            print(f"JSON generado en: {archivo_json}")
    except Exception as e:
        print(f"Error JSON: {e}")


if __name__ == "__main__":
    main()
