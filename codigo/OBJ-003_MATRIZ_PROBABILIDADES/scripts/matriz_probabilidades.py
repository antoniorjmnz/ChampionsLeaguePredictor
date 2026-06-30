import csv
import os
from collections import defaultdict


def calcular_matriz_probabilidades(csv_path, output_file):
    """
    Lee el historico de partidos de Champions y calcula empiricamente la
    frecuencia de victoria local, empate y victoria visitante para cada cruce
    posible de bombos.
    """
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra el dataset en {csv_path}")
        return

    conteo_cruces = defaultdict(lambda: {"V": 0, "E": 0, "D": 0})
    same_pot_counts = {"V": 0, "E": 0, "D": 0}
    total_leidos = 0

    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    bl = int(row["Bombo_Local"])
                    bv = int(row["Bombo_Visitante"])
                    res = row["Resultado_Local"]

                    if res in ["V", "E", "D"]:
                        conteo_cruces[(bl, bv)][res] += 1
                        total_leidos += 1
                        if bl == bv:
                            same_pot_counts[res] += 1
                except (KeyError, ValueError):
                    continue
    except Exception as e:
        print(f"Error leyendo CSV: {e}")
        return

    print(f"Analizando {total_leidos} partidos historicos nativamente...")

    matriz_prob = {}

    for (bl, bv), counts in conteo_cruces.items():
        hl = str(bl)
        al = str(bv)
        tot = sum(counts.values())

        if hl not in matriz_prob:
            matriz_prob[hl] = {}

        matriz_prob[hl][al] = {
            "partidos_historicos": tot,
            "probabilidades": {
                "victoria_local": round(counts["V"] / tot, 4),
                "empate": round(counts["E"] / tot, 4),
                "derrota_local": round(counts["D"] / tot, 4),
            },
            "conteos": counts,
        }

    sp_tot = sum(same_pot_counts.values())
    if sp_tot > 0:
        sp_probs = {
            "victoria_local": round(same_pot_counts["V"] / sp_tot, 4),
            "empate": round(same_pot_counts["E"] / sp_tot, 4),
            "derrota_local": round(same_pot_counts["D"] / sp_tot, 4),
        }
    else:
        sp_probs = {"victoria_local": 0.45, "empate": 0.25, "derrota_local": 0.30}

    filas_output = []
    for i in range(1, 5):
        hl = str(i)
        if hl not in matriz_prob:
            matriz_prob[hl] = {}

        for j in range(1, 5):
            al = str(j)

            if hl == al:
                data = {
                    "victoria_local": sp_probs["victoria_local"],
                    "empate": sp_probs["empate"],
                    "derrota_local": sp_probs["derrota_local"],
                    "tot": sp_tot,
                    "V": same_pot_counts["V"],
                    "E": same_pot_counts["E"],
                    "D": same_pot_counts["D"],
                }
            elif al in matriz_prob[hl]:
                d = matriz_prob[hl][al]
                data = {
                    "victoria_local": d["probabilidades"]["victoria_local"],
                    "empate": d["probabilidades"]["empate"],
                    "derrota_local": d["probabilidades"]["derrota_local"],
                    "tot": d["partidos_historicos"],
                    **d["conteos"],
                }
            else:
                diff = j - i
                vl = max(0.05, min(0.90, 0.45 + diff * 0.10))
                dl = max(0.05, min(0.90, 0.30 - diff * 0.10))
                el = round(1.0 - (vl + dl), 4)
                data = {
                    "victoria_local": round(vl, 4),
                    "empate": el,
                    "derrota_local": round(dl, 4),
                    "tot": 0,
                    "V": 0,
                    "E": 0,
                    "D": 0,
                }

            filas_output.append(
                {
                    "Bombo_Local": i,
                    "Bombo_Visitante": j,
                    "Prob_Victoria_Local": data["victoria_local"],
                    "Prob_Empate": data["empate"],
                    "Prob_Derrota_Local": data["derrota_local"],
                    "Partidos_Historicos": data["tot"],
                    "Historico_V": data["V"],
                    "Historico_E": data["E"],
                    "Historico_D": data["D"],
                }
            )

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=filas_output[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(filas_output)

    print(f"Matriz nativa guardada en: {output_file}")


if __name__ == "__main__":
    CSV_INPUT = os.path.join(os.path.dirname(__file__), "..", "datos", "dataset_historico_limpio.csv")
    CSV_OUTPUT = os.path.join(os.path.dirname(__file__), "..", "datos", "matriz_probabilidades.csv")
    calcular_matriz_probabilidades(CSV_INPUT, CSV_OUTPUT)
