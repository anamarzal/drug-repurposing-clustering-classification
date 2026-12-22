# Requires database/raw/BD.xlsx (ChEMBL export, not included). Its output, BD.json, is provided in database/raw/.
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database'
RAW = DB / 'raw'
INTER = DB / 'intermediate'
INTER.mkdir(parents=True, exist_ok=True)

import pandas as pd
import json

# Cargar el archivo Excel
df = pd.read_excel(RAW / 'BD.xlsx')

# Seleccionar las columnas necesarias para el reposicionamiento de fármacos
columnas_necesarias = [
    'ChEMBL ID', 'Molecular Weight', 'Targets', 'AlogP', 'Polar Surface Area',
    'HBA', 'HBD', '#RO5 Violations', '#Rotatable Bonds', 'QED Weighted',
    'Aromatic Rings', 'Smiles'
]

# Filtrar el dataframe con las columnas necesarias
df_filtrado = df[columnas_necesarias]

# Reemplazar 'None' por None
df_filtrado = df_filtrado.replace('None', None)

# Comprobar si hay algún valor None (nulo) en el DataFrame
if df_filtrado.isnull().any().any():
    print("Hay valores None en los datos. Se eliminarán las filas correspondientes.")
    df_filtrado = df_filtrado.dropna()  # Eliminar filas con valores nulos
else:
    print("No hay valores None en los datos.")

# Convertir el DataFrame filtrado a un diccionario de Python (listado de registros)
data = df_filtrado.to_dict(orient='records')

# Guardar el archivo JSON con la información filtrada
with open(RAW / 'BD.json', 'w') as f:
    json.dump(data, f, indent=4)

print("El archivo JSON ha sido creado correctamente.")
