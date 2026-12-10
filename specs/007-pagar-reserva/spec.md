# Spec CU-07: Pagar reserva

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 27/11/2026, formato de la plantilla el 04/12/2026 · Estado: aprobada en [#370](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/370) por Mariana García, 09/12/2026 · Iteración 1

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios conservan sus ID `CU07-Enn`, que son los criterios de aceptación del issue de CU-07 y las filas de [validacion.md](validacion.md).

Fuentes: [drivers.md](../../docs/drivers.md) (CU-07, RN-05, RN-06, RN-11, EAC-01, EAC-04, EAC-05, PA-03), [vista lógica](../../docs/vistas/01-logica.md), [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-006](../../docs/adr/ADR-006-persistencia.md) y [vision.md](../../docs/vision.md). Los escenarios de esta spec tienen ID propio `CU07-Enn` y son los criterios de aceptación del issue de CU-07.

La pasarela simulada responde según el documento del comprador de prueba, con un archivo de respuestas por pasarela ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)). Los compradores de prueba del script de demostración permiten obtener los tres resultados.

```gherkin
# language: es
# Traza: CU-07, RN-04, RN-05, RN-06, RN-11, EAC-01, EAC-04, EAC-05, PA-03, OB-03, RT-05, ADR-005, ADR-006
Característica: CU-07 Pagar reserva
  Como comprador (que usa la pasarela de pago)
  quiero pagar mi reserva
  para completar la compra con un resultado aprobado, rechazado o pendiente

  # Trazas: RN-06
  Escenario: CU07-E01 Pago aprobado
    Dado una reserva vigente de un comprador de prueba cuya respuesta es "aprobado"
    Cuando paga la reserva
    Entonces el pago queda aprobado con su referencia, la reserva queda confirmada y el monto cobrado es el de la reserva

  # Trazas: RN-06
  Escenario: CU07-E02 Pago rechazado
    Dado una reserva vigente de un comprador cuya respuesta es "rechazado"
    Cuando paga la reserva
    Entonces el pago queda rechazado con su motivo y la reserva sigue vigente

  # Trazas: RN-06
  Escenario: CU07-E03 Reintento tras un rechazo
    Dado una reserva vigente con un pago rechazado
    Cuando el comprador intenta pagar de nuevo dentro del plazo
    Entonces se acepta el nuevo intento y se guarda como un pago nuevo

  # Trazas: RN-06, RN-05
  Escenario: CU07-E04 Pago pendiente
    Dado una reserva vigente de un comprador cuya respuesta es "pendiente"
    Cuando paga la reserva
    Entonces el pago queda pendiente y la reserva sigue vigente con su plazo corriendo

  # Trazas: RN-06, EAC-05
  Escenario: CU07-E05 Nuevo intento con un pago pendiente
    Dado una reserva con un pago pendiente
    Cuando el comprador intenta pagar de nuevo
    Entonces se rechaza con el aviso de que debe esperar la respuesta; no se llama a la pasarela

  # Trazas: RN-05, EAC-04
  Escenario: CU07-E06 Reserva vencida
    Dado una reserva vigente y el reloj controlable activo
    Cuando se adelanta el reloj 10 minutos y se intenta pagar
    Entonces se rechaza porque la reserva venció; no se llama a la pasarela

  # Trazas: RN-05, EAC-04
  Escenario: CU07-E07 Límite del plazo
    Dado una reserva creada en t0
    Cuando se intenta pagar en t0 + 9:59 y en t0 + 10:00
    Entonces a los 9:59 se acepta; a los 10:00 se rechaza (límite propuesto en EAC-04)

  # Trazas: RN-11, EAC-04
  Escenario: CU07-E08 Cierre de la venta
    Dado una reserva creada 5 minutos antes de la hora de inicio del evento
    Cuando se adelanta el reloj hasta la hora de inicio y se intenta pagar
    Entonces se rechaza por venta cerrada aunque la reserva siga dentro de sus 10 minutos; no se llama a la pasarela

  # Trazas: RN-06, EAC-05
  Escenario: CU07-E09 Dos pagos simultáneos
    Dado una reserva vigente sin pagos
    Cuando llegan dos solicitudes de pago al mismo tiempo
    Entonces solo un pago queda activo; la otra solicitud se rechaza

  # Trazas: RN-06
  Escenario: CU07-E10 Reserva ya pagada
    Dado una reserva confirmada por un pago aprobado
    Cuando el comprador intenta pagar de nuevo
    Entonces se rechaza: la reserva ya está pagada

  # Trazas: —
  Escenario: CU07-E11 Reserva inexistente
    Dado un identificador de reserva que no existe
    Cuando el comprador intenta pagar
    Entonces se rechaza con un error de reserva no encontrada

  # Trazas: EAC-01, OB-03, RT-05
  Escenario: CU07-E12 Cambio de pasarela por configuración
    Dado el sistema con `PASARELA_PAGO=simulada_a`
    Cuando se ejecuta CU07-E01, se cambia el `.env` a `simulada_b`, se reinicia y se repite
    Entonces con A la referencia del pago empieza por `A-` y con B por `B-`; el resultado funcional es el mismo y `git diff --name-only HEAD` queda vacío
```

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Comprador |
| Sistema externo | Pasarela de pago (simulada A o B, elegida por `PASARELA_PAGO`) |
| Precondición | Existe una reserva en estado vigente, creada con CU-06, de un evento con la venta abierta |
| Entrada | La reserva que se paga. El monto es el de la reserva, ya calculado en CU-06 con su tarifa |
| Dependencias | CU-06 (la reserva), TEC-02 (configuración de adaptadores), TEC-03 (Reloj) y TEC-04 (persistencia) |

## Reglas de negocio que aplica

| RN | Regla | Cómo se aplica aquí |
|---|---|---|
| RN-05 | La reserva dura 10 minutos aunque el pago esté pendiente | Solo se paga una reserva vigente según la hora del Reloj; el plazo sigue corriendo con un pago pendiente |
| RN-06 | El pago es aprobado, rechazado o pendiente. Rechazado: la reserva sigue vigente y se puede reintentar. Pendiente: no se puede pagar de nuevo la misma reserva hasta la respuesta | Se guarda cada intento con su resultado; un nuevo intento se rechaza si hay un pago activo (iniciado, pendiente o aprobado) |
| RN-11 | Desde la hora de inicio no se aceptan pagos | Se rechaza el pago si la venta del evento está cerrada, aunque la reserva siga vigente |
| RN-04 | Sin contraseña | El comprador no se autentica para pagar |

## Flujo principal y resultados

1. El comprador pide pagar una reserva.
2. El sistema comprueba que la reserva existe, está vigente, el evento tiene la venta abierta y no hay un pago activo. Registra el intento de pago antes de llamar a la pasarela ([ADR-006](../../docs/adr/ADR-006-persistencia.md)).
3. El sistema pide el cobro a la pasarela activa por su puerto.
4. Según el resultado:

| Resultado de la pasarela | Qué hace el sistema | Qué ve el comprador |
|---|---|---|
| **Aprobado** | Guarda el pago aprobado con su referencia y confirma la reserva | Pago aprobado |
| **Rechazado** | Guarda el pago rechazado con su motivo; la reserva sigue vigente | Pago rechazado y que puede intentar de nuevo dentro del plazo |
| **Pendiente** | Guarda el pago pendiente; la reserva sigue vigente y su plazo sigue corriendo | Pago pendiente: debe esperar la respuesta de la pasarela antes de pagar de nuevo |

**Aviso de tarifa general (09/12/2026).** Si el SIA no verificó el tipo de público al reservar, la pantalla de pago lo avisa antes de que el comprador pague: "No se pudo verificar su tipo de público: se aplicó la tarifa general." ([drivers.md](../../docs/drivers.md), EAC-06; [spec de CU-06](../006-reservar-boletas/spec.md), E06 y E07).

**Reserva anulada (09/12/2026, CU-04).** Si la reserva fue anulada porque se canceló el evento, el pago se rechaza con "El evento fue cancelado." (error de evento no disponible, 409), sin llamar a la pasarela ni registrar un pago, y no con el aviso de que la reserva venció ([spec de CU-04](../004-cancelar-evento/spec.md), E03 y D-08).

**Aprobado que llega tarde (08/12/2026, CU-10).** Si al llegar la respuesta "aprobado" la reserva ya venció o fue anulada, o ya es la hora de inicio del evento, CU-07 no confirma la reserva: se la entrega a CU-10 ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md); [spec de CU-10](../010-procesar-confirmacion/spec.md), E19, E20 y E22). Según lo que haga CU-10, el comprador ve:

| Qué hizo CU-10 | Qué ve el comprador |
|---|---|
| Confirmó la reserva (todavía había cupo) | Pago aprobado |
| Reembolsó | "Tu pago se reembolsó", con el motivo |
| El reembolso falló | Que no se pudo confirmar ni reembolsar y que contacte a la pasarela, con la referencia |

La resolución posterior de un pago pendiente (aprobación o rechazo después, incluida la confirmación tardía) es CU-10 y no se construye en esta spec.

## Fuera de alcance

- Resolver un pago pendiente, la confirmación tardía y el reembolso automático: CU-10.
- Consultar el estado de la reserva y del pago: CU-11. En esta spec la pantalla solo informa el resultado del intento.
- Los datos del medio de pago (por ejemplo, tarjeta): con las pasarelas simuladas no se capturan; la respuesta depende del documento del comprador de prueba (decisión: la pantalla de pago no pide datos del medio de pago).
- Diseño visual: no se evalúa.

## Supuestos y preguntas abiertas

| ID | Tema | Decisión provisional |
|---|---|---|
| P-01 | Boletas al aprobar el pago | Emitirlas es CU-08, que la [priorización](../../docs/priorizacion.md) deja para la iteración 2. En la iteración 1 el pago aprobado confirma la reserva, y las boletas se emiten cuando exista CU-08 Decisión: CU-07 no emite boletas en la iteración 1; el pago aprobado confirma la reserva y CU-08 las emite en la iteración 2 (el ajuste del ADR-006 del 06/12/2026, sección "Emisión de boletas en la misma transacción", fija cómo se emiten: dentro de la transacción del pago, solo códigos y filas). **Actualización (08/12/2026):** CU-08 ya está implementado: el pago aprobado confirma la reserva y emite sus boletas, que se envían después ([spec de CU-08](../008-emitir-boletas/spec.md)) |
| P-02 | Error técnico de la pasarela | El enunciado no dice qué hacer si la pasarela no responde o falla. Con las simuladas no ocurre. Decisión: se informa el error al comprador, el pago no queda activo y puede reintentar mientras la reserva esté vigente |
| P-03 | Pago `INICIADO` sin resultado | Un fallo del proceso entre registrar el intento y guardar el resultado deja el pago `INICIADO`. Decisión (03/12/2026, reemplaza la del 02/12): no se vuelve a consultar a la pasarela. Al vencer la reserva, CU-09 libera el cupo, marca el pago `RECHAZADO` ("sin respuesta de la pasarela") y notifica al comprador. Queda como DT-02. La P-02 (error explícito de la pasarela) no cambia |
| P-04 | Estado `INICIADO` | Lo propone el [ADR-006](../../docs/adr/ADR-006-persistencia.md) y fue aceptado el 2026-12-02. Esta spec lo usa |

No quedan marcas `[NECESITA ACLARACIÓN]`.
