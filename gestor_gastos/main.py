# Menú principal e integración (Dev 1)
# Rama: feature/main
#
# Ejecutar desde la carpeta gestor_gastos:  python main.py

from storage import cargar_datos, guardar_datos, datos_vacios
from usuarios import agregar_participante, listar_participantes
from gastos import registrar_gasto, listar_gastos, borrar_gasto, total_gastado
from balances import calcular_balances, calcular_liquidaciones


def mostrar_menu():
    """Muestra las opciones del menú."""
    print()
    print("===== GESTOR DE GASTOS COMPARTIDOS =====")
    print("1. Añadir participante")
    print("2. Ver participantes")
    print("3. Registrar un gasto")
    print("4. Ver historial de gastos")
    print("5. Borrar un gasto")
    print("6. Ver balances y pagos")
    print("0. Guardar y salir")


def pedir_numero_entero(mensaje, minimo, maximo):
    """Pide un número entre minimo y maximo.
    Devuelve el número, o None si el usuario deja la respuesta vacía o se equivoca."""
    texto = input(mensaje).strip()
    if texto == "":
        return None
    if not texto.isdigit() or not minimo <= int(texto) <= maximo:
        print(f"Opción no válida: escribe un número del {minimo} al {maximo}.")
        return None
    return int(texto)


def pedir_importe():
    """Pide el importe y lo convierte a número decimal.
    Acepta coma o punto ("12,50" o "12.50"). Devuelve None si no es válido."""
    texto = input("Importe (€): ").strip().replace(",", ".")
    try:
        importe = float(texto)
    except ValueError:
        print("El importe tiene que ser un número, por ejemplo 12.50")
        return None
    if importe <= 0:
        print("El importe tiene que ser mayor que 0.")
        return None
    return importe


def opcion_participante(datos):
    """Pide un nombre y lo añade al grupo."""
    nombre = input("Nombre del participante: ")
    if agregar_participante(datos, nombre):
        print("Participante añadido.")
    else:
        print("No se ha añadido: el nombre está vacío o ya existe en el grupo.")


def opcion_ver_participantes(datos):
    """Muestra los participantes del grupo numerados."""
    participantes = listar_participantes(datos)
    if not participantes:
        print("Todavía no hay participantes.")
        return
    print("Participantes:")
    for i, nombre in enumerate(participantes, start=1):
        print(f"  {i}. {nombre}")


def opcion_gasto(datos):
    """Pide pagador, concepto e importe y registra el gasto."""
    participantes = listar_participantes(datos)
    if not participantes:
        print("Primero hay que añadir participantes al grupo.")
        return

    # El pagador se elige por número para que coincida con el nombre guardado
    opcion_ver_participantes(datos)
    numero = pedir_numero_entero("¿Quién ha pagado? (número): ", 1, len(participantes))
    if numero is None:
        print("Gasto cancelado.")
        return
    pagador = participantes[numero - 1]

    concepto = input("Concepto: ")
    importe = pedir_importe()
    if importe is None:
        print("Gasto cancelado.")
        return

    if registrar_gasto(datos, pagador, concepto, importe):
        print("Gasto registrado.")
    else:
        print("No se ha podido registrar el gasto.")


def opcion_historial(datos):
    """Muestra todos los gastos registrados."""
    lista = listar_gastos(datos)
    if not lista:
        print("No hay gastos registrados.")
        return
    print("Historial de gastos:")
    for i, gasto in enumerate(lista, start=1):
        print(f"  {i}. {gasto['concepto']} - {gasto['importe']:.2f}€ (pagó {gasto['pagador']})")
    print(f"Total gastado: {total_gastado(datos):.2f}€")


def opcion_borrar_gasto(datos):
    """Muestra el historial y borra el gasto que elija el usuario."""
    lista = listar_gastos(datos)
    if not lista:
        print("No hay gastos para borrar.")
        return
    opcion_historial(datos)
    posicion = pedir_numero_entero("Número del gasto a borrar (Enter para cancelar): ", 1, len(lista))
    if posicion is None:
        print("No se ha borrado nada.")
        return
    if borrar_gasto(datos, posicion):
        print("Gasto borrado.")
    else:
        print("No existe un gasto con ese número.")


def opcion_balances(datos):
    """Muestra el saldo de cada uno y quién paga a quién."""
    saldos = calcular_balances(datos)
    if not saldos:
        print("No hay participantes en el grupo.")
        return

    print("Saldos (positivo: le deben / negativo: debe):")
    for nombre, saldo in saldos.items():
        print(f"  {nombre}: {saldo:+.2f}€")

    pagos = calcular_liquidaciones(saldos)
    if not pagos:
        print("Las cuentas están saldadas, nadie debe nada.")
        return
    print("Pagos para dejar las cuentas a cero:")
    for pago in pagos:
        print(f"  - {pago}")


def main():
    """Carga los datos, muestra el menú en bucle y guarda al salir."""
    datos = cargar_datos()
    if not datos:
        datos = datos_vacios()

    opciones = {
        "1": opcion_participante,
        "2": opcion_ver_participantes,
        "3": opcion_gasto,
        "4": opcion_historial,
        "5": opcion_borrar_gasto,
        "6": opcion_balances,
    }

    try:
        while True:
            mostrar_menu()
            eleccion = input("Elige una opción: ").strip()
            if eleccion == "0":
                break
            if eleccion in opciones:
                opciones[eleccion](datos)
            else:
                print("Opción no válida, elige un número del 0 al 6.")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: se sale igual, guardando los datos
        print()

    try:
        guardar_datos(datos)
        print("Datos guardados. ¡Hasta luego!")
    except OSError:
        print("Error: no se han podido guardar los datos en el fichero.")


if __name__ == "__main__":
    main()
