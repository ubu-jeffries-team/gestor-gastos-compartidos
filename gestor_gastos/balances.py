# Módulo de balances 
# Rama: feature/hu4-balances

def calcular_balances(datos):
    """Calcula el saldo de cada participante, repartiendo los gastos a partes iguales.
    Positivo: le deben dinero. Negativo: debe dinero.
    Ejemplo: {"Ana": 40.0, "Luis": -20.0, "Marta": -20.0}"""
    if not datos or not datos.get("participantes"):
        return {}

    pagado = {}
    for nombre in datos["participantes"]:
        pagado[nombre] = 0.0
    
    for gasto in datos.get("gastos", []):
        pagador = gasto.get("pagador")
        if pagador in pagado:
            pagado[pagador] += float(gasto.get("importe", 0))
    
    parte = sum(pagado.values()) / len(pagado)
    
    balances = {}
    mayor = datos["participantes"][0]
    for nombre, total in pagado.items():
        balances[nombre] = round(total - parte, 2)
        if abs(balances[nombre]) > abs(balances[mayor]):
            mayor = nombre
    
    # Ajusta posibles céntimos sobrantes para que la suma de balances sea 0.0
    balances[mayor] = round(balances[mayor] - sum(balances.values()), 2)
    
    for nombre in balances:
        if balances[nombre] == 0:
            balances[nombre] =0.0
    
    return balances

def calcular_liquidaciones(balances):
    """A partir de los saldos, devuelve la lista de pagos para dejar las cuentas a cero.
    Ejemplo: ["Luis debe pagar 20.00€ a Ana", "Marta debe pagar 20.00€ a Ana"]"""
    if not balances:
        return []

    saldos = {}
    for nombre, saldo in balances.items():
        saldos[nombre] = round(saldo, 2)
    
    pagos = []
    for quien_paga in saldos:
        for quien_recibe in saldos:
            if saldos[quien_paga] < 0 and saldos[quien_recibe] > 0:
                pago = min(-saldos[quien_paga], saldos[quien_recibe])
                pagos.append(f"{quien_paga} debe pagar {pago:.2f}€ a {quien_recibe}")
                saldos[quien_paga] = round(saldos[quien_paga] + pago, 2)
                saldos[quien_recibe] = round(saldos[quien_recibe] - pago, 2)
    
    return pagos
            
