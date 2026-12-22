# Queries the ChEMBL API for every compound (about 1.5 hours). Its output, BD_indicaciones.json, is provided in database/raw/, so this step can be skipped.
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database'
RAW = DB / 'raw'
INTER = DB / 'intermediate'
INTER.mkdir(parents=True, exist_ok=True)

import json
import requests
import xml.etree.ElementTree as ET
import time  # Para evitar bloqueos por la API

# Función para obtener indicaciones terapéuticas de un fármaco
def get_indications(chembl_id):
    url = f"https://www.ebi.ac.uk/chembl/api/data/molecule/{chembl_id}"
    response = requests.get(url)

    if response.status_code == 200:
        try:
            # Analizar la respuesta como XML
            root = ET.fromstring(response.text)
            # Extraer las indicaciones terapéuticas usando el XPath correcto
            indications = [elem.text for elem in root.findall(".//indication_class") if elem.text]
            return indications
        except ET.ParseError:
            return None
    else:
        return None

# Cargar el archivo JSON con los fármacos
with open(RAW / 'BD.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

# Iterar sobre los fármacos y obtener indicaciones terapéuticas
for i, drug in enumerate(data[:9928]):  # Procesar solo los primeros 10 fármacos
    chembl_id = drug.get("ChEMBL ID", "")
    print(f"Consultando: {chembl_id}")

    if chembl_id:
        # Obtener las indicaciones
        indications = get_indications(chembl_id)

        # Si existen indicaciones, asignarlas a las claves Indicacion1, Indicacion2, ...
        if indications:
            for idx, indication in enumerate(indications):
                # Separar las indicaciones si están unidas por ";"
                separated_indications = indication.split(';')
                for jdx, separate_indication in enumerate(separated_indications):
                    # Asignar las indicaciones de forma secuencial en las claves Indicacion1, Indicacion2, etc.
                    drug[f"Indicacion{idx + 1}"] = separate_indication.strip()
                    idx += 1  # Incrementar el índice para asignar las siguientes indicaciones a nuevas claves

        else:
            # Si no hay indicaciones, poner None en las claves Indicacion1, Indicacion2, ...
            drug["Indicacion"] = None

    time.sleep(0.5)  # Evitar sobrecargar la API

# Guardar el archivo JSON actualizado
with open(RAW / 'BD_indicaciones.json', 'w', encoding='utf-8') as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

print("Proceso completado. Archivo guardado como 'BD_indicaciones.json'.")




