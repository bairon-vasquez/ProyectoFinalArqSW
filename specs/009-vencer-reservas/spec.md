# Spec CU-09: Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: borrador para revisión · Iteración 2 · Issue #30

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios tienen ID `CU09-Enn`.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-09, RN-03, RN-05, RN-06, RN-07, EAC-04, EAC-05, PA-07), [vista lógica](../../docs/vistas/01-logica.md), [ADR-006](../../docs/adr/ADR-006-persistencia.md), [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) (V3, tarea cada 30 s), [arquitectura.md](../../docs/arquitectura.md) (DT-02) y [vision.md](../../docs/vision.md) (OB-04).

```gherkin
# language: es
# Traza: CU-09, RN-03, RN-05, RN-06, RN-07, OB-04, RT-04, EAC-04, EAC-05, PA-07, ADR-005, ADR-006, ADR-007
Característica: CU-09 Vencer reservas sin pago confirmado
  Como sistema, por el reloj
  quiero vencer las reservas sin pago confirmado a los 10 minutos
  para liberar el cupo a tiempo

  # Datos de los ejemplos: localidad con aforo 10, sin boletas pagadas ni otras reservas.
  # t0 es la hora del Reloj al crear la reserva. La tarea periódica corre cada 30 segundos reales
  # y decide qué venció con la hora del Reloj, no con la del sistema ni la de la base de datos.

  Escenario: CU09-E01 La tarea periódica vence una reserva sin pago (flujo básico)
    Dado una reserva vigente de 4 boletas creada en t0, sin ningún pago
    Cuando el reloj llega a t0 + 10:00 y corre la tarea periódica
    Entonces la reserva queda vencida
    Y el cupo de la localidad vuelve de 6 a 10
    # [NECESITA ACLARACIÓN: ¿se notifica al comprador cuando vence una reserva sin ningún pago, con pagos rechazados o con un pago pendiente? Los documentos solo piden el aviso para el pago iniciado sin respuesta (DT-02)]

  Escenario: CU09-E02 Límite del plazo (EAC-04)
    Dado una reserva de 4 boletas creada en t0
    Cuando se consulta el cupo en t0 + 9:59
    Entonces el cupo es 6
    Y la reserva sigue vigente aunque corra la tarea periódica
    Cuando se consulta el cupo en t0 + 10:00
    Entonces el cupo es 10

  Escenario: CU09-E03 El cupo se libera al consultar, antes de que corra la tarea
    Dado una reserva de 4 boletas creada en t0
    Cuando el reloj llega a t0 + 10:00 y se consulta la cartelera antes del siguiente ciclo de la tarea
    Entonces el cupo mostrado es 10
    Y otro comprador puede reservar esas boletas

  Escenario: CU09-E04 Las boletas de una reserva vencida no cuentan para el máximo por comprador
    Dado un comprador cuya reserva de 4 boletas venció
    Cuando reserva 4 boletas del mismo evento
    Entonces se acepta

  Escenario: CU09-E05 Pagar una reserva vencida
    Dado una reserva creada en t0 cuyo estado todavía no ha cambiado la tarea periódica
    Cuando el comprador intenta pagar en t0 + 10:00
    Entonces se rechaza porque la reserva venció
    Y no se llama a la pasarela ni se registra un pago

  Escenario: CU09-E06 Una reserva pagada no vence
    Dado una reserva de 4 boletas confirmada con un pago aprobado
    Cuando el reloj pasa de t0 + 10:00 y corre la tarea periódica
    Entonces la reserva sigue confirmada
    Y el cupo sigue en 6

  Escenario: CU09-E07 Una reserva con un pago rechazado vence igual
    Dado una reserva de 4 boletas con un pago rechazado
    Cuando el reloj llega a t0 + 10:00 y corre la tarea periódica
    Entonces la reserva queda vencida y el cupo vuelve a 10
    Y el pago sigue rechazado con su motivo original

  Escenario: CU09-E08 Una reserva con un pago pendiente vence igual (RN-05, EAC-05)
    Dado una reserva de 4 boletas con un pago pendiente
    Cuando el reloj llega a t0 + 10:00 y corre la tarea periódica
    Entonces la reserva queda vencida y el cupo vuelve a 10
    Y el pago sigue pendiente, a la espera de la confirmación de la pasarela

  Escenario: CU09-E09 La confirmación llega después del vencimiento (relación con CU-10)
    Dado una reserva vencida por la tarea periódica con un pago pendiente
    Cuando la pasarela confirma el pago
    Entonces el vencimiento no impide procesar la confirmación
    Y CU-10 decide si confirma la reserva o reembolsa (RN-07, S-11, S-12)

  Escenario: CU09-E10 Pago iniciado sin respuesta de la pasarela (DT-02)
    Dado una reserva de 4 boletas con un pago iniciado que nunca recibió resultado
    Cuando el reloj llega a t0 + 10:00 y corre la tarea periódica
    Entonces la reserva queda vencida y el cupo vuelve a 10
    Y el pago queda rechazado con el motivo "sin respuesta de la pasarela"
    Y se notifica al comprador
    Y no se vuelve a consultar a la pasarela
    # [NECESITA ACLARACIÓN: ¿qué debe decir la notificación al comprador? DT-02 deja que resuelva con la pasarela un posible cobro, pero no fija el contenido]
    # [NECESITA ACLARACIÓN: el puerto de mensajería existe pero no tiene adaptador. ¿CU-09 construye los adaptadores de MENSAJERIA o los entrega CU-08 y CU-09 depende de él?]
    # [NECESITA ACLARACIÓN: si la notificación falla, ¿la reserva queda vencida de todos modos? ¿Se reintenta el aviso?]

  # [NECESITA ACLARACIÓN: un pago iniciado puede no estar perdido, sino esperando todavía la respuesta (se pidió antes de t0 + 10:00). Si CU-09 ya lo rechazó y después la pasarela responde "aprobado" o "pendiente" a CU-07, ¿qué debe pasar? Hoy CU-07 guardaría esa respuesta encima y, si es "aprobado", confirmaría la reserva aunque su cupo ya se haya vendido a otro (contradice RN-03)]

  Escenario: CU09-E11 La tarea no repite lo que ya hizo
    Dado una reserva ya vencida por la tarea periódica
    Cuando la tarea vuelve a correr
    Entonces la reserva y sus pagos no cambian
    Y no se envía otra notificación

  Escenario: CU09-E12 Vencimiento demostrado con el reloj adelantable (EAC-04)
    Dado el sistema con RELOJ=controlable y una reserva de 4 boletas creada en t0
    Cuando se adelanta el reloj 599 segundos
    Entonces la cartelera muestra cupo 6
    Cuando se adelanta el reloj 1 segundo más
    Entonces la cartelera muestra cupo 10 de inmediato
    Y en máximo 1 minuto real la reserva queda vencida por la tarea periódica
    Y toda la prueba se hace sin esperar los 10 minutos

  Escenario: CU09-E13 Con el reloj del sistema no se puede adelantar la hora
    Dado el sistema con RELOJ=sistema
    Cuando se intenta adelantar el reloj
    Entonces la operación no existe
```

## Cómo se libera el cupo

El cupo no es un contador que se devuelva: es aforo − boletas pagadas − boletas en reservas vigentes (RN-03), calculado con la hora del Reloj ([ADR-006](../../docs/adr/ADR-006-persistencia.md)). Una reserva deja de contar en `vence_en`, aunque la tarea periódica todavía no la haya marcado como vencida. La tarea deja el estado al día y atiende lo que depende del vencimiento (el pago iniciado sin respuesta).

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | El sistema, por el reloj (tarea periódica). No hay acción del comprador ni pantalla |
| Precondición | Existen reservas creadas con CU-06 |
| Dependencias | CU-06 (la reserva), CU-07 (los pagos), Reloj y persistencia. El aviso al comprador depende de la mensajería (ver las aclaraciones) |

## Cómo se prueba

- **Automática:** con el reloj controlable se comprueban los límites 9:59 y 10:00, y se ejecuta un ciclo de la tarea sin esperar los 30 segundos. Ninguna prueba espera más de 1 minuto real.
- **Demostración:** con `RELOJ=controlable`, reservar, adelantar el reloj con la ruta de demostración y consultar la cartelera (CU09-E12). El reloj controlable solo avanza cuando se adelanta; la tarea sigue corriendo cada 30 segundos reales.

## Fuera de alcance

- Resolver la confirmación tardía y reembolsar: CU-10.
- Anular las reservas de un evento cancelado: CU-04.
- Consultar el estado de la reserva: CU-11.

## Preguntas abiertas

Son las marcas `[NECESITA ACLARACIÓN]` del bloque anterior; la revisión termina cuando no quede ninguna.
