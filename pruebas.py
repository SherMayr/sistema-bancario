"""Pruebas de los requisitos: python -m unittest pruebas -v

El código CPxx de cada prueba corresponde al caso de docs/PRUEBAS.md.
"""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from banco import (CuentaInexistente, ImporteInvalido, NombreInvalido,
                   SaldoInsuficiente, ServicioBancario)
from datos import ErrorDatos, RepositorioBanco


class PruebasBanco(unittest.TestCase):
    """Cada prueba usa una base de datos temporal y una cuenta nueva."""

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "prueba.db"
        self._conectar()
        self.numero = self.banco.abrir_cuenta("María Pérez").numero

    def tearDown(self):
        self.repo.cerrar()
        self.carpeta.cleanup()

    def _conectar(self):
        self.repo = RepositorioBanco(self.ruta)
        self.banco = ServicioBancario(self.repo)

    def estado(self):
        """(saldo en centavos, cantidad de movimientos)."""
        return (self.banco.buscar_cuenta(self.numero).saldo_centavos,
                len(self.banco.historial(self.numero)))

    def test_cp01_apertura_en_cero(self):
        self.assertEqual(self.estado(), (0, 0))
        self.assertRegex(self.numero, r"^\d{10}$")
        otra = self.banco.abrir_cuenta("Juan O'Neil")
        self.assertNotEqual(otra.numero, self.numero)

    def test_cp02_nombre_incompleto(self):
        for nombre in ("", "   ", "Ana", "Ana 123"):
            with self.assertRaises(NombreInvalido, msg=nombre):
                self.banco.abrir_cuenta(nombre)
        self.assertEqual(len(self.banco.listar_cuentas()), 1)

    def test_cp03_buscar_por_numero(self):
        self.assertEqual(self.banco.buscar_cuenta(f" {self.numero} ").titular,
                         "María Pérez")

    def test_cp04_deposito_valido(self):
        self.banco.depositar(self.numero, "1000")
        self.assertEqual(self.estado(), (100000, 1))
        movimiento = self.banco.historial(self.numero)[0]
        self.assertEqual((movimiento.numero_cuenta, movimiento.tipo,
                          movimiento.importe_centavos),
                         (self.numero, "DEPOSITO", 100000))
        self.assertRegex(movimiento.fecha, r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d$")

    def test_cp05_retiro_valido(self):
        self.banco.depositar(self.numero, "1000")
        self.banco.retirar(self.numero, "250.50")
        self.assertEqual(self.estado(), (74950, 2))

    def test_cp06_importes_invalidos(self):
        for texto in ("", "0", "0.00", "-5", "12.345", "abc", "1,000", "1e3", "nan"):
            for operacion in (self.banco.depositar, self.banco.retirar):
                with self.assertRaises(ImporteInvalido, msg=texto):
                    operacion(self.numero, texto)
        self.assertEqual(self.estado(), (0, 0))

    def test_cp07_saldo_insuficiente(self):
        self.banco.depositar(self.numero, "100")
        with self.assertRaises(SaldoInsuficiente):
            self.banco.retirar(self.numero, "100.01")
        self.assertEqual(self.estado(), (10000, 1))

    def test_cp08_cuenta_inexistente(self):
        for accion in (lambda: self.banco.buscar_cuenta("0000000000"),
                       lambda: self.banco.depositar("0000000000", "10"),
                       lambda: self.banco.retirar("0000000000", "10")):
            with self.assertRaises(CuentaInexistente):
                accion()
        self.assertEqual(self.estado(), (0, 0))

    def test_cp09_retiro_total_deja_cero(self):
        self.banco.depositar(self.numero, "0.10")
        self.banco.depositar(self.numero, "0.20")
        self.banco.retirar(self.numero, "0.30")
        self.assertEqual(self.estado(), (0, 3))

    def test_cp10_fallo_al_registrar_revierte_el_saldo(self):
        # Un disparador hace que SQLite rechace el movimiento de verdad.
        with closing(sqlite3.connect(str(self.ruta))) as conexion:
            conexion.execute("CREATE TRIGGER fallo BEFORE INSERT ON movimientos "
                             "BEGIN SELECT RAISE(ABORT, 'fallo simulado'); END")
            conexion.commit()
        with self.assertRaises(ErrorDatos):
            self.banco.depositar(self.numero, "50")
        self.assertEqual(self.estado(), (0, 0))

    def test_cp12_importe_sin_cero_inicial(self):
        self.banco.depositar(self.numero, ".50")
        self.assertEqual(self.estado(), (50, 1))

    def test_numero_repetido_genera_otro(self):
        repetido = int(self.numero) - 10**9
        with patch("banco.secrets.randbelow", side_effect=[repetido, repetido + 1]):
            otra = self.banco.abrir_cuenta("Luis Mora")
        self.assertNotEqual(otra.numero, self.numero)

    def test_cp11_persistencia_al_reiniciar(self):
        self.banco.depositar(self.numero, "75.25")
        self.repo.cerrar()
        self._conectar()
        self.assertEqual(self.estado(), (7525, 1))


if __name__ == "__main__":
    unittest.main()
