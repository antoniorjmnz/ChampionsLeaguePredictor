import random
from state import teams, adj


def generar_partidos_unicos():
    partidos = set()
    for i, rivales in enumerate(adj):
        for j in rivales:
            if i < j:
                a = teams[i].name
                b = teams[j].name
                partidos.add((a, b))
    return list(partidos)


def dificultad_equipo(eq):
    """
    Cuanto mas dificil es la distribucion esperada de un equipo, antes deben
    colocarse sus partidos en la asignacion local/visitante.
    """
    paises = {}
    for idx, team in enumerate(teams):
        if team.name == eq:
            for r in adj[idx]:
                paises[teams[r].country] = paises.get(teams[r].country, 0) + 1

    return -len(paises)


def ordenar_partidos(partidos):
    """Ordenacion MRV: los partidos mas dificiles primero."""
    score = {}

    for a, b in partidos:
        score[(a, b)] = dificultad_equipo(a) + dificultad_equipo(b)

    return sorted(partidos, key=lambda x: score[x], reverse=True)


def asignar_local_visitante(partidos_raw):
    """
    Backtracking para asignar local/visitante sin romper el reparto 4/4.
    Se reinicia automaticamente si un orden no es bueno.
    """
    intentos = 0
    while True:
        intentos += 1

        partidos = ordenar_partidos(partidos_raw.copy())
        random.shuffle(partidos[:12])

        equipos = [t.name for t in teams]
        home = {t: 0 for t in equipos}
        away = {t: 0 for t in equipos}
        resultado = []

        limite_recursion = 6000
        llamadas = 0

        def es_posible(home_count, away_count, pending):
            for eq in equipos:
                h, a = home_count[eq], away_count[eq]
                if h > 4 or a > 4:
                    return False
                if h + pending < 4:
                    return False
                if a + pending < 4:
                    return False
            return True

        def backtrack(idx):
            nonlocal llamadas
            llamadas += 1
            if llamadas > limite_recursion:
                return False

            if idx == len(partidos):
                return True

            a, b = partidos[idx]
            opciones = [(a, b), (b, a)]
            random.shuffle(opciones)

            for local, visitante in opciones:
                if home[local] >= 4 or away[visitante] >= 4:
                    continue

                home[local] += 1
                away[visitante] += 1
                resultado.append((local, visitante))

                if es_posible(home, away, len(partidos) - idx - 1):
                    if backtrack(idx + 1):
                        return True

                home[local] -= 1
                away[visitante] -= 1
                resultado.pop()

            return False

        if backtrack(0):
            print(f"Local/visitante resuelto en {intentos} intento(s)")
            return resultado

        print(f"Reintentando (intento {intentos})...")


def print_partidos_bonitos(partidos):
    print("\n==============================")
    print("     LISTA FINAL DE PARTIDOS")
    print("==============================\n")

    for local, visitante in partidos:
        print(f"{local:22s} (LOCAL)  vs  {visitante}")

    print("\nTOTAL PARTIDOS:", len(partidos))


def print_partidos_por_equipo_ordenados(partidos_finales):
    """
    Para cada equipo imprime sus 8 partidos en formato limpio.
    """
    mapa = {t.name: [] for t in teams}

    for local, visitante in partidos_finales:
        mapa[local].append((local, visitante))
        mapa[visitante].append((local, visitante))

    print("\n====================================")
    print("    PARTIDOS POR EQUIPO (FORMATO LIMPIO)")
    print("====================================\n")

    for equipo in sorted(mapa.keys()):
        print(f"---------- {equipo} ----------")

        partidos = sorted(mapa[equipo], key=lambda x: (x[0], x[1]))

        for local, visitante in partidos:
            print(f"{local}  -  {visitante}   (LOCAL {local})")

        print()
