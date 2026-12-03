# Módulo de participantes (Dev 2)
# Rama: feature/usuarios
#
# Los datos se guardan en un diccionario con esta forma:
# {"participantes": ["Ana", "Luis"], "gastos": [...]}


def agregar_participante(datos, nombre):
    """Añade un participante al grupo.
    Devuelve True si se añade, False si el nombre está vacío o ya existe."""
    nombre = nombre.strip().capitalize()

    if nombre == "" or existe_participante(datos, nombre):
        return False
    
    datos["participantes"].append(nombre)
    return True


def listar_participantes(datos):
    """Devuelve la lista de nombres de los participantes."""
    return datos["participantes"]


def existe_participante(datos, nombre):
    """Devuelve True si el participante está en el grupo."""
    nombre = nombre.strip().capitalize()
    
    return nombre in datos["participantes"]
