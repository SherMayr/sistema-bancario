# Diseño y guion de presentación

## Cómo colaboran las clases

```mermaid
flowchart LR
    U[Cliente] --> I[AplicacionBancaria<br/>interfaz.py]
    I --> S[ServicioBancario<br/>banco.py]
    S --> R[RepositorioBanco<br/>datos.py]
    R --> D[(SQLite)]
    S -. devuelve .-> M[Cuenta / Movimiento]
```

- `AplicacionBancaria` captura datos y muestra resultados. No contiene SQL.
- `ServicioBancario` valida y decide. No conoce Tkinter.
- `RepositorioBanco` guarda y lee con consultas parametrizadas.
- `Cuenta` y `Movimiento` transportan datos inmutables.
- `ErrorBancario` y sus subclases representan los rechazos.
- `ErrorDatos` representa fallas de la base de datos; solo `datos.py` usa `sqlite3`.

## Ejemplo: un retiro

1. El botón **Retirar** llama a `AplicacionBancaria._operar`.
2. `ServicioBancario.retirar` convierte el texto a centavos y lo valida.
3. `_operar` abre una transacción, busca la cuenta y revisa los fondos.
4. El repositorio actualiza el saldo e inserta el movimiento.
5. Si todo sale bien se confirma (COMMIT); si algo falla se revierte (ROLLBACK).
6. La ventana muestra el nuevo saldo o el mensaje de error.

## Base de datos

Una cuenta tiene muchos movimientos: `movimientos.numero_cuenta` es clave foránea
de `cuentas.numero`. El dinero se guarda en centavos enteros para evitar errores
de redondeo.

## Guion de la demostración

1. Ejecuta `python main.py --demo`.
2. Intenta abrir una cuenta solo con "Ana".
3. Abre una cuenta para "Laura Méndez Ruiz".
4. Deposita `1000` y retira `250.50`.
5. Intenta depositar `12.345` y retirar `5000`.
6. Busca `0000000000` y después el número de Laura.
7. Retira `749.50`.
8. Cierra, vuelve a abrir y selecciona la cuenta de Laura.
9. Explica el diagrama de clases con el ejemplo del retiro.
