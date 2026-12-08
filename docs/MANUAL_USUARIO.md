# Manual de usuario

Para abrir la aplicación consulta la [guía de instalación](INSTALACION.md).

## La ventana

| Zona | Para qué sirve |
|---|---|
| Abrir cuenta | Registrar un titular nuevo |
| Buscar por número | Localizar una cuenta |
| Cuentas | Seleccionar una cuenta con un clic |
| Consulta de saldo | Ver la cuenta activa y su saldo |
| Depósito o retiro | Mover dinero en la cuenta activa |
| Historial de movimientos | Ver cuenta, operación, importe y fecha (lo más reciente arriba) |

## Abrir una cuenta

1. Escribe el nombre completo (al menos nombre y apellido, solo letras).
2. Pulsa **Abrir cuenta** o la tecla Enter.

Se genera un número único de 10 dígitos y el saldo inicia en $0.00.

![Cuenta creada](evidencia/01_apertura.png)

## Seleccionar o buscar una cuenta

Haz clic en la lista, o escribe el número y pulsa **Buscar**.

![Búsqueda por número](evidencia/03_busqueda.png)

## Depositar

1. Comprueba que arriba aparece la cuenta correcta.
2. Escribe el importe y pulsa **Depositar**.

![Depósito](evidencia/04_deposito.png)

## Retirar

Escribe el importe y pulsa **Retirar**. Puedes retirar hasta el total disponible.

![Retiro](evidencia/05_retiro.png)

## Cómo escribir importes

| Correcto | Incorrecto | Motivo |
|---|---|---|
| `100` | `-100` | Debe ser positivo |
| `250.5`, `250.50` o `.50` | `250.505` | Máximo dos decimales |
| `1500` | `1,500` o `$1500` | Sin comas ni símbolos |

## Consultar saldo e historial

El saldo y el historial se actualizan después de cada operación. El botón
**Consultar saldo** vuelve a leerlos de la base de datos.

## Mensajes de error

Un error abre un aviso y se muestra en rojo. El saldo y el historial no cambian.

| Mensaje | Qué hacer |
|---|---|
| Escribe el nombre completo | Agrega el apellido |
| El nombre solo puede contener letras | Quita números y símbolos |
| Importe inválido | Revisa la tabla de importes |
| El importe debe ser mayor que cero | Escribe una cantidad mayor que 0 |
| Saldo insuficiente | Retira como máximo la cantidad disponible |
| No existe una cuenta con ese número | Revisa el número. La cuenta anterior sigue activa |
| Primero selecciona o busca una cuenta | Elige una cuenta |

## Cerrar

Cierra la ventana. Las cuentas y movimientos quedan guardados.
