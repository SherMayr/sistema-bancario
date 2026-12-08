"""Punto de entrada.

    python main.py          -> usa banco.db
    python main.py --demo   -> usa demo.db con clientes ficticios
"""
import sqlite3
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from banco import ServicioBancario
from datos import RepositorioBanco
from interfaz import AplicacionBancaria


def cargar_datos_ficticios(servicio):
    """Crea ejemplos solo si la base de demostración está vacía."""
    if servicio.listar_cuentas():
        return
    ana = servicio.abrir_cuenta("Ana López García")
    servicio.depositar(ana.numero, "2500.00")
    servicio.retirar(ana.numero, "350.75")
    carlos = servicio.abrir_cuenta("Carlos Ramírez Soto")
    servicio.depositar(carlos.numero, "800.50")


def main():
    """Conecta las tres capas y abre la ventana."""
    modo_demo = "--demo" in sys.argv
    ruta_bd = Path(__file__).with_name("demo.db" if modo_demo else "banco.db")
    raiz = tk.Tk()
    try:
        repositorio = RepositorioBanco(ruta_bd)
        servicio = ServicioBancario(repositorio)
        if modo_demo:
            cargar_datos_ficticios(servicio)
        AplicacionBancaria(raiz, servicio)
    except sqlite3.Error as error:
        raiz.withdraw()
        messagebox.showerror("Error", f"No se pudo abrir la base de datos:\n{error}")
        raiz.destroy()
        return
    try:
        raiz.mainloop()
    finally:
        repositorio.cerrar()


if __name__ == "__main__":
    main()
