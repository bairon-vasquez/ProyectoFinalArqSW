# Spec CU-11: Consultar el estado de la reserva y del pago

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 09/12/2026 · Estado: aprobada en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Iteración 2 · Issue #34

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md). Los escenarios tienen ID `CU11-Enn`.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-11, RN-04, RN-05, RN-06), [vision.md](../../docs/vision.md) (S-10), [vista lógica](../../docs/vistas/01-logica.md), [vista de desarrollo](../../docs/vistas/03-desarrollo.md) y las specs de [CU-06](../006-reservar-boletas/spec.md), [CU-07](../007-pagar-reserva/spec.md), [CU-09](../009-vencer-reservas/spec.md) y [CU-10](../010-procesar-confirmacion/spec.md).

```gherkin
# language: es
# Traza: CU-11, RN-04, RN-05, RN-06, RT-04, RT-06, ADR-007
# Supuestos: S-10
Característica: CU-11 Consultar el estado de la reserva y del pago
  Como comprador
  quiero consultar el estado de mi reserva y de mi pago
  para saber si ya me confirmaron un pago pendiente

  # Datos de los ejemplos: Ana, con documento 1000000003, reservó 2 boletas de la localidad
  # "General" (precio 30000) del evento "Concierto de gala". El monto es 60000 y sus pagos quedan
  # pendientes en la pasarela simulada.

  Escenario: CU11-E01 Consultar una reserva con un pago pendiente (flujo básico)
    Dado la reserva de Ana con un pago pendiente
    Cuando Ana la consulta con el número de la reserva y su documento
    Entonces ve el evento "Concierto de gala", la localidad "General", 2 boletas y el monto 60000
    Y ve la reserva vigente, con la hora en que vence
    Y ve el pago pendiente, con su referencia

  Escenario: CU11-E02 Reserva sin ningún pago
    Dado una reserva vigente sin pago
    Cuando el comprador la consulta
    Entonces ve la reserva vigente y que todavía no tiene un pago

  Escenario: CU11-E03 El pago pendiente se confirma
    Dado la reserva de Ana con un pago pendiente
    Y la pasarela confirma el pago
    Cuando Ana la consulta otra vez
    Entonces ve la reserva confirmada y el pago aprobado

  Escenario: CU11-E04 Pago rechazado
    Dado una reserva vigente cuyo único pago fue rechazado con el motivo "Fondos insuficientes"
    Cuando el comprador la consulta
    Entonces ve la reserva vigente y el pago rechazado, con ese motivo

  Escenario: CU11-E05 Varios intentos de pago
    Dado una reserva con un pago rechazado y después uno aprobado
    Cuando el comprador la consulta
    Entonces ve el pago aprobado, que es el intento más reciente

  Escenario: CU11-E06 Reserva vencida por el reloj (RN-05)
    Dado una reserva vigente sin pago confirmado
    Cuando pasan 10 minutos en el reloj y el comprador la consulta
    Entonces ve la reserva vencida, aunque la tarea periódica todavía no la haya marcado

  Escenario: CU11-E07 Reserva anulada porque el evento se canceló
    Dado una reserva anulada por la cancelación del evento
    Cuando el comprador la consulta
    Entonces ve la reserva anulada

  Escenario: CU11-E08 Pago reembolsado
    Dado una reserva cuyo pago fue reembolsado
    Cuando el comprador la consulta
    Entonces ve el pago reembolsado, con su referencia

  Esquema del escenario: CU11-E09 No se encuentra la reserva (S-10)
    Dado la reserva de Ana
    Cuando se consulta <condición>
    Entonces se rechaza con el mismo error de reserva no encontrada
    Y la respuesta no muestra ningún dato de la reserva

    Ejemplos:
      | condición                                 |
      | con su número y el documento de otro      |
      | con un número que no existe y su documento |

  Escenario: CU11-E10 Falta un dato
    Cuando se consulta sin el número de la reserva o sin el documento
    Entonces se rechaza con un error que dice qué falta

  Escenario: CU11-E11 Consultar no cambia nada
    Dado una reserva vencida por el reloj que la tarea periódica todavía no marcó
    Cuando el comprador la consulta
    Entonces la reserva y sus pagos quedan en la base igual que antes
    Y no se llama a la pasarela ni se envía ningún mensaje

  Escenario: CU11-E12 El comprador consulta desde la pantalla (RT-06)
    Dado un comprador en la parte del comprador
    Cuando escribe el número de la reserva y su documento y pide consultar
    Entonces la pantalla muestra los datos de CU11-E01
    Y si la reserva no se encuentra, muestra el error
```

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Comprador |
| Precondición | El comprador hizo una reserva y conoce su número |
| Entrada | Número de la reserva y documento del comprador |
| Resultado | Estado de la reserva y de su último pago. Es solo lectura |
| Dependencias | CU-06 (la reserva) y CU-07 (el pago) |

"Vencida" se decide con la hora del puerto Reloj (RT-04, [CU-09](../009-vencer-reservas/spec.md)).

## Cómo se prueba

- **Automática:** CU11-E01 a E11, contra la API.
- **En la interfaz:** CU11-E12.

## Fuera de alcance

- Listar todas las reservas de un comprador.
- Ver o reenviar las boletas y sus códigos QR.
- Pagar o anular desde la consulta.
- Actualizar la pantalla sola: el comprador consulta cuando quiere.

## Decisiones

| ID | Tema | Decisión | Por qué |
|---|---|---|---|
| D-01 | Cómo busca el comprador | Con el número de la reserva y su documento (Bairon Vásquez, 09/12/2026) | No tiene contraseña (RN-04) y el número solo se podría adivinar |
| D-02 | Documento que no coincide | Mismo error que una reserva inexistente | No revela que la reserva existe |
| D-03 | Varios pagos | Se muestra el intento más reciente | Es el que dice en qué va la compra |
