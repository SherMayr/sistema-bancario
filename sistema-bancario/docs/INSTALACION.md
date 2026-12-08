# Guía de instalación

## Requisitos

- Python 3.8 o superior, con Tkinter y SQLite (incluidos en el instalador oficial).
- No se instalan paquetes adicionales ni un servidor de base de datos.

## 1. Instalar Python

**Windows:** descarga el instalador de <https://www.python.org/downloads/>.
Marca **Add python.exe to PATH** y deja activada la opción **tcl/tk and IDLE**.

**macOS:** usa el instalador oficial del mismo sitio.

**Linux (Debian o Ubuntu):**

    sudo apt update
    sudo apt install python3 python3-tk

## 2. Comprobar la instalación

    python --version
    python -m tkinter

El segundo comando debe abrir una ventana pequeña de prueba.
En Windows puedes usar `py` en lugar de `python`; en macOS y Linux, `python3`.

## 3. Obtener el proyecto

Desde la página del repositorio elige **Code > Download ZIP** y descomprímelo,
o clónalo con `git clone` usando la dirección que muestra el botón **Code**.

## 4. Ejecutar

Abre una terminal **dentro de la carpeta del proyecto** (la que contiene `main.py`):

    python main.py --demo

## 5. Verificar

    python -m unittest pruebas -v

Resultado esperado: `Ran 11 tests` y `OK`.

## Base de datos

Se crea sola junto a `main.py`: `demo.db` con `--demo`, o `banco.db` sin esa opción.
Para reiniciar la demostración, cierra la aplicación y borra `demo.db`.

## Problemas frecuentes

| Mensaje o síntoma | Solución |
|---|---|
| `python` no se reconoce como comando | Usa `py`, o reinstala marcando *Add to PATH* |
| `No module named 'tkinter'` | Linux: instala `python3-tk`. Windows: modifica la instalación y activa *tcl/tk* |
| `can't open file 'main.py'` | La terminal no está en la carpeta del proyecto |
| No se pudo abrir la base de datos | Mueve el proyecto a una carpeta con permiso de escritura |
