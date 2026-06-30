import csv
import os
import random
import re

CARPETA_INPUT = os.path.join(os.path.dirname(__file__), '..')
ARCHIVO_CALENDARIO = os.path.join(CARPETA_INPUT, "dataset_10M_completo.csv")
CARPETA_OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'datos', '2_SALIDA')
ARCHIVO_SALIDA = os.path.join(CARPETA_OUTPUT, "TFG_DATASET_CLASIFICACIONES.csv")
MATRIZ_PROBS = os.path.join(os.path.dirname(__file__), '..', 'datos', 'matriz_probabilidades.csv')
EXPECTED_TEAMS = 36
EXPECTED_MATCHES = 144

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

def cargar_matriz_probabilidades(filepath):
    print("Cargando Matriz de Probabilidades Empíricas...")
    matriz = {}
    with open(filepath, 'r', encoding='utf-8') as format_csv:
        reader = csv.DictReader(format_csv, delimiter=';')
        for row in reader:
            hp = int(row['Bombo_Local'])
            ap = int(row['Bombo_Visitante'])
            matriz[(hp, ap)] = [
                float(row['Prob_Victoria_Local']),
                float(row['Prob_Empate']),
                float(row['Prob_Derrota_Local'])
            ]
    return matriz


def crear_mapa_puntos_a_wtl():
    mapa = {}
    for pts in range(25):
        found = False
        for w in range(8, -1, -1):
            for t in range(9 - w):
                if (w * 3) + t == pts:
                    mapa[pts] = (w, t, 8 - w - t)
                    found = True
                    break
            if found:
                break
    return mapa


def procesar_partido(matriz_probs, h_pot, a_pot):
    probs = matriz_probs.get((h_pot, a_pot), [0.45, 0.25, 0.30])
    p_win, p_draw, _ = probs

    if p_win == 0 and p_draw == 0:
        p_win, p_draw = 0.33, 0.33

    rng = random.random()
    if rng < p_win:
        return 3, 0
    if rng < (p_win + p_draw):
        return 1, 1
    return 0, 3


def normalizar_equipo(nombre):
    limpio = re.sub(r'\d+$', '', str(nombre)).strip()
    if limpio in BOMBOS_DATA:
        return limpio
    if limpio in ALIAS_DATA:
        return ALIAS_DATA[limpio]
    for alias, canonico in ALIAS_DATA.items():
        if alias.lower() == limpio.lower():
            return canonico
    return limpio


def volcar_clasificacion_a_disco(sim_id, universo_puntos, matches_sim, sim_corrupta, mapa_wtl, csv_writer):
    """
    Solo aceptamos simulaciones completas. Si el input fusionado trae filas
    rotas o una simulación queda incompleta, se descarta entera para no
    contaminar el dataset final.
    """
    if sim_corrupta:
        return False
    if matches_sim != EXPECTED_MATCHES:
        return False
    if len(universo_puntos) != EXPECTED_TEAMS:
        return False

    equipos_list = []
    for team, pts in universo_puntos.items():
        equipos_list.append({
            'team': team,
            'pts': pts,
            'score_absoluto': pts + random.random(),
        })

    equipos_sort = sorted(equipos_list, key=lambda x: x['score_absoluto'], reverse=True)

    for rank, eq in enumerate(equipos_sort, start=1):
        pts_reales = eq['pts']
        w, t, l = mapa_wtl.get(pts_reales, (0, 0, 8))
        csv_writer.writerow([sim_id, rank, eq['team'], pts_reales, w, t, l])
    return True


def main():
    print("--- INTEGRADOR MASIVO 2026 (FASE 3 - NATIVE MODE) ---")

    os.makedirs(CARPETA_OUTPUT, exist_ok=True)

    if not os.path.exists(ARCHIVO_CALENDARIO):
        print(f"Falta {ARCHIVO_CALENDARIO}.")
        return

    matriz = cargar_matriz_probabilidades(MATRIZ_PROBS)
    mapa_wtl = crear_mapa_puntos_a_wtl()

    print(f"Leyendo y simulando '{ARCHIVO_CALENDARIO}' mediante streaming...")

    universo = {}
    current_sim_id = None
    matches_en_sim_actual = 0
    sim_actual_corrupta = False

    lineas_procesadas = 0
    filas_malformadas = 0
    sims_validas = 0
    sims_descartadas = 0

    try:
        with open(ARCHIVO_CALENDARIO, 'r', encoding='utf-8', errors='replace') as infile, \
             open(ARCHIVO_SALIDA, 'w', encoding='utf-8', newline='') as outfile:

            writer = csv.writer(outfile, delimiter=',')
            writer.writerow(['sim_id', 'Rk', 'team', 'pts', 'W', 'T', 'L'])

            reader = csv.reader(infile, delimiter=',')
            headers = next(reader)

            idx_sim = headers.index('sim_id') if 'sim_id' in headers else None
            idx_home = headers.index('home') if 'home' in headers else headers.index('Local')
            idx_away = headers.index('away') if 'away' in headers else headers.index('Visitante')
            idx_hpot = headers.index('home_pot') if 'home_pot' in headers else headers.index('Bombo_Local')
            idx_apot = headers.index('away_pot') if 'away_pot' in headers else headers.index('Bombo_Visitante')
            max_idx = max(idx for idx in [idx_sim, idx_home, idx_away, idx_hpot, idx_apot] if idx is not None)

            for row in reader:
                try:
                    if len(row) <= max_idx:
                        filas_malformadas += 1
                        continue

                    sim_id = int(row[idx_sim]) if idx_sim is not None else 1
                    home = normalizar_equipo(row[idx_home])
                    away = normalizar_equipo(row[idx_away])

                    try:
                        h_pot = int(row[idx_hpot])
                    except Exception:
                        h_pot = 4
                    try:
                        a_pot = int(row[idx_apot])
                    except Exception:
                        a_pot = 4

                    if current_sim_id is not None and current_sim_id != sim_id:
                        if volcar_clasificacion_a_disco(
                            current_sim_id,
                            universo,
                            matches_en_sim_actual,
                            sim_actual_corrupta,
                            mapa_wtl,
                            writer,
                        ):
                            sims_validas += 1
                        else:
                            sims_descartadas += 1
                        universo.clear()
                        matches_en_sim_actual = 0
                        sim_actual_corrupta = False

                    current_sim_id = sim_id

                    if home not in BOMBOS_DATA or away not in BOMBOS_DATA:
                        sim_actual_corrupta = True
                        filas_malformadas += 1
                        continue

                    if home not in universo:
                        universo[home] = 0
                    if away not in universo:
                        universo[away] = 0

                    pts_home, pts_away = procesar_partido(matriz, h_pot, a_pot)
                    universo[home] += pts_home
                    universo[away] += pts_away
                    matches_en_sim_actual += 1

                    lineas_procesadas += 1
                    if lineas_procesadas % 5000000 == 0:
                        print(f"{lineas_procesadas} matches procesados...")

                except Exception:
                    filas_malformadas += 1
                    if row and ("home" in row or "Local" in row):
                        continue

            if current_sim_id is not None and universo:
                if volcar_clasificacion_a_disco(
                    current_sim_id,
                    universo,
                    matches_en_sim_actual,
                    sim_actual_corrupta,
                    mapa_wtl,
                    writer,
                ):
                    sims_validas += 1
                else:
                    sims_descartadas += 1

        print("Integración completada.")
        print(f"   Simulaciones válidas: {sims_validas:,}")
        print(f"   Simulaciones descartadas: {sims_descartadas:,}")
        print(f"   Filas malformadas/ignoradas: {filas_malformadas:,}")

    except Exception as e:
        print(f"Error crítico en streaming: {e}")


if __name__ == "__main__":
    main()
