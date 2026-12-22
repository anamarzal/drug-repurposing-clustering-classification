from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database'
RAW = DB / 'raw'
INTER = DB / 'intermediate'
INTER.mkdir(parents=True, exist_ok=True)

import pandas as pd
import json

# Cargar el archivo JSON
df = pd.read_json(RAW / 'BD_indicaciones.json')  # Cambia 'farmacos.json' por el nombre de tu archivo

# Filtrar las filas donde las columnas de 'Indicacion' no sean nulas
# Esto mantiene solo las filas que tienen al menos una indicación no nula
indicacion_columns = [col for col in df.columns if 'Indicacion' in col]
df = df.dropna(subset=indicacion_columns, how='all')

# Limpiar las columnas de 'Indicacion' para eliminar las que contienen solo NaN
df[indicacion_columns] = df[indicacion_columns].fillna('')

# Si hay un campo 'Indicaciones', separarlo en 'Indicacion1', 'Indicacion2', etc.
if 'Indicaciones' in df.columns:
    df[indicacion_columns] = df['Indicaciones'].str.split(', ', expand=True)
    df = df.drop(columns=['Indicaciones'])  # Eliminamos la columna 'Indicaciones'

# Convertir el DataFrame filtrado a una lista de diccionarios
registros_filtrados = df.to_dict(orient='records')

# Guardar el archivo con el formato correcto (todo dentro de un objeto JSON)
with open(INTER / 'farmacos.json', 'w') as f:
    json.dump(registros_filtrados, f, indent=4)

# Verificar que se guardó correctamente
print(f'Archivo guardado con {len(registros_filtrados)} registros.')







