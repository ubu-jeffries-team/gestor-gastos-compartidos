# Pruebas automáticas (Dev 6)
# Rama: feature/tests
#
# Ejecutar desde la carpeta gestor_gastos:  python -m unittest test_proyecto.py

import json
import os
import tempfile
import unittest
from unittest import mock

import balances
import gastos
import storage
import usuarios


def datos_vacios():
    """Diccionario de datos nuevo para cada test."""
    return {"participantes": [], "gastos": []}


def datos_con_grupo():
    """Grupo de tres participantes sin gastos."""
    return {"participantes": ["Ana", "Luis", "Marta"], "gastos": []}


# ----------------------------------------------------------------------
# HU1 - Participantes
# ----------------------------------------------------------------------
class TestUsuarios(unittest.TestCase):

    def setUp(self):
        self.datos = datos_vacios()

    def test_agregar_participante(self):
        resultado = usuarios.agregar_participante(self.datos, "Ana")
        self.assertTrue(resultado)
        self.assertIn("Ana", self.datos["participantes"])

    def test_agregar_varios_participantes(self):
        for nombre in ("Ana", "Luis", "Marta"):
            self.assertTrue(usuarios.agregar_participante(self.datos, nombre))
        self.assertEqual(self.datos["participantes"], ["Ana", "Luis", "Marta"])

    def test_no_permite_nombre_vacio_ni_repetido(self):
        # vacío
        self.assertIs(usuarios.agregar_participante(self.datos, ""), False)
        # repetido
        self.assertTrue(usuarios.agregar_participante(self.datos, "Ana"))
        self.assertIs(usuarios.agregar_participante(self.datos, "Ana"), False)
        self.assertEqual(self.datos["participantes"], ["Ana"])

    def test_no_permite_nombre_solo_espacios(self):
        self.assertIs(usuarios.agregar_participante(self.datos, "   "), False)
        self.assertEqual(self.datos["participantes"], [])

    def test_listar_participantes(self):
        usuarios.agregar_participante(self.datos, "Ana")
        usuarios.agregar_participante(self.datos, "Luis")
        self.assertEqual(usuarios.listar_participantes(self.datos), ["Ana", "Luis"])

    def test_listar_participantes_grupo_vacio(self):
        self.assertEqual(usuarios.listar_participantes(self.datos), [])

    def test_existe_participante(self):
        usuarios.agregar_participante(self.datos, "Ana")
        self.assertTrue(usuarios.existe_participante(self.datos, "Ana"))
        self.assertIs(usuarios.existe_participante(self.datos, "Pepe"), False)
# ----------------------------------------------------------------------
# HU2 - Registro y borrado de gastos  /  HU3 - Historial
# ----------------------------------------------------------------------
class TestGastos(unittest.TestCase):

    def setUp(self):
        self.datos = datos_con_grupo()

    def test_registrar_gasto(self):
        resultado = gastos.registrar_gasto(self.datos, "Ana", "Cena", 60.0)
        self.assertTrue(resultado)
        self.assertEqual(len(self.datos["gastos"]), 1)
        gasto = self.datos["gastos"][0]
        self.assertEqual(gasto["pagador"], "Ana")
        self.assertEqual(gasto["concepto"], "Cena")
        self.assertAlmostEqual(gasto["importe"], 60.0)

    def test_concepto_vacio_se_guarda_como_sin_concepto(self):
        # docs/ESTRUCTURA_DATOS.md, apartado 2
        self.assertTrue(gastos.registrar_gasto(self.datos, "Ana", "", 10.0))
        self.assertEqual(self.datos["gastos"][0]["concepto"], "Sin concepto")

    def test_importe_se_redondea_a_dos_decimales(self):
        # docs/ESTRUCTURA_DATOS.md, apartado 2
        self.assertTrue(gastos.registrar_gasto(self.datos, "Ana", "Cena", 10.456))
        self.assertAlmostEqual(self.datos["gastos"][0]["importe"], 10.46, places=2)

    def test_no_permite_importe_negativo_ni_pagador_inexistente(self):
        # importe negativo
        self.assertIs(gastos.registrar_gasto(self.datos, "Ana", "Cena", -10), False)
        # pagador que no está en el grupo
        self.assertIs(gastos.registrar_gasto(self.datos, "Pepe", "Cena", 20), False)
        # ninguno de los dos se ha guardado
        self.assertEqual(self.datos["gastos"], [])

    def test_no_permite_importe_cero(self):
        self.assertIs(gastos.registrar_gasto(self.datos, "Ana", "Cena", 0), False)
        self.assertEqual(self.datos["gastos"], [])

    def test_registrar_varios_gastos_en_orden(self):
        gastos.registrar_gasto(self.datos, "Ana", "Cena", 60.0)
        gastos.registrar_gasto(self.datos, "Luis", "Taxi", 15.0)
        conceptos = [g["concepto"] for g in self.datos["gastos"]]
        self.assertEqual(conceptos, ["Cena", "Taxi"])

    def test_listar_gastos(self):
        # Se rellenan los datos a mano para que HU3 se pueda probar
        # sin depender de que registrar_gasto (HU2) esté implementado.
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 15.0},
        ]
        lista = gastos.listar_gastos(self.datos)
        self.assertEqual(len(lista), 2)
        self.assertEqual(lista[0]["concepto"], "Cena")
        self.assertEqual(lista[1]["concepto"], "Taxi")

    def test_listar_gastos_vacio(self):
        self.assertEqual(gastos.listar_gastos(self.datos), [])

    def test_borrar_gasto(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 15.0},
        ]
        # Las posiciones empiezan en 1 (docs/ESTRUCTURA_DATOS.md, regla 5)
        self.assertTrue(gastos.borrar_gasto(self.datos, 1))
        self.assertEqual(len(self.datos["gastos"]), 1)
        self.assertEqual(self.datos["gastos"][0]["concepto"], "Taxi")

    def test_borrar_gasto_segunda_posicion(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 15.0},
        ]
        self.assertTrue(gastos.borrar_gasto(self.datos, 2))
        self.assertEqual([g["concepto"] for g in self.datos["gastos"]], ["Cena"])

    def test_borrar_gasto_posicion_cero_no_existe(self):
        # Con posiciones desde 1, la posición 0 no es válida
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}
        ]
        self.assertIs(gastos.borrar_gasto(self.datos, 0), False)
        self.assertEqual(len(self.datos["gastos"]), 1)

    def test_borrar_gasto_posicion_inexistente(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}
        ]
        self.assertIs(gastos.borrar_gasto(self.datos, 5), False)
        self.assertEqual(len(self.datos["gastos"]), 1)

    def test_borrar_gasto_con_lista_vacia(self):
        self.assertIs(gastos.borrar_gasto(self.datos, 1), False)
    def test_total_gastado(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 15.5},
        ]
        self.assertAlmostEqual(gastos.total_gastado(self.datos), 75.5)

    def test_total_gastado_sin_gastos(self):
        self.assertAlmostEqual(gastos.total_gastado(self.datos), 0.0)


# ----------------------------------------------------------------------
# HU4 - Balances y liquidaciones
# ----------------------------------------------------------------------
class TestBalances(unittest.TestCase):

    def setUp(self):
        self.datos = datos_con_grupo()

    def test_calcular_balances(self):
        # Ana paga 60 y se reparte entre los tres
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0}
        ]
        saldos = balances.calcular_balances(self.datos)
        self.assertAlmostEqual(saldos["Ana"], 40.0, places=2)
        self.assertAlmostEqual(saldos["Luis"], -20.0, places=2)
        self.assertAlmostEqual(saldos["Marta"], -20.0, places=2)

    def test_balances_sin_gastos_todos_a_cero(self):
        saldos = balances.calcular_balances(self.datos)
        self.assertEqual(set(saldos.keys()), {"Ana", "Luis", "Marta"})
        for saldo in saldos.values():
            self.assertAlmostEqual(saldo, 0.0, places=2)

    def test_balances_con_varios_pagadores(self):
        # Total 90 -> cada uno debería poner 30
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 30.0},
        ]
        saldos = balances.calcular_balances(self.datos)
        self.assertAlmostEqual(saldos["Ana"], 30.0, places=2)
        self.assertAlmostEqual(saldos["Luis"], 0.0, places=2)
        self.assertAlmostEqual(saldos["Marta"], -30.0, places=2)

    def test_la_suma_de_saldos_es_cero(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Cena", "importe": 60.0},
            {"pagador": "Luis", "concepto": "Taxi", "importe": 15.5},
        ]
        saldos = balances.calcular_balances(self.datos)
        # al redondear a céntimos puede sobrar 1 céntimo por persona
        self.assertAlmostEqual(sum(saldos.values()), 0.0, delta=0.03)

    def test_redondeo_importe_no_divisible_entre_tres(self):
        # 10 € entre 3 -> 3,33 por persona; la suma sigue siendo ~0
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Pizza", "importe": 10.0}
        ]
        saldos = balances.calcular_balances(self.datos)
        self.assertAlmostEqual(saldos["Luis"], -3.33, places=2)
        self.assertAlmostEqual(saldos["Marta"], -3.33, places=2)
        # al redondear a céntimos puede sobrar 1 céntimo por persona
        self.assertAlmostEqual(sum(saldos.values()), 0.0, delta=0.03)

    def test_balances_sin_participantes(self):
        saldos = balances.calcular_balances(datos_vacios())
        self.assertEqual(saldos, {})

    def test_calcular_liquidaciones(self):
        saldos = {"Ana": 40.0, "Luis": -20.0, "Marta": -20.0}
        pagos = balances.calcular_liquidaciones(saldos)
        self.assertEqual(len(pagos), 2)
        self.assertIn("Luis debe pagar 20.00€ a Ana", pagos)
        self.assertIn("Marta debe pagar 20.00€ a Ana", pagos)

    def test_liquidaciones_con_cuentas_a_cero(self):
        saldos = {"Ana": 0.0, "Luis": 0.0}
        self.assertEqual(balances.calcular_liquidaciones(saldos), [])

    def test_liquidaciones_con_importe_redondeado(self):
        self.datos["gastos"] = [
            {"pagador": "Ana", "concepto": "Pizza", "importe": 10.0}
        ]
        saldos = balances.calcular_balances(self.datos)
        pagos = balances.calcular_liquidaciones(saldos)
        self.assertEqual(len(pagos), 2)
        for pago in pagos:
            self.assertIn("3.33€", pago)
            self.assertIn("a Ana", pago)


# ----------------------------------------------------------------------
# HU5 - Persistencia JSON
# Cada test trabaja en una carpeta temporal para no tocar el datos.json real.
# ----------------------------------------------------------------------
class TestStorage(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir_original = os.getcwd()
        os.chdir(self.tmp.name)
        self.ruta = os.path.join(self.tmp.name, "datos.json")
        parche = mock.patch.object(storage, "ARCHIVO_DATOS", self.ruta)
        parche.start()
        self.addCleanup(parche.stop)

    def tearDown(self):
        os.chdir(self.dir_original)
        self.tmp.cleanup()

    def test_datos_vacios(self):
        self.assertEqual(storage.datos_vacios(), {"participantes": [], "gastos": []})

    def test_guardar_y_cargar(self):
        datos = {
            "participantes": ["Ana", "Luis"],
            "gastos": [{"pagador": "Ana", "concepto": "Cena", "importe": 60.0}],
        }
        storage.guardar_datos(datos)
        self.assertEqual(storage.cargar_datos(), datos)

    def test_guardar_crea_json_con_el_formato_esperado(self):
        storage.guardar_datos({"participantes": ["Ana"], "gastos": []})
        self.assertTrue(os.path.exists(self.ruta))
        with open(self.ruta, encoding="utf-8") as f:
            contenido = json.load(f)
        self.assertIn("participantes", contenido)
        self.assertIn("gastos", contenido)

    def test_cargar_sin_fichero_devuelve_datos_vacios(self):
        self.assertIs(os.path.exists(self.ruta), False)
        self.assertEqual(storage.cargar_datos(), storage.datos_vacios())

    def test_guardar_y_cargar_con_tildes_y_enes(self):
        datos = {
            "participantes": ["José", "Begoña"],
            "gastos": [{"pagador": "José", "concepto": "Café", "importe": 2.5}],
        }
        storage.guardar_datos(datos)
        self.assertEqual(storage.cargar_datos(), datos)

    def test_guardar_dos_veces_conserva_lo_ultimo(self):
        storage.guardar_datos({"participantes": ["Ana"], "gastos": []})
        storage.guardar_datos({"participantes": ["Ana", "Luis"], "gastos": []})
        self.assertEqual(storage.cargar_datos()["participantes"], ["Ana", "Luis"])


if __name__ == "__main__":
    unittest.main()
