import copy
import json
import os
import re


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PUBLIC_DIRS = [
    os.path.abspath(os.path.join(BASE_DIR, '..', 'webapp_resultados')),
    os.path.abspath(os.path.join(BASE_DIR, '..', 'webapp_tfg', 'public')),
]

BOMBOS_DATA = {
    "Manchester City": 1,
    "Real Madrid": 1,
    "Bayern M\u00fcnchen": 1,
    "Paris Saint-Germain": 1,
    "Liverpool": 1,
    "Inter": 1,
    "Chelsea": 1,
    "Borussia Dortmund": 1,
    "Barcelona": 1,
    "Arsenal": 2,
    "Bayer Leverkusen": 2,
    "Atl\u00e9tico de Madrid": 2,
    "Benfica": 2,
    "Atalanta": 2,
    "Villarreal": 2,
    "Juventus": 2,
    "Eintracht Frankfurt": 2,
    "Club Brugge": 2,
    "Tottenham": 3,
    "PSV": 3,
    "Ajax": 3,
    "Napoli": 3,
    "Sporting CP": 3,
    "Olympiacos": 3,
    "Slavia Praha": 3,
    "Bodo/Glimt": 3,
    "Marseille": 3,
    "FC Copenhagen": 4,
    "Monaco": 4,
    "Galatasaray": 4,
    "Union Saint-Gilloise": 4,
    "Qarabag": 4,
    "Athletic Club": 4,
    "Newcastle": 4,
    "Pafos": 4,
    "Kairat Almaty": 4,
}

ALIAS_DATA = {
    "Bayern Munich": "Bayern M\u00fcnchen",
    "Bayern M\u00c3\u00bcnchen": "Bayern M\u00fcnchen",
    "Atletico Madrid": "Atl\u00e9tico de Madrid",
    "Atl\u00c3\u00a9tico de Madrid": "Atl\u00e9tico de Madrid",
    "Man City": "Manchester City",
    "PSG": "Paris Saint-Germain",
    "Real Madrid CF": "Real Madrid",
    "Copenhagen": "FC Copenhagen",
    "Kairat Alma": "Kairat Almaty",
    "Eintracht Frankfu": "Eintracht Frankfurt",
}


def candidate_path(filename):
    for directory in reversed(PUBLIC_DIRS):
        path = os.path.join(directory, filename)
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"No se encuentra {filename} en las carpetas publicas.")


def load_json(filename):
    path = candidate_path(filename)
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        return json.load(fh), path


def write_json_to_all_targets(filename, payload):
    for directory in PUBLIC_DIRS:
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(directory, filename)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        print(f"Actualizado: {path}")


def normalize_team_name(team):
    if team is None:
        return None
    clean = re.sub(r'\d+$', '', str(team)).strip()
    if clean in BOMBOS_DATA:
        return clean
    if clean in ALIAS_DATA:
        return ALIAS_DATA[clean]

    lowered = clean.casefold()
    for alias, canonical in ALIAS_DATA.items():
        if alias.casefold() == lowered:
            return canonical
    for canonical in BOMBOS_DATA:
        if canonical.casefold() == lowered:
            return canonical
    return None


def sanitize_int_histogram(raw, min_key, max_key):
    cleaned = {}
    for key, value in (raw or {}).items():
        try:
            int_key = int(key)
            count = int(value)
        except (TypeError, ValueError):
            continue
        if int_key < min_key or int_key > max_key or count <= 0:
            continue
        cleaned[str(int_key)] = count
    return dict(sorted(cleaned.items(), key=lambda item: int(item[0])))


def sanitize_percent_map(raw, min_key, max_key):
    cleaned = {}
    for key, value in (raw or {}).items():
        try:
            int_key = int(key)
            pct = float(value)
        except (TypeError, ValueError):
            continue
        if int_key < min_key or int_key > max_key or pct < 0 or pct > 100:
            continue
        cleaned[str(int_key)] = round(pct, 4)
    return dict(sorted(cleaned.items(), key=lambda item: int(item[0])))


def sanitize_prob_por_equipo(raw):
    cleaned = {}
    for team, stats in (raw or {}).items():
        canonical = normalize_team_name(team)
        if not canonical or canonical in cleaned:
            continue
        cleaned[canonical] = {
            "bombo": BOMBOS_DATA[canonical],
            "pct_top8": round(float(stats.get("pct_top8", 0)), 3),
            "pct_top24": round(float(stats.get("pct_top24", 0)), 3),
            "pct_eliminado": round(float(stats.get("pct_eliminado", 0)), 3),
        }
    return dict(sorted(cleaned.items(), key=lambda item: (BOMBOS_DATA[item[0]], item[0])))


def sanitize_extreme_case(raw, total_simulations, min_pts=0, max_pts=24, rank_min=None, rank_max=None):
    if not isinstance(raw, dict):
        return None

    canonical_team = normalize_team_name(raw.get("equipo"))
    try:
        pts = int(raw.get("pts"))
    except (TypeError, ValueError):
        return None

    try:
        sim_id = int(raw.get("sim_id"))
    except (TypeError, ValueError):
        sim_id = None

    if pts < min_pts or pts > max_pts:
        return None
    if canonical_team is None:
        return None
    if sim_id is None or sim_id < 1 or sim_id > total_simulations:
        return None

    cleaned = {
        "pts": pts,
        "sim_id": sim_id,
        "equipo": canonical_team,
    }

    if "rk" in raw:
        try:
            rk = int(raw.get("rk"))
        except (TypeError, ValueError):
            return None
        if rank_min is not None and rk < rank_min:
            return None
        if rank_max is not None and rk > rank_max:
            return None
        cleaned["rk"] = rk

    return cleaned


def sanitize_samples(samples):
    cleaned = {}
    for sim_id, rows in (samples or {}).items():
        clean_rows = []
        for row in rows or []:
            canonical = normalize_team_name(row.get("team"))
            if canonical is None:
                continue
            try:
                rk = int(row.get("rk"))
                pts = int(row.get("pts"))
                pot = int(row.get("pot", BOMBOS_DATA[canonical]))
            except (TypeError, ValueError):
                continue
            if rk < 1 or rk > 36 or pts < 0 or pts > 24 or pot < 1 or pot > 4:
                continue
            clean_rows.append({
                "rk": rk,
                "team": canonical,
                "pts": pts,
                "pot": pot,
            })
        cleaned[str(sim_id)] = clean_rows
    return cleaned


def sanitize_team_ranking(raw):
    ranking = []
    seen = set()
    for entry in raw or []:
        canonical = normalize_team_name(entry.get("team"))
        if canonical is None or canonical in seen:
            continue
        try:
            avg_pts = float(entry.get("avg_pts"))
        except (TypeError, ValueError):
            continue
        ranking.append({"team": canonical, "avg_pts": round(avg_pts, 2)})
        seen.add(canonical)
    ranking.sort(key=lambda item: item["avg_pts"], reverse=True)
    return ranking


def sanitize_dashboard(data):
    cleaned = copy.deepcopy(data)
    total_simulations = int(cleaned.get("metadata", {}).get("total_simulations", 0) or 0)

    cleaned.setdefault("averages", {})
    cleaned["averages"]["team_ranking"] = sanitize_team_ranking(
        cleaned["averages"].get("team_ranking", [])
    )

    if "samples" in cleaned:
        cleaned["samples"] = sanitize_samples(cleaned.get("samples"))

    return cleaned


def sanitize_histogramas(data):
    cleaned = copy.deepcopy(data)
    total_simulations = int(cleaned.get("metadata_v2", {}).get("total_simulaciones", 0) or 0)

    cleaned["hist_corte_8"] = sanitize_int_histogram(cleaned.get("hist_corte_8"), 0, 24)
    cleaned["hist_corte_24"] = sanitize_int_histogram(cleaned.get("hist_corte_24"), 0, 24)
    cleaned["hist_pot1_top8"] = sanitize_int_histogram(cleaned.get("hist_pot1_top8"), 0, 8)
    cleaned["hist_pot4_top24"] = sanitize_int_histogram(cleaned.get("hist_pot4_top24"), 0, 24)
    cleaned["hist_empate_corte_24"] = sanitize_int_histogram(cleaned.get("hist_empate_corte_24"), 1, 36)
    cleaned["hist_gap_8_9"] = sanitize_int_histogram(cleaned.get("hist_gap_8_9"), 0, 24)
    cleaned["hist_pts_puesto1"] = sanitize_int_histogram(cleaned.get("hist_pts_puesto1"), 0, 24)
    cleaned["hist_pts_puesto36"] = sanitize_int_histogram(cleaned.get("hist_pts_puesto36"), 0, 24)
    cleaned["prob_clasificacion_top8"] = sanitize_percent_map(cleaned.get("prob_clasificacion_top8"), 0, 24)
    cleaned["prob_clasificacion_top24"] = sanitize_percent_map(cleaned.get("prob_clasificacion_top24"), 0, 24)
    cleaned["prob_por_equipo"] = sanitize_prob_por_equipo(cleaned.get("prob_por_equipo"))

    for key in list(cleaned.keys()):
        if key.startswith("hist_posicion_") and key.endswith("pts"):
            cleaned[key] = sanitize_int_histogram(cleaned.get(key), 1, 36)

    metadata = cleaned.get("metadata_v2", {})
    cleaned["metadata_v2"] = {
        **metadata,
        "min_pts_top8": sanitize_extreme_case(metadata.get("min_pts_top8"), total_simulations),
        "max_pts_eliminado": sanitize_extreme_case(
            metadata.get("max_pts_eliminado"),
            total_simulations,
            rank_min=25,
            rank_max=36,
        ),
    }

    return cleaned


def main():
    dashboard, dashboard_source = load_json('estadisticas_dashboard.json')
    histogramas, histogramas_source = load_json('histogramas_crudos_v2.json')

    print(f"Fuente dashboard: {dashboard_source}")
    print(f"Fuente histogramas: {histogramas_source}")

    dashboard_clean = sanitize_dashboard(dashboard)
    histogramas_clean = sanitize_histogramas(histogramas)

    write_json_to_all_targets('estadisticas_dashboard.json', dashboard_clean)
    write_json_to_all_targets('histogramas_crudos_v2.json', histogramas_clean)


if __name__ == '__main__':
    main()
