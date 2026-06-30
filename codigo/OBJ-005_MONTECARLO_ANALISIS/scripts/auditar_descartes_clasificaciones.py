import csv
import json
import os
import re
from collections import Counter


CARPETA_SIMULACION = os.path.abspath(os.path.dirname(__file__))
CARPETA_OUTPUT = os.path.abspath(os.path.join(CARPETA_SIMULACION, "..", "datos", "2_SALIDA"))
ARCHIVO_CLASIFICACIONES = os.path.join(CARPETA_OUTPUT, "TFG_DATASET_CLASIFICACIONES.csv")
ARCHIVO_REPORTE = os.path.join(CARPETA_OUTPUT, "auditoria_descartes_clasificaciones.json")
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
    "Bayern MÃ¼nchen": "Bayern München",
    "Atletico Madrid": "Atlético de Madrid",
    "AtlÃ©tico de Madrid": "Atlético de Madrid",
    "Man City": "Manchester City",
    "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid",
    "Copenhagen": "FC Copenhagen",
}


def normalizar_nombre(team):
    limpio = re.sub(r"\d+$", "", str(team)).strip()
    if limpio in BOMBOS_DATA:
        return limpio
    if limpio in ALIAS_DATA:
        return ALIAS_DATA[limpio]
    for alias, canonico in ALIAS_DATA.items():
        if alias.lower() == limpio.lower():
            return canonico
    return limpio


def analizar_simulacion(sim_id, rows, state):
    if not rows:
        return

    reasons = set()
    ranks = set()
    teams = set()

    for row in rows:
        rk = row["rk"]
        pts = row["pts"]
        team = normalizar_nombre(row["team"])

        if team not in BOMBOS_DATA:
            reasons.add("team_desconocido")
            state["unknown_teams"][team] += 1

        if rk < 1 or rk > 36:
            reasons.add("rk_fuera_rango")
            state["invalid_ranks"][rk] += 1

        if pts < 0 or pts > 24:
            reasons.add("pts_fuera_rango")
            state["invalid_points"][pts] += 1

        if rk in ranks:
            reasons.add("rk_duplicado")

        if team in teams:
            reasons.add("team_duplicado")

        ranks.add(rk)
        teams.add(team)

    if len(rows) != 36:
        reasons.add(f"len_{len(rows)}")
        state["invalid_lengths"][len(rows)] += 1

    if ranks != EXPECTED_RANKS:
        reasons.add("set_ranks_incompleto")

    if reasons:
        state["invalid_simulations"] += 1
        for reason in sorted(reasons):
            state["reason_counts"][reason] += 1
            state["examples"].setdefault(
                reason,
                {
                    "sim_id": sim_id,
                    "rows": len(rows),
                    "sample_rows": rows[:5],
                },
            )
    else:
        state["valid_simulations"] += 1


def main():
    print("--- AUDITORIA DE DESCARTES DEL CSV DE CLASIFICACIONES ---")

    if not os.path.exists(ARCHIVO_CLASIFICACIONES):
        print(f"No se encuentra el archivo: {ARCHIVO_CLASIFICACIONES}")
        return

    state = {
        "valid_simulations": 0,
        "invalid_simulations": 0,
        "reason_counts": Counter(),
        "invalid_lengths": Counter(),
        "invalid_ranks": Counter(),
        "invalid_points": Counter(),
        "unknown_teams": Counter(),
        "examples": {},
        "line_count": 0,
    }

    with open(ARCHIVO_CLASIFICACIONES, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        headers = next(reader)

        idx_sim = headers.index("sim_id")
        idx_rk = headers.index("Rk")
        idx_team = headers.index("team")
        idx_pts = headers.index("pts")

        current_sim_id = None
        current_rows = []

        for row in reader:
            state["line_count"] += 1
            if state["line_count"] % 50000000 == 0:
                print(f"{state['line_count']:,} filas revisadas...")

            try:
                sim_id = int(row[idx_sim])
                rk = int(row[idx_rk])
                team = row[idx_team]
                pts = int(row[idx_pts])
            except (IndexError, ValueError):
                continue

            if current_sim_id is not None and current_sim_id != sim_id:
                analizar_simulacion(current_sim_id, current_rows, state)
                current_rows = []

            current_sim_id = sim_id
            current_rows.append({"rk": rk, "team": team, "pts": pts})

        if current_sim_id is not None and current_rows:
            analizar_simulacion(current_sim_id, current_rows, state)

    total_simulations = state["valid_simulations"] + state["invalid_simulations"]
    invalid_pct = round((state["invalid_simulations"] * 100 / total_simulations), 6) if total_simulations else 0.0

    report = {
        "metadata": {
            "source_file": ARCHIVO_CLASIFICACIONES,
            "total_rows": state["line_count"],
            "total_simulations_detected": total_simulations,
            "valid_simulations": state["valid_simulations"],
            "invalid_simulations": state["invalid_simulations"],
            "invalid_percentage": invalid_pct,
        },
        "reason_counts": dict(state["reason_counts"].most_common()),
        "invalid_lengths": dict(state["invalid_lengths"].most_common()),
        "invalid_ranks": dict(state["invalid_ranks"].most_common()),
        "invalid_points": dict(state["invalid_points"].most_common()),
        "unknown_teams_top": [
            {"team": team, "count": count}
            for team, count in state["unknown_teams"].most_common(25)
        ],
        "examples": state["examples"],
    }

    with open(ARCHIVO_REPORTE, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Simulaciones válidas: {state['valid_simulations']:,}")
    print(f"Simulaciones descartadas: {state['invalid_simulations']:,}")
    print(f"Porcentaje descartado: {invalid_pct}%")
    print(f"Reporte generado en: {ARCHIVO_REPORTE}")


if __name__ == "__main__":
    main()
