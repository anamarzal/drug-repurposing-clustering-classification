from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database'
RAW = DB / 'raw'
INTER = DB / 'intermediate'
INTER.mkdir(parents=True, exist_ok=True)

import pandas as pd
import numpy as np
import json
from sklearn.preprocessing import MinMaxScaler
from sklearn.preprocessing import StandardScaler  # Para Z-Score Normalization
from rdkit import Chem
from rdkit.Chem import RDKFingerprint

# Función para convertir SMILES a huellas moleculares (fingerprints)
def smiles_to_fingerprint(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol:
        return RDKFingerprint(mol)
    else:
        return None

# Función para convertir la huella molecular en un vector binario
def fingerprint_to_vector(fingerprint):
    if fingerprint:
        return [int(bit) for bit in fingerprint.ToBitString()]
    else:
        return [0] * 2048  # Vector vacío si no se genera la huella

# Cargar datos desde JSON
with open(INTER / "farmacos_limpios.json", "r") as file:
    data = json.load(file)

df = pd.DataFrame(data)

# Seleccionamos las columnas que serán normalizadas
numeric_columns = [
    "Molecular Weight", "Targets", "AlogP", "Polar Surface Area", "HBA", 
    "HBD", "#RO5 Violations", "#Rotatable Bonds", "Aromatic Rings"
]

# Imprimir valores máximos y mínimos antes de normalizar
print("Valores máximos y mínimos antes de la normalización:")
for col in numeric_columns:
    print(f"{col}: Min = {df[col].min()}, Max = {df[col].max()}")

# Normalización con MinMaxScaler para todas excepto 'AlogP'
scaler_minmax = MinMaxScaler()
df[numeric_columns] = df[numeric_columns].copy()  # Hacer una copia para evitar modificar el original

# Normalizamos las columnas con MinMaxScaler
columns_for_minmax = [col for col in numeric_columns if col != "AlogP"]
df[columns_for_minmax] = scaler_minmax.fit_transform(df[columns_for_minmax])

# Ahora aplicamos Z-Score Normalization a 'AlogP'
scaler_zscore = StandardScaler()
df['AlogP'] = scaler_zscore.fit_transform(df[['AlogP']])

# Imprimir valores máximos y mínimos después de normalizar
print("\nValores máximos y mínimos después de la normalización:")
for col in numeric_columns:
    print(f"{col}: Min = {df[col].min()}, Max = {df[col].max()}")

# Generar fingerprints y convertir a vectores binarios
df['Fingerprint'] = df['Smiles'].apply(smiles_to_fingerprint)
df['Fingerprint Vector'] = df['Fingerprint'].apply(fingerprint_to_vector)

# Convertir la lista de 2048 bits en columnas separadas (sin dividir cada bit)
df['Fingerprint Vector'] = df['Fingerprint Vector'].apply(lambda x: ', '.join(map(str, x)))

# Crear el DataFrame final con las columnas deseadas
df_final = df[['ChEMBL ID'] + numeric_columns + ['QED Weighted'] + ['Fingerprint Vector'] + ['Indicacion1'] + ['Indicacion2'] + ['Indicacion3'] + ['Indicacion4'] + ['Indicacion5'] + ['Indicacion6'] + ['Indicacion7']]

# Guardar en archivo Excel (.xlsx)
df_final.to_excel(DB / "farmacos_preparadosCOMPROBACION.xlsx", index=False)

print("Los datos preparados para clustering han sido guardados en 'database/farmacos_preparadosCOMPROBACION.xlsx'.")

# Contar el número de fármacos sin huella molecular
num_sin_huella = df["Fingerprint"].isna().sum()
print(f"Número de fármacos sin huella molecular: {num_sin_huella}")
