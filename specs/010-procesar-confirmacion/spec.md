# Spec CU-10: Procesar la confirmación de la pasarela

Autor: Sergio Velásquez · Revisa: Mariana García · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: borrador para revisión · Iteración 2 · Issue #31

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios tienen ID `CU10-Enn`.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-10, RN-03, RN-04, RN-06, RN-07, RN-11, EAC-05), [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) (confirmación posterior y reembolso), [ADR-006](../../docs/adr/ADR-006-persistencia.md), [vista lógica](../../docs/vistas/01-logica.md), [arquitectura.md](../../docs/arquitectura.md) (DT-01), [vision.md](../../docs/vision.md) (S-11, S-12) y las specs de [CU-08](../008-emitir-boletas/spec.md) y [CU-09](../009-vencer-reservas/spec.md).

```gherkin
# language: es
# Traza: CU-10, RN-03, RN-04, RN-06, RN-07, RN-08, RN-11, EAC-01, EAC-04, EAC-05, PA-03, OB-01, OB-04, RT-04, RT-05, ADR-005, ADR-006, ADR-007
# Supuestos: S-09, S-11, S-12
Característica: CU-10 Procesar la confirmación de la pasarela
  Como pasarela de pago
  quiero que se procese mi confirmación, incluida la tardía
  para que el comprador reciba sus boletas o su reembolso automático

  # Datos de los ejemplos: localidad con aforo 10. La reserva se creó en t0, antes de la hora de
  # inicio del evento, y su pago quedó pendiente. "Confirma" y "rechaza" son notificaciones que la
  # pasarela envía después, identificando el pago por su referencia.

  Escenario: CU10-E01 Confirmación con la reserva vigente (flujo básico)
    Dado una reserva vigente de 2 boletas con un pago pendiente
    Cuando la pasarela confirma el pago como aprobado antes de t0 + 10:00
    Entonces el pago queda aprobado y la reserva confirmada
    Y se emiten 2 boletas y el comprador las recibe como en CU-08

  Escenario: CU10-E02 Confirmación rechazada con la reserva vigente
    Dado una reserva vigente con un pago pendiente
    Cuando la pasarela rechaza el pago
    Entonces el pago queda rechazado con su motivo
    Y la reserva sigue vigente y el comprador puede volver a pagar
    # [NECESITA ACLARACIÓN: ¿se avisa al comprador de que su pago pendiente fue rechazado?]

  Escenario: CU10-E03 Confirmación rechazada con la reserva vencida
    Dado una reserva vencida con un pago pendiente
    Cuando la pasarela rechaza el pago
    Entonces el pago queda rechazado, la reserva sigue vencida y no se reembolsa nada
    # [NECESITA ACLARACIÓN: ¿se avisa al comprador en este caso?]

  Escenario: CU10-E04 Confirmación tardía con cupo (RN-07, EAC-05)
    Dado una reserva vencida de 2 boletas con un pago pendiente y 10 cupos disponibles
    Cuando la pasarela confirma el pago antes de la hora de inicio
    Entonces el pago queda aprobado, la reserva confirmada y se emiten 2 boletas
    Y el cupo baja a 8
    # [NECESITA ACLARACIÓN: si la reserva vencida tenía descuento y el comprador ya usó el descuento en otra reserva del mismo evento, ¿se confirma (quedarían dos boletas con descuento, contra RN-09) o se reembolsa?]

  Escenario: CU10-E05 Confirmación tardía sin cupo suficiente (RN-07, EAC-05)
    Dado una reserva vencida de 2 boletas con un pago pendiente y 1 solo cupo disponible
    Cuando la pasarela confirma el pago
    Entonces no se confirma la reserva ni se emite ninguna boleta
    Y se reembolsa el monto completo sobre la referencia del pago y el pago queda reembolsado
    Y se avisa al comprador
    Y el cupo sigue en 1
    # [NECESITA ACLARACIÓN: ¿qué debe decir el aviso de reembolso? ¿Debe incluir el motivo, el monto y la referencia?]

  Escenario: CU10-E06 Confirmación desde la hora de inicio (RN-07, RN-11, EAC-05)
    Dado una reserva creada 5 minutos antes de la hora de inicio con un pago pendiente y cupo disponible
    Cuando la pasarela confirma exactamente a la hora de inicio, aunque la reserva siga dentro de sus 10 minutos
    Entonces se reembolsa y se avisa, sin emitir boletas

  Escenario: CU10-E07 Evento cancelado (S-11, EAC-05)
    Dado un pago pendiente de una reserva cuyo evento fue cancelado
    Cuando la pasarela confirma el pago
    Entonces se reembolsa y se avisa, sin emitir boletas

  Escenario: CU10-E08 Más de 4 boletas (S-12, EAC-05)
    Dado una reserva vencida de 2 boletas con un pago pendiente
    Y el mismo comprador con 3 boletas en el evento, entre pagadas y en reservas vigentes
    Cuando la pasarela confirma el pago
    Entonces se reembolsa y se avisa, sin emitir boletas

  Escenario: CU10-E09 Notificación repetida (EAC-05)
    Dado un pago que ya se procesó como aprobado, rechazado o reembolsado
    Cuando la pasarela envía otra vez la confirmación
    Entonces no cambia nada: no se emiten boletas, no se reembolsa ni se avisa de nuevo

  Escenario: CU10-E10 Dos notificaciones simultáneas del mismo pago
    Dado un pago pendiente
    Cuando llegan dos confirmaciones al mismo tiempo
    Entonces el efecto ocurre una sola vez: un juego de boletas o un reembolso, nunca dos

  Escenario: CU10-E11 La confirmación compite por el último cupo (RN-03)
    Dado una reserva vencida de 1 boleta con un pago pendiente y 1 cupo disponible
    Cuando a la vez llega la confirmación y otro comprador reserva 1 boleta
    Entonces solo uno se queda con el cupo
    Y si lo toma la nueva reserva, el pago confirmado se reembolsa y se avisa
    Y la localidad nunca queda con más boletas que su aforo

  Escenario: CU10-E12 La pasarela sigue en pendiente
    Dado un pago pendiente
    Cuando la pasarela notifica de nuevo que está pendiente
    Entonces no cambia nada

  Escenario: CU10-E13 Notificación de un pago desconocido
    Dado una referencia que no corresponde a ningún pago registrado
    Cuando llega una notificación con esa referencia
    Entonces no cambia ningún pago ni reserva
    # [NECESITA ACLARACIÓN: ¿qué se le responde a la pasarela: un error de pago no encontrado o una aceptación sin efecto? Lo mismo para una notificación con formato inválido]

  Escenario: CU10-E14 La pasarela rechaza el reembolso (DT-01)
    Dado una confirmación que obliga a reembolsar y una pasarela que rechaza el reembolso
    Cuando se procesa la confirmación
    Entonces el fallo queda registrado y el reembolso no se reintenta
    Y el comprador recibe un aviso para que se contacte directamente con la pasarela de pago
    Y no se emiten boletas
    # [NECESITA ACLARACIÓN: ¿en qué estado queda el pago cuando el reembolso se rechaza? La vista lógica no tiene un estado para "cobrado y sin reembolsar"]
    # [NECESITA ACLARACIÓN: si la pasarela no responde al pedir el reembolso (no lo rechaza), ¿se trata igual que DT-01?]

  # [NECESITA ACLARACIÓN: si falla el envío del aviso de reembolso, ¿basta con registrarlo sin reintentar, como en CU-08 (D-08)?]

  # [NECESITA ACLARACIÓN: si la emisión de boletas falla del todo al confirmar, el pago seguiría pendiente y ni CU-09 ni DT-02 lo resuelven (solo tratan pagos iniciados). ¿Qué debe pasar?]

  # [NECESITA ACLARACIÓN: CU-09 (E15, P-05) pide aplicar esta regla a una respuesta tardía de un pago iniciado, que puede estar ya rechazado por falta de respuesta. El ADR-005 dice que CU-10 no hace nada si el pago no está pendiente. ¿Cuál se ajusta?]

  Escenario: CU10-E15 Cinco casos de confirmación tardía con el reloj adelantable (EAC-04, EAC-05)
    Dado el sistema con RELOJ=controlable y pagos pendientes de compradores de prueba
    Cuando se adelanta el reloj y se confirma cada caso: con cupo, sin cupo, tras la hora de inicio, evento cancelado y más de 4 boletas
    Entonces el primero se confirma con sus boletas y los otros cuatro se reembolsan y avisan
    Y los 5 de 5 casos dan ese resultado
    Y ninguna reserva queda pagada dos veces
    Y la prueba no espera los 10 minutos

  Escenario: CU10-E16 Otra pasarela por configuración (EAC-01)
    Dado el sistema con PASARELA_PAGO=simulada_a
    Cuando se ejecuta CU10-E01, se cambia a simulada_b, se reinicia y se repite
    Entonces el resultado funcional es el mismo y ningún archivo de código cambia
```

## Cómo se decide

Solo se procesa una confirmación de un pago **pendiente**; la hora es la del Reloj en el momento en que llega.

| Situación al llegar un "aprobado" | Resultado |
|---|---|
| Evento cancelado (S-11) | Reembolso y aviso |
| Desde la hora de inicio (RN-07, RN-11) | Reembolso y aviso |
| El comprador pasaría de 4 boletas (S-12) | Reembolso y aviso |
| Reserva vencida y sin cupo suficiente (RN-07) | Reembolso y aviso |
| Cualquier otro caso (reserva vigente, o vencida con cupo) | Reserva confirmada y boletas (CU-08) |

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Pasarela de pago, por su notificación. En la demostración se dispara a mano desde la documentación de la API ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)) |
| Sistemas externos | Pasarela de pago y mensajería |
| Precondición | Existe un pago pendiente creado con CU-07 |
| Dependencias | CU-07 (el pago), CU-08 (emisión y envío) y CU-09 (vencimiento) |

## Cómo se prueba el reembolso rechazado

Las pasarelas simuladas siempre aprueban el reembolso (DT-01), así que CU10-E14 se comprueba con una pasarela de prueba que lo rechaza.

## Fuera de alcance

- Cancelar el evento y reembolsar sus boletas: CU-04.
- Consultar el estado de la reserva y del pago: CU-11.
- Validar quién envía la notificación (R-13, aceptado con simulados, S-06).

## Preguntas abiertas

Son las marcas `[NECESITA ACLARACIÓN]` del bloque anterior; la revisión termina cuando no quede ninguna.
