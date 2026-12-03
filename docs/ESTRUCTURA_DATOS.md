# Acuerdo de estructura de datos e interfaces

Acuerdo del equipo para que todos los módulos sean compatibles entre sí. Se cumple desde el Sprint 1; cualquier cambio se propone con un Pull Request que modifique este documento.

## 1. Estructura de participantes

Los participantes se guardan como una lista de nombres (texto).

```json
"participantes": ["Ana", "Luis", "Marta"]
```

- Cada nombre es un texto sin espacios al principio ni al final.
- No puede haber nombres vacíos ni repetidos.

## 2. Estructura de gastos

Los gastos se guardan como una lista de diccionarios, en el orden en que se registran.

```json
"gastos": [
    {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}
]
```

| Campo | Tipo | Regla |
|---|---|---|
| `pagador` | texto | Debe estar en la lista de participantes |
| `concepto` | texto | Si llega vacío, se guarda "Sin concepto" |
| `importe` | número decimal | Mayor que 0, redondeado a 2 decimales |

## 3. Formato común: datos.json

Todo el programa trabaja con un único diccionario llamado `datos`:

```json
{
    "participantes": ["Ana", "Luis", "Marta"],
    "gastos": [
        {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}
    ]
}
```

- Cuando no hay datos, la estructura es `{"participantes": [], "gastos": []}`.
- Se guarda en `datos.json`, en la carpeta `gestor_gastos/`, con codificación UTF-8.
- `datos.json` no se sube al repositorio (está en el `.gitignore`).

## 4. Interfaces entre módulos

No se cambian nombres, parámetros ni lo que devuelve cada función sin acordarlo antes con el equipo.

### usuarios.py (HU2)

| Función | Recibe | Devuelve |
|---|---|---|
| `agregar_participante(datos, nombre)` | diccionario, texto | `True` si se añade, `False` si está vacío o repetido |
| `listar_participantes(datos)` | diccionario | lista de nombres |
| `existe_participante(datos, nombre)` | diccionario, texto | `True` o `False` |

### gastos.py (HU3)

| Función | Recibe | Devuelve |
|---|---|---|
| `registrar_gasto(datos, pagador, concepto, importe)` | diccionario, texto, texto, número decimal | `True` si se registra, `False` si el pagador no existe o el importe no es mayor que 0 |
| `listar_gastos(datos)` | diccionario | lista de gastos |
| `borrar_gasto(datos, posicion)` | diccionario, número entero (empieza en 1) | `True` si se borra, `False` si la posición no existe |
| `total_gastado(datos)` | diccionario | número decimal (0 si no hay gastos) |

### balances.py (HU4)

| Función | Recibe | Devuelve |
|---|---|---|
| `calcular_balances(datos)` | diccionario | diccionario nombre → saldo, por ejemplo `{"Ana": 40.0, "Luis": -20.0}`. Positivo: le deben. Negativo: debe |
| `calcular_liquidaciones(balances)` | el diccionario de saldos | lista de textos, por ejemplo `["Luis debe pagar 20.00€ a Ana"]` |

### storage.py (HU5)

| Función | Recibe | Devuelve |
|---|---|---|
| `datos_vacios()` | nada | `{"participantes": [], "gastos": []}` |
| `cargar_datos()` | nada | el diccionario `datos` leído de `datos.json` (o vacío si no existe) |
| `guardar_datos(datos)` | diccionario | nada |
| `exportar_resumen(balances, liquidaciones)` | saldos, lista de pagos | nada (Sprint 2, HU8) |

### main.py (HU1)

Usa las funciones de todos los módulos anteriores. Ningún otro módulo importa `main.py`.

## 5. Reglas comunes

1. Solo `main.py` usa `input()` y `print()`. Los demás módulos reciben datos y devuelven resultados.
2. Solo `storage.py` lee y escribe ficheros.
3. `main.py` convierte el importe a número antes de llamar a `registrar_gasto`.
4. El dinero se redondea a 2 decimales. Un saldo por debajo de 0,01 € se considera 0.
5. Las posiciones que ve el usuario empiezan en 1 (el historial muestra "1. Cena…").
