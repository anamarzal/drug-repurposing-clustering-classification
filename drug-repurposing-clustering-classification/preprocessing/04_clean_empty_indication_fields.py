from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database'
RAW = DB / 'raw'
INTER = DB / 'intermediate'
INTER.mkdir(parents=True, exist_ok=True)

import json

# Cargar el archivo JSON de fármacos
with open(INTER / 'farmacos.json', 'r') as f:
    farmacos = json.load(f)

# Limpiar las indicaciones innecesarias
for farmaco in farmacos:
    # Eliminar la clave 'Indicacion' si está vacía
    if not farmaco.get("Indicacion", "").strip():
        del farmaco["Indicacion"]

    # Iterar sobre las claves de las indicaciones (Indicacion1 a Indicacion7)
    for i in range(1, 8):
        key = f"Indicacion{i}"
        if not farmaco.get(key, "").strip():  # Si la indicación está vacía
            del farmaco[key]  # Eliminar la clave de la indicación

# Guardar el archivo JSON limpio
with open(INTER / 'farmacos_limpios.json', 'w') as f:
    json.dump(farmacos, f, indent=4)

print("Archivo JSON limpio ha sido creado.")

