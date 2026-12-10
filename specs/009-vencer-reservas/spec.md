# Spec CU-09: Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobada en [#234](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/234) por Mariana García, 08/12/2026 · Iteración 2 · Issue #30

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
    Y no se notifica al comprador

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
    Y no se notifica al comprador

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
    Y el aviso dice que la reserva venció, que no se emitieron boletas y que, si le hicieron el cobro, se contacte directamente con la pasarela de pago


  Escenario: CU09-E14 Falla el envío del aviso
    Dado una reserva con un pago iniciado sin respuesta y la mensajería fallando
    Cuando el reloj llega a t0 + 10:00 y corre la tarea periódica
    Entonces la reserva queda vencida, el cupo vuelve a 10 y el pago queda rechazado
    Y el fallo del envío queda registrado
    Y el aviso no se reintenta

  Escenario: CU09-E15 La pasarela responde "aprobado" después del vencimiento (RN-07)
    Dado un pago pedido en t0 + 9:59 cuya respuesta todavía no ha llegado
    Cuando el reloj llega a t0 + 10:00 y después la pasarela responde "aprobado"
    Entonces la respuesta se trata como una confirmación tardía, haya corrido o no la tarea periódica
    Y la reserva solo se confirma si todavía hay cupo y se cumplen las demás condiciones de CU-10
    Y en caso contrario se reembolsa el pago y se avisa al comprador
    Y la localidad nunca queda con más boletas que su aforo

  Escenario: CU09-E16 La pasarela responde "pendiente" o "rechazado" después del vencimiento
    Dado un pago iniciado que la tarea periódica ya rechazó por falta de respuesta
    Cuando la pasarela responde "pendiente"
    Entonces el pago queda pendiente con su referencia, para que CU-10 procese su confirmación
    Cuando en otro caso igual la pasarela responde "rechazado"
    Entonces el pago queda rechazado con el motivo que dio la pasarela
    Y en ningún caso la reserva vuelve a estar vigente

  Escenario: CU09-E17 Pago iniciado sin respuesta de una reserva anulada (CU-04, D-14)
    Dado una reserva anulada porque se canceló su evento, con un pago iniciado sin respuesta
    Cuando el reloj llega al vencimiento de la reserva y corre la tarea periódica
    Entonces el pago queda rechazado con el motivo "sin respuesta de la pasarela"
    Y la reserva sigue anulada
    Y se avisa al comprador como en CU09-E10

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
| Dependencias | CU-06 (la reserva), CU-07 (los pagos), Reloj y persistencia. El aviso al comprador depende de la mensajería (P-03) |

## Cómo se prueba

- **Automática:** con el reloj controlable se comprueban los límites 9:59 y 10:00, y se ejecuta un ciclo de la tarea sin esperar los 30 segundos. Ninguna prueba espera más de 1 minuto real.
- **Demostración:** con `RELOJ=controlable`, reservar, adelantar el reloj con la ruta de demostración y consultar la cartelera (CU09-E12). El reloj controlable solo avanza cuando se adelanta; la tarea sigue corriendo cada 30 segundos reales.

## Fuera de alcance

- Resolver la confirmación tardía y reembolsar: CU-10.
- Anular las reservas de un evento cancelado: CU-04.
- Consultar el estado de la reserva: CU-11.

## Decisión tomada en CU-04

La [D-14 de CU-04](../004-cancelar-evento/spec.md) extiende la DT-02 a las reservas anuladas, para que ningún pago quede iniciado para siempre (CU09-E17).

## Decisiones propuestas

Resuelven las dudas de la primera versión. Quedan sujetas a la revisión del pull request.

| ID | Tema | Decisión | Por qué |
|---|---|---|---|
| P-01 | Aviso al vencer | Solo se notifica el pago iniciado sin respuesta (DT-02) | Es el único aviso que piden los documentos |
| P-02 | Contenido del aviso | Reserva vencida, sin boletas y, si hubo cobro, contactar a la pasarela | Mismo criterio que DT-01 |
| P-03 | Adaptadores de mensajería | Los entrega CU-08, que va antes en el backlog. Si CU-09 se implementa primero, su `plan.md` los incluye (`MensajeriaConsola` y `MensajeriaArchivo`, [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)) | No agrega puertos ni adaptadores nuevos |
| P-04 | Falla del aviso | El vencimiento se guarda primero; el fallo se registra y no se reintenta | La liberación del cupo (OB-04) no depende de la mensajería |
| P-05 | Respuesta de la pasarela después del vencimiento | Se aplica RN-07, como en la confirmación tardía | Evita la sobreventa (RN-03) y no deja un cobro sin boletas ni reembolso |

## Cambios que exige P-05 fuera de esta spec

No se hacen en este pull request:

- **CU-07:** al recibir la respuesta debe releer el pago y la vigencia de la reserva antes de guardar. Hoy confirma la reserva sin comprobarlo.
- **CU-10:** la regla de confirmación tardía debe poder aplicarse a esa respuesta; CU-07 depende de que exista.
- **[Vista lógica](../../docs/vistas/01-logica.md):** el pago rechazado por falta de respuesta puede pasar a pendiente, aprobado o reembolsado.
- **DT-02 y [ADR-006](../../docs/adr/ADR-006-persistencia.md):** el riesgo de cobro sin resolver queda solo para cuando la respuesta nunca llega.
