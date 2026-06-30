import csv
import os
import re


CARPETA_SIMULACION = os.path.dirname(os.path.abspath(__file__))
CARPETA_OUTPUT = os.path.join(CARPETA_SIMULACION, "..", "datos", "2_SALIDA")
ARCHIVO_CLASIFICACIONES = os.path.join(CARPETA_OUTPUT, "TFG_DATASET_CLASIFICACIONES.csv")

# Diccionario canonico de referencia para comprobar el reconocimiento de equipos.
BOMBOS_REFERENCIA = {
    "Manchester City": 1,
    "Real Madrid": 1,
    "Bayern Munchen": 1,
    "Paris Saint-Germain": 1,
    "Liverpool": 1,
    "Inter": 1,
    "Chelsea": 1,
    "Borussia Dortmund": 1,
    "Barcelona": 1,
    "Arsenal": 2,
    "Bayer Leverkusen": 2,
    "Atletico de Madrid": 2,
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


def diagnosticar():
    print("--- DIAGNOSTICO DE NOMBRES Y BOMBOS ---")
    if not os.path.exists(ARCHIVO_CLASIFICACIONES):
        print(f"Archivo no encontrado: {ARCHIVO_CLASIFICACIONES}")
        return

    stats = {
        "total_rows": 0,
        "unique_teams": {},
        "pot_counts_top8": {1: 0, 2: 0, 3: 0, 4: 0},
        "unrecognized_top8": {},
    }

    try:
        with open(ARCHIVO_CLASIFICACIONES, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= 1_000_000:
                    break

                stats["total_rows"] += 1
                team_raw = row["team"]
                rk = int(row["Rk"])

                team_clean = re.sub(r"\d+$", "", str(team_raw)).strip()
                stats["unique_teams"][team_clean] = stats["unique_teams"].get(team_clean, 0) + 1

                if rk <= 8:
                    found_pot = None
                    if team_clean in BOMBOS_REFERENCIA:
                        found_pot = BOMBOS_REFERENCIA[team_clean]
                    else:
                        for canonico, bombo in BOMBOS_REFERENCIA.items():
                            if canonico.lower() in team_clean.lower() or team_clean.lower() in canonico.lower():
                                found_pot = bombo
                                break

                    if found_pot:
                        stats["pot_counts_top8"][found_pot] += 1
                    else:
                        stats["pot_counts_top8"][4] += 1
                        stats["unrecognized_top8"][team_clean] = (
                            stats["unrecognized_top8"].get(team_clean, 0) + 1
                        )

        print(f"\nFilas analizadas: {stats['total_rows']}")
        print("\nDISTRIBUCION DE BOMBOS EN TOP 8:")
        total_top8 = sum(stats["pot_counts_top8"].values())
        for pot in range(1, 5):
            count = stats["pot_counts_top8"][pot]
            pct = (count / total_top8) * 100 if total_top8 > 0 else 0
            print(f"  - Bombo {pot}: {count} ({pct:.1f}%)")

        print("\nEQUIPOS DESCONOCIDOS EN TOP 8:")
        sorted_unrecognized = sorted(stats["unrecognized_top8"].items(), key=lambda x: x[1], reverse=True)
        if not sorted_unrecognized:
            print("  (Ninguno, todos los equipos del Top 8 fueron reconocidos)")
        for name, count in sorted_unrecognized[:15]:
            print(f"  - '{name}': {count}")

        print("\nTOP 15 NOMBRES MAS FRECUENTES:")
        sorted_teams = sorted(stats["unique_teams"].items(), key=lambda x: x[1], reverse=True)
        for name, count in sorted_teams[:15]:
            print(f"  - '{name}': {count}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    diagnosticar()
