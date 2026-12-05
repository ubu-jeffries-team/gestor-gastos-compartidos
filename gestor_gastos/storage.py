# Módulo de persistencia (Dev 5)
# Rama: feature/storage

import json
import os

ARCHIVO_DATOS = "datos.json"
ARCHIVO_RESUMEN = "resumen.txt"


def datos_vacios():
    """Devuelve la estructura inicial cuando aún no hay datos."""
    return {"participantes": [], "gastos": []}


def cargar_datos():
    """Lee datos.json. Si no existe, devuelve datos_vacios()."""
    if not os.path.exists(ARCHIVO_DATOS):
        return datos_vacios()
    try:
        with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("Aviso: datos.json está dañado o vacío. Se empieza con datos nuevos.")
        return datos_vacios()


def guardar_datos(datos):
    """Guarda los datos en datos.json."""
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


def exportar_resumen(balances, liquidaciones):
    """Escribe en resumen.txt los saldos y los pagos pendientes. (Sprint 2, HU7)"""
    pass
