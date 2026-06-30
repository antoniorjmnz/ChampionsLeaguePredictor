import os
import pandas as pd
import warnings
from bs4 import BeautifulSoup
from config_tfg import DB_BOMBOS, normalizar_nombre
from unidecode import unidecode
import re

# Suppress bs4 warnings about XML parsing
warnings.filterwarnings("ignore", category=UserWarning, module='bs4')

def buscar_bombo_historico(equipo, temporada):
    """
    Busca a qué bombo perteneció un equipo en una temporada histórica específica.
    """
    if not equipo or not isinstance(equipo, str):
        return None
        
    equipo_norm = unidecode(normalizar_nombre(equipo)).lower()
    
    if temporada not in DB_BOMBOS:
        return None
        
    bombos_temporada = DB_BOMBOS[temporada]
    
    for bombo, equipos_bombo in bombos_temporada.items():
        for eq_bombo in equipos_bombo:
            eq_bombo_norm = unidecode(normalizar_nombre(eq_bombo)).lower()
            if equipo_norm == eq_bombo_norm or equipo_norm in eq_bombo_norm or eq_bombo_norm in equipo_norm:
                return bombo
                
    return None

def procesar_temporada(archivo_html):
    """
    Lee un archivo HTML de FBref, extrae los partidos de fase de grupos
    y asigna los bombos históricos correspondientes.
    """
    temporada_str = os.path.basename(archivo_html).replace('.html', '')
    # Convert '2010' to '2010-2011'
    try:
        year1 = int(temporada_str)
        temporada = f"{year1}-{year1+1}"
    except ValueError:
        temporada = temporada_str # fallback if already formatted
        
    print(f"Procesando temporada: {temporada}")
    
    with open(archivo_html, 'r', encoding='utf-8') as f:
        html_content = f.read()
        
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # En FBref, la tabla de resultados suele tener class 'stats_table' y el id suele contener 'sched'
    tablas = soup.find_all('table', {'class': 'stats_table'})
    
    partidos = []
    
    for tabla in tablas:
        filas = tabla.find('tbody').find_all('tr') if tabla.find('tbody') else tabla.find_all('tr')
        
        for fila in filas:
            # Ignorar filas espaciadoras
            if 'spacer' in fila.get('class', []):
                continue
                
            # Fase / Ronda
            th_round = fila.find('th', {'data-stat': 'round'})
            td_round = fila.find('td', {'data-stat': 'round'})
            
            nodo_ronda = th_round if th_round else td_round
            if not nodo_ronda:
                continue
                
            ronda = nodo_ronda.get_text(strip=True)
            
            # Para tener suficientes casos de 'Same pot', extraemos todos los partidos 
            # (Fase de grupos + Eliminatorias), según metodología validada.
            if not ronda:
                continue                
            td_home = fila.find('td', {'data-stat': 'home_team'})
            td_away = fila.find('td', {'data-stat': 'away_team'})
            td_score = fila.find('td', {'data-stat': 'score'})
            
            if not td_home or not td_away or not td_score:
                continue
                
            local = td_home.get_text(strip=True)
            # Quitar posibles prefijos de país ej. "es " de "es Barcelona" - a veces FBref los tiene en abbr o spans
            for span in td_home.find_all('span'):
                 span.extract()
            local = td_home.get_text(strip=True)
            
            for span in td_away.find_all('span'):
                 span.extract()
            visitante = td_away.get_text(strip=True)
            
            goles = td_score.get_text(strip=True)
            
            # Limpiar marcadores como '2–1', ignorando si está vacío o si no tiene guión
            if '–' in goles or '-' in goles:
                try:
                    goles_str = goles.replace('–', '-').split('-')
                    g_local = int(re.search(r'\d+', goles_str[0]).group())
                    g_visitante = int(re.search(r'\d+', goles_str[1]).group())
                    
                    bombo_l = buscar_bombo_historico(local, temporada)
                    bombo_v = buscar_bombo_historico(visitante, temporada)
                    
                    if bombo_l is not None and bombo_v is not None:
                        partidos.append({
                            'Temporada': temporada,
                            'Equipo_Local': local,
                            'Goles_Local': g_local,
                            'Equipo_Visitante': visitante,
                            'Goles_Visitante': g_visitante,
                            'Bombo_Local': bombo_l,
                            'Bombo_Visitante': bombo_v,
                            'Resultado_Local': 'V' if g_local > g_visitante else ('E' if g_local == g_visitante else 'D')
                        })
                except (ValueError, AttributeError):
                    pass
                    
    return partidos

def main():
    directorio_datos = 'datos_champions'
    output_file = '1_ENTRADA/dataset_historico_limpio.csv'
    
    if not os.path.exists('1_ENTRADA'):
        os.makedirs('1_ENTRADA')
        
    todos_partidos = []
    
    # Process all HTML files in the data directory
    archivos = [f for f in os.listdir(directorio_datos) if f.endswith('.html')]
    archivos.sort()
    
    for archivo in archivos:
        ruta_archivo = os.path.join(directorio_datos, archivo)
        partidos_temporada = procesar_temporada(ruta_archivo)
        todos_partidos.extend(partidos_temporada)
        print(f"  -> {len(partidos_temporada)} partidos extraídos válidos.")
        
    df = pd.DataFrame(todos_partidos)
    
    # Validation checks
    print(f"\nExtracción completada. Total de partidos en Fase de Grupos: {len(df)}")
    if len(df) > 0:
        print("Muestra de datos:")
        print(df.head())
        
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\nDataset unificado guardado en: {output_file}")
    else:
        print("No se encontraron partidos válidos. Revisa las rutas o el parser.")

if __name__ == '__main__':
    main()
