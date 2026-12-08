# Casos de prueba

**Fecha de ejecución:** 7 de diciembre de 2026 · **Entorno:** Linux, Python 3.12
(las pruebas automáticas también pasaron en Python 3.8).

**Evidencia:** [salida de las pruebas automáticas](evidencia/resultado_unittest.txt)
y capturas de la ventana. Los avisos emergentes se interceptaron durante la
captura, por lo que las imágenes muestran el mensaje en rojo dentro de la ventana.
El recorrido de la ventana se automatizó con un script. La cuenta usada fue 6369665475.

| Caso | Entrada o acción | Resultado esperado | Resultado obtenido | Estado | Evidencia |
|---|---|---|---|---|---|
| CP01 | Abrir cuenta "Laura Méndez Ruiz" | Número único y saldo $0.00 | Cuenta 6369665475, saldo $0.00 | Aprobado | [captura](evidencia/01_apertura.png) |
| CP02 | Abrir cuenta "Ana" | Rechazo por nombre incompleto | "Escribe el nombre completo (nombre y apellido)." | Aprobado | [captura](evidencia/02_nombre_incompleto.png) |
| CP03 | Buscar 6369665475 | Se selecciona la cuenta | Cuenta seleccionada | Aprobado | [captura](evidencia/03_busqueda.png) |
| CP04 | Depositar 1000 | Saldo $1,000.00, 1 movimiento | Saldo $1,000.00, 1 movimiento | Aprobado | [captura](evidencia/04_deposito.png) |
| CP05 | Retirar 250.50 | Saldo $749.50, 2 movimientos | Saldo $749.50, 2 movimientos | Aprobado | [captura](evidencia/05_retiro.png) |
| CP06 | Depositar 12.345 | Rechazo, sin cambios | "Importe inválido…", $749.50, 2 movimientos | Aprobado | [captura](evidencia/06_importe_invalido.png) |
| CP07 | Retirar 5000 | Saldo insuficiente, sin cambios | "Saldo insuficiente…", $749.50, 2 movimientos | Aprobado | [captura](evidencia/07_saldo_insuficiente.png) |
| CP08 | Buscar 0000000000 | Cuenta inexistente | "No existe una cuenta con ese número." | Aprobado | [captura](evidencia/08_cuenta_inexistente.png) |
| CP09 | Retirar 749.50 | Saldo $0.00 | Saldo $0.00, 3 movimientos | Aprobado | [captura](evidencia/09_retiro_total.png) |
| CP10 | Falla simulada al registrar el movimiento | Se revierte el saldo | Saldo e historial intactos | Aprobado | prueba automática |
| CP11 | Cerrar y volver a abrir | Se conservan saldo e historial | Saldo $0.00, 3 movimientos | Aprobado | [captura](evidencia/11_tras_reiniciar.png) |
| CP12 | Depositar .50 | Se acepta como \$0.50 | Saldo \$0.50, 1 movimiento | Aprobado | prueba automática |

La prueba automática adicional `test_numero_repetido_genera_otro` comprueba que
un número de cuenta repetido no se reutiliza.

## Repetir las pruebas

    python -m unittest pruebas -v
