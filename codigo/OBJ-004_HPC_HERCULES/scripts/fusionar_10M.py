import os
import csv
import sys
import glob
import time

def fusionar_archivos(directorio_entrada, archivo_salida):
    print("====================================")
    print("FUSIÓN MASIVA DE DATOS HPC")
    print("====================================")
    
    # Solo fusionamos los lotes crudos del generador HPC. Mezclar cualquier
    # otro CSV intermedio/derivado puede contaminar el dataset maestro.
    archivos_csv = glob.glob(os.path.join(directorio_entrada, "**", "batch_*.csv"), recursive=True)
    if not archivos_csv:
        print(f"Error: No se encontraron archivos CSV en el directorio {directorio_entrada}")
        sys.exit(1)

    print(f"Archivos encontrados para fusionar: {len(archivos_csv)}.")
    print(f"Directorio escaneado: {directorio_entrada}")
    print(f"Salida planeada: {archivo_salida}")
    
    start_time = time.time()
    
    # Escribir el archivo final línea por línea
    with open(archivo_salida, mode='w', newline='', encoding='utf-8', errors='replace') as cout:
        writer = csv.writer(cout)
        
        # Escribimos las cabeceras solo una vez al principio del dataset
        cabeceras_escritas = False
        
        for index, ruta_csv in enumerate(archivos_csv):
            with open(ruta_csv, mode='r', encoding='utf-8', errors='replace') as cin:
                reader = csv.reader(cin)
                
                try:
                    headers = next(reader)
                except StopIteration:
                    # Archivo vacío, ignorar
                    continue
                
                # Escribimos las cabeceras solo en el primer archivo procesado válido
                if not cabeceras_escritas:
                    writer.writerow(headers)
                    cabeceras_escritas = True
                
                # Escribimos las 144k/720k filas de cada lote individual directo a salida, 
                # así el consumo de RAM no estalla.
                for row in reader:
                    writer.writerow(row)
            
            # Print de progreso cada 100 archivos
            if (index + 1) % 100 == 0:
                print(f"Procesados {index + 1}/{len(archivos_csv)} lotes...")
    
    elapsed = time.time() - start_time
    print(f"\n¡Fusión completada con éxito en {elapsed:.2f} segundos!")
    print(f"Dataset maestro de 10 millones disponible en: {archivo_salida}")

if __name__ == "__main__":
    DIR_ENTRADA = "resultados_10M"
    ARCHIVO_SALIDA = "dataset_10M_completo.csv"
    
    fusionar_archivos(DIR_ENTRADA, ARCHIVO_SALIDA)
