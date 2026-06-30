"""
extraer_simulaciones_especiales.py  v2 — OPTIMIZADO
=====================================================
Usa un calendario base fijo (precomputado y válido)
→ solo se aleatoriza el local/visitante y los resultados.
Esto permite ~10.000+ sims/seg en local.

Output: ../webapp_resultados/simulaciones_especiales.json
"""

import random
import json
import os
from collections import defaultdict

# ── BOMBOS ──────────────────────────────────────────────────────────────────
EQUIPOS = [
    ("Manchester City",    1), ("Real Madrid",      1), ("Bayern München",   1),
    ("Paris Saint-Germain",1), ("Liverpool",        1), ("Inter",            1),
    ("Chelsea",            1), ("Borussia Dortmund",1), ("Barcelona",        1),
    ("Arsenal",            2), ("Bayer Leverkusen", 2), ("Atlético de Madrid",2),
    ("Benfica",            2), ("Atalanta",         2), ("Villarreal",       2),
    ("Juventus",           2), ("Eintracht Frankfurt",2),("Club Brugge",     2),
    ("Tottenham",          3), ("PSV",              3), ("Ajax",             3),
    ("Napoli",             3), ("Sporting CP",      3), ("Olympiacos",       3),
    ("Slavia Praha",       3), ("Bodo/Glimt",       3), ("Marseille",        3),
    ("FC Copenhagen",      4), ("Monaco",           4), ("Galatasaray",      4),
    ("Union Saint-Gilloise",4),("Qarabag",          4), ("Athletic Club",    4),
    ("Newcastle",          4), ("Pafos",            4), ("Kairat Almaty",    4),
]
NOMBRE_A_BOMBO = {e: b for e, b in EQUIPOS}
NOMBRES = [e for e, _ in EQUIPOS]
BOMBOS_DICT = defaultdict(list)
for e, b in EQUIPOS:
    BOMBOS_DICT[b].append(e)

# ── PROBABILIDADES ────────────────────────────────────────────────────────────
PROB_V = {
    (1,1): 0.453, (1,2): 0.571, (1,3): 0.637, (1,4): 0.718,
    (2,1): 0.265, (2,2): 0.453, (2,3): 0.521, (2,4): 0.595,
    (3,1): 0.199, (3,2): 0.319, (3,3): 0.453, (3,4): 0.519,
    (4,1): 0.142, (4,2): 0.231, (4,3): 0.321, (4,4): 0.453,
}

def simular_resultado(bl, bv):
    pv = PROB_V.get((bl, bv), 0.45)
    pe = 0.248
    r = random.random()
    if r < pv:
        gl = random.randint(1, 4); gv = random.randint(0, max(0, gl-1))
        return 3, 0, gl, gv
    elif r < pv + pe:
        g = random.randint(0, 3)
        return 1, 1, g, g
    else:
        gv = random.randint(1, 4); gl = random.randint(0, max(0, gv-1))
        return 0, 3, gl, gv


# ── CALENDARIO BASE FIJO ──────────────────────────────────────────────────────
# Genera UNA VEZ un set de 144 pares usando bipartite matching garantizado.
def construir_pares_base():
    """
    Enfoque garantizado:
    - Hay 4 bombos de 9 equipos cada uno.
    - Cada equipo juega 2 partidos contra equipos de cada uno de los 3 bombos distintos.
    - Para cruzar bombos A y B (9x9): necesitamos exactamente 18 pares donde
      cada equipo de A aparece 2 veces y cada equipo de B aparece 2 veces.
    - Esto es un 2-regular bipartite graph de 9+9 nodos.
    - Lo construimos aleatoriamente mezclando y haciendo dos copias del orden.
    """
    pares = []

    for ba in [1, 2, 3, 4]:
        for bb in [1, 2, 3, 4]:
            if ba >= bb:
                continue  # solo pares (ba, bb) con ba < bb
            eq_a = BOMBOS_DICT[ba][:]
            eq_b = BOMBOS_DICT[bb][:]

            # Dos rondas de emparejamiento perfecto aleatorio entre 9 y 9
            for _ in range(2):
                a_shuf = eq_a[:]
                b_shuf = eq_b[:]
                random.shuffle(a_shuf)
                random.shuffle(b_shuf)
                for ea, eb in zip(a_shuf, b_shuf):
                    pares.append((ea, eb))

    # Verificación
    conteo = defaultdict(int)
    for ea, eb in pares:
        conteo[ea] += 1
        conteo[eb] += 1

    for eq in NOMBRES:
        if conteo[eq] != 6:  # 3 bombos × 2 partidos
            # Reintentar si algún equipo tiene menos o más de 6 partidos
            return construir_pares_base()

    return pares


# ── MOTOR DE SIMULACIÓN ───────────────────────────────────────────────────────
def simular_torneo(pares_base):
    """
    Dado un set de 144 pares, aleatoriza local/visitante y simula resultados.
    Devuelve clasificacion + partidos por equipo + partidos por jornada (8 rondas de 18)
    """
    pts = defaultdict(int)
    wins = defaultdict(int)
    draws = defaultdict(int)
    losses = defaultdict(int)
    gf = defaultdict(int)
    gc = defaultdict(int)

    partidos_por_equipo = defaultdict(list)
    # Distribuir aleatoriamente en 8 jornadas de 18 partidos
    pares_shuffled = pares_base[:]
    random.shuffle(pares_shuffled)
    NUM_JORNADAS = len(pares_shuffled) // 18  # 108/18 = 6 jornadas
    jornadas_raw = [pares_shuffled[j*18:(j+1)*18] for j in range(NUM_JORNADAS)]

    partidos_por_jornada = []

    for j_idx, jornada_pares in enumerate(jornadas_raw):
        resultados_jornada = []
        for (ea, eb) in jornada_pares:
            # Aleatorizar local/visitante
            if random.random() < 0.5:
                local, visitante = ea, eb
            else:
                local, visitante = eb, ea

            bl = NOMBRE_A_BOMBO[local]
            bv = NOMBRE_A_BOMBO[visitante]
            pts_l, pts_v, gl, gv = simular_resultado(bl, bv)

            pts[local]     += pts_l
            pts[visitante] += pts_v
            gf[local]      += gl
            gc[local]      += gv
            gf[visitante]  += gv
            gc[visitante]  += gl

            if pts_l == 3:
                wins[local] += 1;  losses[visitante] += 1
            elif pts_l == 1:
                draws[local] += 1; draws[visitante] += 1
            else:
                losses[local] += 1; wins[visitante] += 1

            p = {"local": local, "visitante": visitante,
                 "goles_l": gl, "goles_v": gv,
                 "pts_l": pts_l, "pts_v": pts_v,
                 "jornada": j_idx + 1}
            partidos_por_equipo[local].append(p)
            partidos_por_equipo[visitante].append(p)
            resultados_jornada.append(p)

        partidos_por_jornada.append(resultados_jornada)

    # Clasificación final
    ordenados = sorted(
        NOMBRES,
        key=lambda e: (pts[e], gf[e]-gc[e], gf[e], random.random()),
        reverse=True
    )
    clasificacion = []
    for rk, eq in enumerate(ordenados, 1):
        zona = "top8" if rk <= 8 else ("playoff" if rk <= 24 else "eliminado")
        clasificacion.append({
            "rk": rk, "equipo": eq,
            "bombo": NOMBRE_A_BOMBO[eq],
            "pts": pts[eq], "w": wins[eq], "d": draws[eq], "l": losses[eq],
            "gf": gf[eq], "gc": gc[eq], "dg": gf[eq]-gc[eq],
            "zona": zona
        })

    return {
        "clasificacion": clasificacion,
        "partidos_por_equipo": dict(partidos_por_equipo),
        "partidos_por_jornada": partidos_por_jornada
    }


# ── HELPERS DE EXTRACCIÓN ─────────────────────────────────────────────────────
def timeline_equipo(resultado, equipo):
    partidos = sorted(resultado["partidos_por_equipo"][equipo], key=lambda x: x["jornada"])
    acum = 0
    tl = []
    for p in partidos:
        es_local = p["local"] == equipo
        pts_j = p["pts_l"] if es_local else p["pts_v"]
        rival = p["visitante"] if es_local else p["local"]
        acum += pts_j
        tl.append({
            "jornada": p["jornada"],
            "rival": rival,
            "bombo_rival": NOMBRE_A_BOMBO[rival],
            "es_local": es_local,
            "goles_favor":  p["goles_l"] if es_local else p["goles_v"],
            "goles_contra": p["goles_v"] if es_local else p["goles_l"],
            "resultado": "V" if pts_j == 3 else ("E" if pts_j == 1 else "D"),
            "pts_jornada": pts_j,
            "pts_acumulado": acum
        })
    return tl


def tabla_parcial(resultado, hasta_jornada):
    pts_p = defaultdict(int)
    gf_p  = defaultdict(int)
    gc_p  = defaultdict(int)
    for j in resultado["partidos_por_jornada"][:hasta_jornada]:
        for p in j:
            pts_p[p["local"]]     += p["pts_l"]
            pts_p[p["visitante"]] += p["pts_v"]
            gf_p[p["local"]]      += p["goles_l"]
            gc_p[p["local"]]      += p["goles_v"]
            gf_p[p["visitante"]]  += p["goles_v"]
            gc_p[p["visitante"]]  += p["goles_l"]
    ordenados = sorted(
        NOMBRES, key=lambda e: (pts_p[e], gf_p[e]-gc_p[e], gf_p[e], random.random()), reverse=True
    )
    tabla = []
    for rk, eq in enumerate(ordenados, 1):
        zona = "top8" if rk <= 8 else ("playoff" if rk <= 24 else "eliminado")
        tabla.append({
            "rk": rk, "equipo": eq, "bombo": NOMBRE_A_BOMBO[eq],
            "pts": pts_p[eq], "gf": gf_p[eq], "gc": gc_p[eq],
            "dg": gf_p[eq]-gc_p[eq], "zona": zona
        })
    return tabla


# ── CRITERIOS ─────────────────────────────────────────────────────────────────
def check_cisne(r):
    # Equipo Bombo 4 (maximo underdog) clasificado Top8 con pts <= 10 (hiperextremo)
    return any(e["rk"] <= 8 and e["pts"] <= 10 and e["bombo"] == 4 for e in r["clasificacion"])

def check_muerte(r):
    # Equipo Bombo 1 eliminado directamente (rk > 24) con solo 6 pts o menos
    return any(e["rk"] >= 25 and e["bombo"] == 1 and e["pts"] <= 6 for e in r["clasificacion"])

def check_empate(r):
    # Al menos 8 equipos igualados en el corte Play-Off
    pts_c = r["clasificacion"][23]["pts"]
    return sum(1 for e in r["clasificacion"] if e["pts"] == pts_c) >= 8

def check_extremo(r):
    pts_vals = [e["pts"] for e in r["clasificacion"]]
    # Lider con 18 pts (solo se puede con 6V 0E 0D) Y colista con 0 pts (0V 0E 6D)
    return max(pts_vals) >= 18 and min(pts_vals) == 0

def check_ultima(r):
    # Buscar torneos donde la ultima jornada cambia posiciones en AMBOS cortes:
    # algún equipo que estaba en top8 antes de la ultima jornada queda fuera, O
    # algun equipo que estaba fuera del playoff queda dentro.
    # Comparar clasificacion con N-1 jornadas vs clasificacion final.
    if len(r["partidos_por_jornada"]) < 2:
        return False
    tabla_previa = tabla_parcial(r, len(r["partidos_por_jornada"]) - 1)
    # Detectar cambios de zona entre tabla_previa y clasificacion_final
    zona_previa = {e["equipo"]: e["zona"] for e in tabla_previa}
    zona_final  = {e["equipo"]: e["zona"] for e in r["clasificacion"]}
    cambios = sum(1 for eq in NOMBRES if zona_previa.get(eq) != zona_final.get(eq))
    return cambios >= 6  # Al menos 6 equipos cambian de zona en la ultima jornada


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("🔧 Construyendo calendario base...")
    pares = construir_pares_base()
    print(f"   ✅ Calendario válido con {len(pares)} partidos\n")

    print("🚀 Buscando 5 escenarios especiales (máx. 500.000 iters)...\n")

    escenarios = {k: None for k in ["cisne_negro","grupo_muerte","empate_masivo","mundo_extremo","ultima_jornada"]}
    MAX = 500_000

    for i in range(1, MAX+1):
        r = simular_torneo(pares)
        clasif = r["clasificacion"]

        if escenarios["cisne_negro"] is None and check_cisne(r):
            prot = next(e for e in clasif if e["rk"] <= 8 and e["pts"] <= 10 and e["bombo"] == 4)
            escenarios["cisne_negro"] = {
                "protagonista": prot,
                "timeline": timeline_equipo(r, prot["equipo"]),
                "clasificacion": clasif
            }
            print(f"  ✅ [{i:,}] Cisne Negro EXTREMO: {prot['equipo']} (B{prot['bombo']}) — Top8 con {prot['pts']} pts")

        if escenarios["grupo_muerte"] is None and check_muerte(r):
            vic = next(e for e in clasif if e["rk"] >= 25 and e["bombo"] == 1 and e["pts"] <= 6)
            otros_b1 = [e for e in clasif if e["bombo"] == 1 and e["equipo"] != vic["equipo"]]
            escenarios["grupo_muerte"] = {
                "victima": vic,
                "timeline": timeline_equipo(r, vic["equipo"]),
                "otros_b1": otros_b1,
                "clasificacion": clasif
            }
            print(f"  ✅ [{i:,}] Grupo de la Muerte: {vic['equipo']} (B1) — Eliminado con {vic['pts']} pts")

        if escenarios["empate_masivo"] is None and check_empate(r):
            pts_c = clasif[23]["pts"]
            empatados = [e for e in clasif if e["pts"] == pts_c]
            escenarios["empate_masivo"] = {
                "pts_corte": pts_c,
                "num_empatados": len(empatados),
                "empatados": empatados,
                "clasificacion": clasif
            }
            print(f"  ✅ [{i:,}] Empate Masivo: {len(empatados)} equipos a {pts_c} pts en el corte")

        if escenarios["mundo_extremo"] is None and check_extremo(r):
            lider   = clasif[0]
            colista = clasif[-1]
            escenarios["mundo_extremo"] = {
                "lider":   lider,
                "colista": colista,
                "partidos_lider":   r["partidos_por_equipo"][lider["equipo"]],
                "partidos_colista": r["partidos_por_equipo"][colista["equipo"]],
                "clasificacion": clasif
            }
            print(f"  ✅ [{i:,}] Mundo Extremo: Líder {lider['equipo']} {lider['pts']}pts vs Colista {colista['equipo']} {colista['pts']}pts")

        if escenarios["ultima_jornada"] is None and check_ultima(r):
            tabla_previa = tabla_parcial(r, len(r["partidos_por_jornada"]) - 1)
            zona_previa = {e["equipo"]: e["zona"] for e in tabla_previa}
            zona_final  = {e["equipo"]: e["zona"] for e in clasif}
            cambios = [eq for eq in NOMBRES if zona_previa.get(eq) != zona_final.get(eq)]
            escenarios["ultima_jornada"] = {
                "tabla_j7": tabla_previa,
                "partidos_j8": r["partidos_por_jornada"][-1],
                "clasificacion_final": clasif,
                "num_cambios": len(cambios),
                "equipos_que_cambian": cambios
            }
            print(f"  ✅ [{i:,}] Última Jornada Infarto: {len(cambios)} equipos cambian de zona")

        if all(v is not None for v in escenarios.values()):
            print(f"\n🎯 ¡Todos los escenarios encontrados en {i:,} iteraciones!")
            break

        if i % 50_000 == 0:
            enc = sum(1 for v in escenarios.values() if v is not None)
            print(f"  ... {i:,} iters | {enc}/5 encontrados")

    # ── Guardar JSON ──────────────────────────────────────────────────────────
    output = os.path.join(os.path.dirname(__file__), '..', 'webapp_resultados', 'simulaciones_especiales.json')
    with open(output, 'w', encoding='utf-8') as f:
        json.dump(escenarios, f, ensure_ascii=False, indent=2)

    size_kb = os.path.getsize(output) / 1024
    enc     = sum(1 for v in escenarios.values() if v is not None)
    print(f"\n📦 JSON guardado: {output}")
    print(f"   Tamaño: {size_kb:.1f} KB | Escenarios: {enc}/5")
    if enc < 5:
        falt = [k for k, v in escenarios.items() if v is None]
        print(f"⚠️  Faltantes: {falt}")


if __name__ == "__main__":
    main()
