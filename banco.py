"""Reglas bancarias. No conoce Tkinter ni escribe SQL."""
import re
import secrets
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from datos import NumeroDuplicado

PATRON_IMPORTE = re.compile(r"[0-9]{1,12}(\.[0-9]{1,2})?|\.[0-9]{1,2}")
SALDO_MAXIMO_CENTAVOS = 10**15


class ErrorBancario(Exception):
    """Error esperado, con un mensaje apto para mostrar al usuario."""


class NombreInvalido(ErrorBancario):
    """El nombre del titular está incompleto o no es válido."""
    pass


class ImporteInvalido(ErrorBancario):
    """El importe no es positivo o tiene un formato incorrecto."""
    pass


class CuentaInexistente(ErrorBancario):
    """No hay una cuenta con el número indicado."""
    pass


class SaldoInsuficiente(ErrorBancario):
    """El retiro supera el saldo disponible."""
    pass


def formatear_dinero(centavos):
    """Convierte centavos enteros en texto, por ejemplo $1,000.00."""
    return f"${Decimal(centavos) / 100:,.2f}"


@dataclass(frozen=True)
class Cuenta:
    """Datos de una cuenta (inmutables)."""
    numero: str
    titular: str
    saldo_centavos: int

    @property
    def saldo_formateado(self):
        """Saldo listo para mostrar."""
        return formatear_dinero(self.saldo_centavos)


@dataclass(frozen=True)
class Movimiento:
    """Un depósito o retiro ya registrado (inmutable)."""
    numero_cuenta: str
    tipo: str
    importe_centavos: int
    fecha: str


class ServicioBancario:
    """Operaciones del banco: abrir, consultar, depositar y retirar."""

    def __init__(self, repositorio):
        """Recibe el repositorio donde se guardan los datos."""
        self._repositorio = repositorio

    # ---------- Validaciones ----------
    @staticmethod
    def validar_titular(texto):
        """Exige nombre y apellido, solo con letras, guiones o apóstrofos."""
        palabras = texto.split()
        if len(palabras) < 2:
            raise NombreInvalido("Escribe el nombre completo (nombre y apellido).")
        for palabra in palabras:
            letras = palabra.replace("-", "").replace("'", "").rstrip(".")
            if not letras.isalpha():
                raise NombreInvalido("El nombre solo puede contener letras.")
        nombre = " ".join(palabras)
        if len(nombre) > 100:
            raise NombreInvalido("El nombre no puede superar 100 caracteres.")
        return nombre

    @staticmethod
    def convertir_importe(texto):
        """Convierte '150.50' en 15050 centavos."""
        texto = texto.strip()
        if not PATRON_IMPORTE.fullmatch(texto):
            raise ImporteInvalido(
                "Importe inválido. Usa un número positivo con hasta dos "
                "decimales, sin comas ni símbolos (ejemplo: 1500.50)."
            )
        centavos = int(Decimal(texto) * 100)
        if centavos <= 0:
            raise ImporteInvalido("El importe debe ser mayor que cero.")
        return centavos

    # ---------- Cuentas ----------
    def abrir_cuenta(self, titular):
        """Valida el titular y crea una cuenta con número único y saldo cero."""
        titular = self.validar_titular(titular)
        for _ in range(10):
            numero = str(secrets.randbelow(9 * 10**9) + 10**9)  # 10 dígitos
            try:
                with self._repositorio.transaccion():
                    self._repositorio.insertar_cuenta(numero, titular)
                return Cuenta(numero, titular, 0)
            except NumeroDuplicado:
                continue  # número repetido: se genera otro
        raise ErrorBancario("No se pudo generar un número de cuenta. Intenta de nuevo.")

    def buscar_cuenta(self, numero):
        """Devuelve la cuenta o lanza CuentaInexistente."""
        fila = self._repositorio.obtener_cuenta(numero.strip())
        if fila is None:
            raise CuentaInexistente("No existe una cuenta con ese número.")
        return Cuenta(**dict(fila))

    def listar_cuentas(self):
        """Devuelve todas las cuentas."""
        return [Cuenta(**dict(fila)) for fila in self._repositorio.listar_cuentas()]

    def historial(self, numero):
        """Devuelve los movimientos de una cuenta."""
        cuenta = self.buscar_cuenta(numero)
        return [Movimiento(**dict(f))
                for f in self._repositorio.listar_movimientos(cuenta.numero)]

    # ---------- Operaciones ----------
    def depositar(self, numero, importe_texto):
        """Suma el importe al saldo y devuelve la cuenta actualizada."""
        return self._operar(numero, "DEPOSITO", self.convertir_importe(importe_texto))

    def retirar(self, numero, importe_texto):
        """Resta el importe si hay fondos y devuelve la cuenta actualizada."""
        return self._operar(numero, "RETIRO", self.convertir_importe(importe_texto))

    def _operar(self, numero, tipo, centavos):
        """Actualiza saldo e historial dentro de una sola transacción."""
        with self._repositorio.transaccion():
            cuenta = self.buscar_cuenta(numero)
            if tipo == "RETIRO":
                if centavos > cuenta.saldo_centavos:
                    raise SaldoInsuficiente(
                        f"Saldo insuficiente. Disponible: {cuenta.saldo_formateado}."
                    )
                nuevo_saldo = cuenta.saldo_centavos - centavos
            else:
                nuevo_saldo = cuenta.saldo_centavos + centavos
                if nuevo_saldo > SALDO_MAXIMO_CENTAVOS:
                    raise ImporteInvalido("El depósito excede el saldo máximo permitido.")
            self._repositorio.actualizar_saldo(cuenta.numero, nuevo_saldo)
            self._repositorio.insertar_movimiento(
                cuenta.numero, tipo, centavos,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            )
        return Cuenta(cuenta.numero, cuenta.titular, nuevo_saldo)
