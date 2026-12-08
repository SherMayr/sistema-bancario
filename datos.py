"""Capa de acceso a datos (SQLite). No contiene reglas bancarias ni interfaz.

Los importes se guardan como centavos enteros para evitar errores de redondeo.
"""
import sqlite3
from contextlib import contextmanager

ESQUEMA = """
CREATE TABLE IF NOT EXISTS cuentas (
    numero          TEXT PRIMARY KEY,
    titular         TEXT NOT NULL,
    saldo_centavos  INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0)
);
CREATE TABLE IF NOT EXISTS movimientos (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta    TEXT NOT NULL REFERENCES cuentas(numero),
    tipo             TEXT NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
    importe_centavos INTEGER NOT NULL CHECK (importe_centavos > 0),
    fecha            TEXT NOT NULL
);
"""


class ErrorDatos(Exception):
    """Falló la lectura o escritura de los datos."""


class NumeroDuplicado(ErrorDatos):
    """Ya existe una cuenta con ese número."""


class RepositorioBanco:
    """Lee y escribe cuentas y movimientos."""

    def __init__(self, ruta_bd):
        # isolation_level=None: las transacciones se controlan explícitamente.
        try:
            self._conexion = sqlite3.connect(str(ruta_bd), isolation_level=None)
            self._conexion.row_factory = sqlite3.Row
            self._conexion.execute("PRAGMA foreign_keys = ON")
            self._conexion.executescript(ESQUEMA)
        except sqlite3.Error as error:
            raise ErrorDatos(str(error)) from error

    def _ejecutar(self, sql, parametros=()):
        """Ejecuta una consulta parametrizada y traduce los errores de SQLite."""
        try:
            return self._conexion.execute(sql, parametros).fetchall()
        except sqlite3.Error as error:
            raise ErrorDatos(str(error)) from error

    @contextmanager
    def transaccion(self):
        """Confirma todo si no hay errores; en caso contrario revierte todo."""
        self._ejecutar("BEGIN IMMEDIATE")
        try:
            yield
            self._ejecutar("COMMIT")
        except BaseException:
            if self._conexion.in_transaction:
                self._conexion.execute("ROLLBACK")
            raise

    def insertar_cuenta(self, numero, titular):
        """Guarda una cuenta nueva con saldo cero."""
        if self.obtener_cuenta(numero) is not None:
            raise NumeroDuplicado("El número de cuenta ya existe.")
        self._ejecutar(
            "INSERT INTO cuentas (numero, titular, saldo_centavos) VALUES (?, ?, 0)",
            (numero, titular),
        )

    def obtener_cuenta(self, numero):
        """Devuelve la fila de una cuenta o None."""
        filas = self._ejecutar(
            "SELECT numero, titular, saldo_centavos FROM cuentas WHERE numero = ?",
            (numero,),
        )
        return filas[0] if filas else None

    def listar_cuentas(self):
        """Devuelve todas las filas de cuentas."""
        return self._ejecutar(
            "SELECT numero, titular, saldo_centavos FROM cuentas ORDER BY titular, numero"
        )

    def actualizar_saldo(self, numero, saldo_centavos):
        """Escribe el nuevo saldo en centavos."""
        self._ejecutar(
            "UPDATE cuentas SET saldo_centavos = ? WHERE numero = ?",
            (saldo_centavos, numero),
        )

    def insertar_movimiento(self, numero, tipo, importe_centavos, fecha):
        """Registra un movimiento."""
        self._ejecutar(
            "INSERT INTO movimientos (numero_cuenta, tipo, importe_centavos, fecha) "
            "VALUES (?, ?, ?, ?)",
            (numero, tipo, importe_centavos, fecha),
        )

    def listar_movimientos(self, numero):
        """Devuelve los movimientos de una cuenta, del más reciente al más antiguo."""
        return self._ejecutar(
            "SELECT numero_cuenta, tipo, importe_centavos, fecha FROM movimientos "
            "WHERE numero_cuenta = ? ORDER BY id DESC",
            (numero,),
        )

    def cerrar(self):
        """Cierra la conexión."""
        self._conexion.close()
