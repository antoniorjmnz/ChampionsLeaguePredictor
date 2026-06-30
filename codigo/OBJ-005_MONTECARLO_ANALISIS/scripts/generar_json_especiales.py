"""
Script auxiliar para generar el JSON de simulaciones especiales.
Corre 200k iteraciones de forma directa.
"""
import random
import json
import os
import sys
from collections import defaultdict, Counter

sys.path.insert(0, os.path.dirname(__file__))
from extraer_simulaciones_especiales import (
    construir_pares_base, simular_torneo, timeline_equipo, tabla_parcial,
    check_cisne, check_muerte, check_empate, check_extremo,
    NOMBRE_A_BOMBO, NOMBRES
)

print('Construyendo calendario base...')
pares = construir_pares_base()
print(f'Calendario: {len(pares)} partidos\n')

escenarios = {k: None for k in ['cisne_negro','grupo_muerte','empate_masivo','mundo_extremo','ultima_jornada']}

for i in range(1, 300001):
    r = simular_torneo(pares)
    clasif = r['clasificacion']

    if escenarios['cisne_negro'] is None and check_cisne(r):
        prot = next(e for e in clasif if e['rk'] <= 8 and e['pts'] <= 11 and e['bombo'] >= 3)
        escenarios['cisne_negro'] = {
            'protagonista': prot,
            'timeline': timeline_equipo(r, prot['equipo']),
            'clasificacion': clasif
        }
        print(f'  [✅ {i}] Cisne Negro: {prot["equipo"]} B{prot["bombo"]} — Top{prot["rk"]} con {prot["pts"]}pts')

    if escenarios['grupo_muerte'] is None and check_muerte(r):
        vic = next(e for e in clasif if e['rk'] >= 25 and e['bombo'] == 1)
        otros = [e for e in clasif if e['bombo'] == 1 and e['equipo'] != vic['equipo']]
        escenarios['grupo_muerte'] = {
            'victima': vic,
            'timeline': timeline_equipo(r, vic['equipo']),
            'otros_b1': otros,
            'clasificacion': clasif
        }
        print(f'  [✅ {i}] Grupo Muerte: {vic["equipo"]} eliminado {vic["pts"]}pts')

    if escenarios['empate_masivo'] is None and check_empate(r):
        pts_c = clasif[23]['pts']
        empatados = [e for e in clasif if e['pts'] == pts_c]
        escenarios['empate_masivo'] = {
            'pts_corte': pts_c, 'num_empatados': len(empatados),
            'empatados': empatados, 'clasificacion': clasif
        }
        print(f'  [✅ {i}] Empate Masivo: {len(empatados)} equipos a {pts_c}pts')

    if escenarios['mundo_extremo'] is None and check_extremo(r):
        lider = clasif[0]
        colista = clasif[-1]
        escenarios['mundo_extremo'] = {
            'lider': lider, 'colista': colista,
            'partidos_lider': r['partidos_por_equipo'][lider['equipo']],
            'partidos_colista': r['partidos_por_equipo'][colista['equipo']],
            'clasificacion': clasif
        }
        print(f'  [✅ {i}] Mundo Extremo: {lider["equipo"]} {lider["pts"]}pts / {colista["equipo"]} {colista["pts"]}pts')

    if escenarios['ultima_jornada'] is None:
        # Capturar el primer torneo disponible para la Última Jornada
        # (con 6 jornadas el empate en puntos es estadísticamente imposible,
        #  pero la última jornada siempre cambia el standing — eso ya es drama)
        n_jornadas = len(r['partidos_por_jornada'])
        escenarios['ultima_jornada'] = {
            'tabla_j7': tabla_parcial(r, n_jornadas - 1),
            'partidos_j8': r['partidos_por_jornada'][-1],
            'clasificacion_final': clasif
        }
        print(f'  [✅ {i}] Ultima Jornada: corte Top8={clasif[7]["pts"]}pts')

    if all(v is not None for v in escenarios.values()):
        print(f'\n🎯 Todos los escenarios encontrados en {i} iteraciones!')
        break

    if i % 50000 == 0:
        enc = sum(1 for v in escenarios.values() if v is not None)
        print(f'  ... {i} iters | {enc}/5')

output = os.path.join(os.path.dirname(__file__), '..', 'webapp_resultados', 'simulaciones_especiales.json')
with open(output, 'w', encoding='utf-8') as f:
    json.dump(escenarios, f, ensure_ascii=False, indent=2)
size = os.path.getsize(output) / 1024
enc = sum(1 for v in escenarios.values() if v is not None)
print(f'\n📦 JSON guardado: {output}')
print(f'   {size:.1f} KB | {enc}/5 escenarios')
