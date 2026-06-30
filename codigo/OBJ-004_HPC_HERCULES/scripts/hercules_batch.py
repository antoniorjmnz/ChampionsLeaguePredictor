import argparse
import csv
import os
import random
import time

import solver
from fixtures import generar_partidos_unicos, asignar_local_visitante
from state import teams, reset_state


def run_batch():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nsims", type=int, required=True, help="Numero de calendarios a generar")
    parser.add_argument("--seed", type=int, required=True, help="Semilla base aleatoria")
    parser.add_argument("--start_id", type=int, required=True, help="ID inicial global de simulacion")
    parser.add_argument("--timeout", type=float, default=2.0, help="Compatibilidad con lanzadores previos")
    parser.add_argument("--cooldown", type=float, default=0.05, help="Compatibilidad con lanzadores previos")
    parser.add_argument("--max-retries", type=int, default=50, help="Compatibilidad con lanzadores previos")
    parser.add_argument("--outdir", type=str, required=True, help="Directorio de salida para los CSV")
    args = parser.parse_args()

    random.seed(args.seed)
    os.makedirs(args.outdir, exist_ok=True)
    out_csv = os.path.join(args.outdir, f"batch_{args.start_id}_to_{args.start_id + args.nsims - 1}.csv")

    equipo_a_bombo = {t.name: t.pot for t in teams}
    equipo_a_pais = {t.name: t.country for t in teams}

    print(f"Iniciando batch StartID={args.start_id}, N={args.nsims}, Seed={args.seed}")
    start_time = time.time()

    exitos = 0
    with open(out_csv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sim_id", "seed", "home", "home_pot", "home_country", "away", "away_pot", "away_country"])

        for i in range(args.nsims):
            current_sim_id = args.start_id + i
            current_seed = args.seed + i

            random.seed(current_seed)
            reset_state()
            solver.calls = 0

            if solver.search():
                partidos_raw = generar_partidos_unicos()
                partidos_finales = asignar_local_visitante(partidos_raw)

                if partidos_finales and len(partidos_finales) == 144:
                    exitos += 1
                    for local, visitante in partidos_finales:
                        writer.writerow(
                            [
                                current_sim_id,
                                current_seed,
                                local,
                                equipo_a_bombo[local],
                                equipo_a_pais[local],
                                visitante,
                                equipo_a_bombo[visitante],
                                equipo_a_pais[visitante],
                            ]
                        )
            else:
                print(f"ATENCION: No se encontro solucion para sim_id={current_sim_id} seed={current_seed}")

    elapsed = time.time() - start_time
    print(f"Batch terminado: {exitos}/{args.nsims} simulaciones validas. Tiempo: {elapsed:.2f}s")
    print(f"Resultados volcados en: {out_csv}")


if __name__ == "__main__":
    run_batch()
