"""
extraer_muestras_vercel.py
==========================
Genera N simulaciones Monte Carlo y guarda las clasificaciones
en ficheros JSON dentro de ./muestras_vercel/

Uso:
  python3 extraer_muestras_vercel.py --n 300000 --chunk 500
"""

import argparse, json, os, random, time
from collections import defaultdict

# ── EQUIPOS ──────────────────────────────────────────────────────────────────
EQUIPOS = [
    ("Manchester City",1),("Real Madrid",1),("Bayern München",1),
    ("Paris Saint-Germain",1),("Liverpool",1),("Inter",1),
    ("Chelsea",1),("Borussia Dortmund",1),("Barcelona",1),
    ("Arsenal",2),("Bayer Leverkusen",2),("Atlético de Madrid",2),
    ("Benfica",2),("Atalanta",2),("Villarreal",2),
    ("Juventus",2),("Eintracht Frankfurt",2),("Club Brugge",2),
    ("Tottenham",3),("PSV",3),("Ajax",3),
    ("Napoli",3),("Sporting CP",3),("Olympiacos",3),
    ("Slavia Praha",3),("Bodo/Glimt",3),("Marseille",3),
    ("FC Copenhagen",4),("Monaco",4),("Galatasaray",4),
    ("Union Saint-Gilloise",4),("Qarabag",4),("Athletic Club",4),
    ("Newcastle",4),("Pafos",4),("Kairat Almaty",4),
]
BOMBO = {e: b for e, b in EQUIPOS}
NOMBRES = [e for e, _ in EQUIPOS]
POR_BOMBO = defaultdict(list)
for e, b in EQUIPOS:
    POR_BOMBO[b].append(e)

# ── PROBABILIDADES ───────────────────────────────────────────────────────────
PROB_V = {
    (1,1):0.453,(1,2):0.571,(1,3):0.637,(1,4):0.718,
    (2,1):0.265,(2,2):0.453,(2,3):0.521,(2,4):0.595,
    (3,1):0.199,(3,2):0.319,(3,3):0.453,(3,4):0.519,
    (4,1):0.142,(4,2):0.231,(4,3):0.321,(4,4):0.453,
}
PE = 0.248

def simular_resultado(bl, bv):
    pv = PROB_V.get((bl, bv), 0.45)
    r = random.random()
    if r < pv:
        gl = random.randint(1,4); gv = random.randint(0, max(0, gl-1))
        return 3, 0, gl, gv
    elif r < pv + PE:
        g = random.randint(0,3)
        return 1, 1, g, g
    else:
        gv = random.randint(1,4); gl = random.randint(0, max(0, gv-1))
        return 0, 3, gl, gv

# ── CALENDARIO ───────────────────────────────────────────────────────────────
def construir_pares():
    pares = []
    for ba in range(1,5):
        for bb in range(ba+1, 5):
            ea = POR_BOMBO[ba][:]
            eb = POR_BOMBO[bb][:]
            for _ in range(2):
                random.shuffle(ea); random.shuffle(eb)
                pares += list(zip(ea, eb))
    conteo = defaultdict(int)
    for a, b in pares:
        conteo[a] += 1; conteo[b] += 1
    if any(conteo[e] != 6 for e in NOMBRES):
        return construir_pares()
    return pares

# ── SIMULACIÓN ───────────────────────────────────────────────────────────────
def simular(pares):
    pts = defaultdict(int)
    w = defaultdict(int); d = defaultdict(int); l = defaultdict(int)
    gf = defaultdict(int); gc = defaultdict(int)

    for ea, eb in pares:
        if random.random() < 0.5:
            loc, vis = ea, eb
        else:
            loc, vis = eb, ea
        pl, pv, gl, gv = simular_resultado(BOMBO[loc], BOMBO[vis])
        pts[loc] += pl; pts[vis] += pv
        gf[loc] += gl; gc[loc] += gv
        gf[vis] += gv; gc[vis] += gl
        if pl == 3:   w[loc] += 1; l[vis] += 1
        elif pl == 1: d[loc] += 1; d[vis] += 1
        else:         l[loc] += 1; w[vis] += 1

    orden = sorted(NOMBRES, key=lambda e: (pts[e], gf[e]-gc[e], gf[e], random.random()), reverse=True)
    return [
        {"rk":rk,"equipo":eq,"bombo":BOMBO[eq],
         "pts":pts[eq],"w":w[eq],"d":d[eq],"l":l[eq],
         "gf":gf[eq],"gc":gc[eq],"dg":gf[eq]-gc[eq],
         "zona":"top8" if rk<=8 else ("playoff" if rk<=24 else "eliminado")}
        for rk, eq in enumerate(orden, 1)
    ]

# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=300000)
    parser.add_argument('--chunk', type=int, default=500)
    args = parser.parse_args()

    N = args.n
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'muestras_vercel')
    os.makedirs(out, exist_ok=True)

    print(f"Construyendo calendario...")
    pares = construir_pares()
    print(f"Calendario OK ({len(pares)} partidos)")
    print(f"Generando {N:,} simulaciones...\n")

    t0 = time.time()
    todas = []

    for i in range(1, N+1):
        todas.append({"id": i, "clasificacion": simular(pares)})
        if i % 50000 == 0 or i == N:
            print(f"  {i:,}/{N:,} | {i/(time.time()-t0):.0f} sims/s")

    filepath = os.path.join(out, 'simulaciones_muestras.json')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(todas, f, ensure_ascii=False, separators=(',',':'))

    mb = os.path.getsize(filepath) / (1024*1024)
    print(f"\n{'='*50}")
    print(f"OK: {N:,} simulaciones | {mb:.1f} MB")
    print(f"Fichero: {filepath}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
