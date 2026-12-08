# Sistema bancario de escritorio

Aplicación en Python con Tkinter y SQLite para abrir cuentas, depositar, retirar
y consultar el saldo y el historial. Usa datos ficticios.

![Ventana principal](docs/evidencia/05_retiro.png)

## Inicio rápido

    python main.py --demo          # con clientes ficticios (demo.db)
    python main.py                 # base propia (banco.db)
    python -m unittest pruebas -v  # pruebas

## Documentación

- [Guía de instalación](docs/INSTALACION.md)
- [Manual de usuario](docs/MANUAL_USUARIO.md)
- [Casos de prueba y evidencia](docs/PRUEBAS.md)
- [Diseño y guion de presentación](docs/PRESENTACION.md)

## Estructura

| Archivo       | Responsabilidad                                 |
|---------------|-------------------------------------------------|
| `main.py`     | Arranque y datos ficticios                      |
| `interfaz.py` | `AplicacionBancaria`: formularios y mensajes    |
| `banco.py`    | `ServicioBancario`: validaciones y reglas       |
| `datos.py`    | `RepositorioBanco`: SQLite y transacciones      |
| `pruebas.py`  | Pruebas automáticas                             |
