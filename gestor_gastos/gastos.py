# Módulo de gastos (Dev 3)
# Rama: feature/gastos
#
# Cada gasto es un diccionario:
# {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}


def registrar_gasto(datos, pagador, concepto, importe):
    """Añade un gasto a la lista.
    Devuelve False si el pagador no existe o el importe no es mayor que 0."""
    # El importe puede llegar como número o como texto desde el menú ("12.5")
    try:
        importe = round(float(importe), 2)  # el dinero va a 2 decimales
    except (TypeError, ValueError):
        return False
    if importe <= 0:  # se comprueba ya redondeado: 0.001 cuenta como 0
        return False

    # El pagador tiene que estar dado de alta en el grupo (HU1).
    # Se comprueba directamente en la lista para no depender de usuarios.py
    # hasta que esté integrado; entonces se puede usar existe_participante().
    if pagador not in datos.get("participantes", []):
        return False

    # Según docs/ESTRUCTURA_DATOS.md, un concepto vacío se guarda como "Sin concepto"
    concepto = (concepto or "").strip() or "Sin concepto"

    # Se guarda con la estructura común acordada para datos.json
    datos.setdefault("gastos", []).append({
        "pagador": pagador,
        "concepto": concepto,
        "importe": importe,
    })
    return True


def listar_gastos(datos):
    """Devuelve la lista de gastos registrados."""
    if not datos or "gastos" not in datos:
        return []
    return datos["gastos"]


def borrar_gasto(datos, posicion):
    """Borra el gasto que está en esa posición de la lista.
    Devuelve True si se ha borrado, False si la posición no existe."""
    # La posición es la que ve el usuario en el historial: empieza en 1
    # (acuerdo de docs/ESTRUCTURA_DATOS.md)
    try:
        posicion = int(posicion)
    except (TypeError, ValueError):
        return False
    lista = datos.get("gastos", [])
    if posicion < 1 or posicion > len(lista):
        return False
    del lista[posicion - 1]
    return True


def total_gastado(datos):
    """Devuelve la suma de todos los importes."""
    total = 0.0
    for gasto in listar_gastos(datos):
        total += gasto["importe"]
    return round(total, 2)