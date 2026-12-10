# Spec CU-04: Cancelar evento

Autora: Mariana García · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobada en [#195](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/195) por Bairon Vásquez, 08/12/2026 · Iteración 2 · Issue #32

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios tienen ID `CU04-Enn`.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-04, RN-03, RN-10, EAC-01, EAC-02), [vision.md](../../docs/vision.md) (S-09, S-11), [vista lógica](../../docs/vistas/01-logica.md), [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) (reembolso), [ADR-006](../../docs/adr/ADR-006-persistencia.md), [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md), [arquitectura.md](../../docs/arquitectura.md) (DT-01) y las specs de [CU-03](../003-publicar-evento/spec.md) (CU03-E06), [CU-05](../005-consultar-cartelera/spec.md), [CU-09](../009-vencer-reservas/spec.md) y [CU-10](../010-procesar-confirmacion/spec.md).

```gherkin
# language: es
# Traza: CU-04, RN-02, RN-03, RN-10, EAC-01, EAC-02, PA-08, OB-01, OB-03, RT-02, RT-04, RT-05, ADR-005, ADR-006, ADR-008
# Supuestos: S-06, S-09, S-11
Característica: CU-04 Cancelar evento
  Como organizador
  quiero cancelar un evento publicado
  para proteger al comprador cuando el evento no se hace

  # Datos de los ejemplos: el evento "Concierto de gala", publicado, con la localidad "General"
  # (aforo 100, precio 30000). Ana tiene una reserva confirmada de 2 boletas (pagó 60000), Beto una
  # reserva confirmada de 1 boleta (pagó 30000) y Carla una reserva vigente de 3 boletas sin pago.
  # Los compradores de ejemplo no tienen descuento. Las solicitudes de administración llevan la
  # clave, con la cabecera y el error 401 de la spec de CU-12.

  Escenario: CU04-E01 Cancelar un evento con reservas y boletas pagadas (flujo básico)
    Dado el evento de los datos de ejemplo
    Cuando el organizador lo cancela
    Entonces el evento queda cancelado
    Y la reserva de Carla queda anulada
    Y se reembolsan 60000 sobre la referencia del pago de Ana y 30000 sobre la del pago de Beto
    Y los pagos de Ana y Beto quedan reembolsados y sus boletas reembolsadas
    Y Ana, Beto y Carla reciben un aviso de la cancelación
    Y las reservas de Ana y Beto siguen confirmadas (D-03)
    Y se pide un solo reembolso por cada pago, por su monto total (D-04)
    Y cada aviso nombra el evento, su fecha y que fue cancelado; el de Ana y el de Beto dicen además el monto y la referencia del reembolso (D-05)
    Y cada comprador recibe un solo aviso, aunque tenga varias reservas del evento (D-06)

  Escenario: CU04-E02 El evento cancelado sale de la cartelera (RN-10)
    Dado el evento ya cancelado
    Cuando un comprador consulta la cartelera
    Entonces "Concierto de gala" no aparece

  Escenario: CU04-E03 El evento cancelado no admite reservas ni pagos
    Dado el evento ya cancelado
    Cuando un comprador intenta reservar 1 boleta de "General"
    Entonces se rechaza porque el evento no está disponible
    Cuando Carla intenta pagar su reserva anulada
    Entonces se rechaza sin llamar a la pasarela ni registrar un pago
    Y el error dice "El evento fue cancelado." y no que la reserva venció (D-08)

  Escenario: CU04-E04 Un evento cancelado no se publica (CU03-E06)
    Dado el evento ya cancelado
    Cuando el organizador intenta publicarlo
    Entonces se rechaza con un error que dice que el evento no está en borrador
    Y el evento sigue cancelado

  Escenario: CU04-E05 Cancelar un evento sin reservas ni ventas
    Dado un evento publicado sin ninguna reserva
    Cuando el organizador lo cancela
    Entonces el evento queda cancelado
    Y no se pide ningún reembolso ni se envía ningún aviso

  Escenario: CU04-E06 Cancelar un evento que ya está cancelado
    Dado el evento ya cancelado, con sus reembolsos y avisos hechos
    Cuando el organizador lo cancela otra vez
    Entonces se rechaza con un error que dice por qué
    Y no se pide otro reembolso ni se envía otro aviso

  Escenario: CU04-E07 Cancelar un borrador
    Dado un evento en borrador
    Cuando el organizador intenta cancelarlo
    Entonces se rechaza porque solo se cancela un evento publicado
    Y el evento sigue en borrador

  Escenario: CU04-E08 Evento inexistente
    Dado un identificador de evento que no existe
    Cuando el organizador intenta cancelarlo
    Entonces se rechaza con un error de evento no encontrado
    Y no cambia nada

  Esquema del escenario: CU04-E09 Cancelar sin la clave de administración (ADR-008)
    Dado el evento de los datos de ejemplo
    Cuando se intenta cancelarlo <condición>
    Entonces la API responde 401
    Y el evento sigue publicado, las reservas no cambian y no hay reembolsos ni avisos

    Ejemplos:
      | condición                |
      | sin la clave             |
      | con una clave incorrecta |

  Escenario: CU04-E10 Pago pendiente confirmado después de cancelar (S-11)
    Dado una reserva vigente con un pago pendiente
    Cuando el organizador cancela el evento
    Entonces la reserva queda anulada y el pago sigue pendiente, sin pedir reembolso todavía
    Cuando después la pasarela confirma el pago
    Entonces se reembolsa y se avisa al comprador, sin emitir boletas (CU-10)

  Escenario: CU04-E11 Reserva ya vencida con un pago pendiente
    Dado una reserva vencida con un pago pendiente
    Cuando el organizador cancela el evento y después la pasarela confirma el pago
    Entonces se reembolsa y se avisa, sin emitir boletas (CU-10)
    Y ese comprador también recibió el aviso al cancelarse, que dice que si le cobraron se le reembolsará (D-07)

  Escenario: CU04-E12 La pasarela rechaza un reembolso (DT-01)
    Dado una pasarela de prueba que rechaza el reembolso de Ana y aprueba el de Beto
    Cuando el organizador cancela el evento
    Entonces el evento queda cancelado y la reserva de Carla anulada
    Y el reembolso de Beto se hace
    Y el fallo del de Ana queda registrado y no se reintenta
    Y Ana recibe un aviso para que se contacte directamente con la pasarela de pago
    Y el pago de Ana sigue aprobado y sus boletas emitidas, sin valor porque el evento está cancelado (D-09)
    Y lo mismo ocurre si la pasarela no responde al pedir el reembolso (D-10)

  Escenario: CU04-E13 Falla el envío de un aviso
    Dado una mensajería que falla al enviar
    Cuando el organizador cancela el evento
    Entonces el evento queda cancelado, la reserva anulada y los reembolsos hechos
    Y cada fallo queda registrado, sin reintento, y los demás avisos se intentan (D-11)

  Escenario: CU04-E14 Reserva confirmada sin boletas emitidas
    Dado una reserva confirmada antes de CU-08, con pago aprobado y sin boletas
    Cuando el organizador cancela el evento
    Entonces su pago se reembolsa y el comprador recibe el aviso

  Escenario: CU04-E15 Reservar mientras se cancela
    Dado el evento publicado con cupo
    Cuando a la vez el organizador lo cancela y un comprador reserva 1 boleta
    Entonces al terminar el evento está cancelado y no queda ninguna reserva vigente
    Y la reserva se rechazó o quedó anulada

  Escenario: CU04-E16 El organizador cancela desde la pantalla de administración (RT-06)
    Dado un organizador en la parte de administración, con la clave válida
    Cuando abre la lista de eventos publicados y elige cancelar "Concierto de gala" (D-01)
    Entonces la pantalla le pide confirmar y advierte que no se puede deshacer
    Cuando confirma
    Entonces la pantalla muestra que quedó cancelado, con las reservas anuladas, los reembolsos hechos y fallidos y los avisos fallidos (D-12)

  Escenario: CU04-E17 Reembolsar con otra pasarela por configuración (EAC-01)
    Dado el sistema con PASARELA_PAGO=simulada_a
    Cuando se ejecuta CU04-E01 con pagos hechos en esa pasarela, y se repite en una base nueva con simulada_b
    Entonces el resultado es el mismo
    Y se editan 0 archivos de código

  Escenario: CU04-E18 Avisar con otra mensajería por configuración (EAC-02)
    Dado el sistema con MENSAJERIA=consola
    Cuando se ejecuta CU04-E01, se cambia a "archivo", se reinicia y se repite con otro evento
    Entonces los avisos salen por la consola en el primer caso y quedan en el archivo en el segundo
    Y se editan 0 archivos de código

  Escenario: CU04-E19 Cancelar un evento cuya hora de inicio ya pasó
    Dado un evento publicado cuya hora de inicio ya pasó, con boletas pagadas
    Cuando el organizador lo cancela
    Entonces queda cancelado, con los mismos reembolsos y avisos que en CU04-E01 (D-02)

  Escenario: CU04-E20 La pasarela aprueba después de cancelar un pago que estaba iniciado
    Dado una reserva con un pago iniciado, sin respuesta todavía
    Cuando el organizador cancela el evento y después la pasarela responde "aprobado"
    Entonces la reserva sigue anulada y no se emiten boletas
    Y el pago se reembolsa, se avisa al comprador y no hay un error interno (D-13)

  Escenario: CU04-E21 Un pago iniciado de un evento cancelado nunca recibe respuesta
    Dado una reserva anulada con un pago iniciado sin respuesta
    Cuando el reloj llega al vencimiento de la reserva y corre la tarea periódica
    Entonces el pago queda rechazado con el motivo "sin respuesta de la pasarela"
    Y la reserva sigue anulada y se avisa al comprador como en CU09-E10 (D-14)
```

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Organizador de eventos |
| Sistemas externos | Pasarela de pago (reembolso) y mensajería (avisos) |
| Precondición | Existe un evento publicado y el organizador conoce la clave de administración |
| Entrada | El evento que se cancela y la clave de administración |
| Resultado | Evento cancelado, reservas vigentes anuladas, pagos reembolsados y compradores avisados |
| Dependencias | CU-03, CU-06, CU-07, CU-08 (boletas y mensajería), CU-10 (confirmación después de cancelar) y [CU-12](../012-acceso-administracion/spec.md) (la clave, [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md)) |

"Vigente" se decide con la hora del puerto Reloj: una reserva cuyo plazo ya pasó no está vigente aunque la tarea periódica no la haya marcado (RT-04, [CU-09](../009-vencer-reservas/spec.md)).

## Cómo se prueba

- **Automática:** CU04-E01 a E15 y E19 a E21, contra la API. E12 usa una pasarela de prueba que rechaza el reembolso, porque las simuladas siempre lo aprueban (DT-01), y E13 una mensajería que falla.
- **En la interfaz:** CU04-E16.
- **Por configuración:** CU04-E17 y E18, con `git diff --name-only HEAD` vacío.
- **CU03-E06** queda validado con CU04-E04.

## Fuera de alcance

- Deshacer una cancelación o volver a publicar el evento.
- Cancelar solo una localidad, una reserva o una boleta.
- Resolver la confirmación que llega después de cancelar: la procesa CU-10.
- Construir la verificación de la clave: CU-12.
- Proveedores reales de pago y mensajería (S-06).

## Decisiones propuestas

Resuelven las dudas de la primera versión, redactadas con el agente de IA a pedido de Mariana García. Quedan sujetas a la revisión del pull request.

| ID | Tema | Decisión | Por qué |
|---|---|---|---|
| D-01 | Elegir el evento | La administración lista los eventos publicados, incluidos los ya iniciados | Igual que la lista de borradores de CU-03 (P-01) |
| D-02 | Evento ya iniciado | Se puede cancelar, sin límite de tiempo | RN-10 no pone límite y RN-11 solo cierra reservas y pagos; un evento puede suspenderse a su hora |
| D-03 | Reserva confirmada | Sigue confirmada; cambian el pago y las boletas | La vista lógica solo anula las vigentes; no se agregan transiciones |
| D-04 | Reembolso | Uno por pago, por el monto total | `reembolsar(referencia, monto)` trabaja sobre el pago; cubre cada boleta pagada (ADR-005) y respeta el descuento |
| D-05 | Contenido del aviso | Evento, fecha y cancelación; si hubo reembolso, monto y referencia | El comprador puede comprobar su devolución |
| D-06 | Cantidad de avisos | Uno por comprador | Evita mensajes repetidos |
| D-07 | A quién se avisa | A quien tenga reserva vigente o confirmada, o un pago pendiente o iniciado | RN-10: se avisa a cada comprador afectado |
| D-08 | Pagar una reserva anulada | Error de evento no disponible, "El evento fue cancelado." | Reutiliza `EventoNoDisponible`; hoy diría que la reserva venció |
| D-09 | Reembolso rechazado | El pago sigue aprobado y las boletas emitidas; el aviso es el de DT-01 | No agrega estados: un pago aprobado de un evento cancelado es un reembolso que falta |
| D-10 | Pasarela sin respuesta al reembolsar | Igual que un rechazo | DT-01: se registra y no se reintenta |
| D-11 | Falla un aviso | Se registra y no se reintenta | Igual que CU-08 (D-08) y CU-09 (P-04) |
| D-12 | Resultado para el organizador | Pide confirmar y al final muestra el resumen | La cancelación no se deshace y los fallos hay que atenderlos a mano |
| D-13 | Aprobado después de cancelar un pago iniciado | Se reembolsa y se avisa | Es la misma regla de S-11 |
| D-14 | Pago iniciado que nunca responde | CU-09 aplica DT-02 también a las reservas anuladas | Ningún pago queda iniciado para siempre |

## Límites que se aceptan

Quedan registrados como DT-08 en [arquitectura.md](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica):

- Si el backend se detiene a mitad de la cancelación, los reembolsos y avisos que faltan no se completan solos y cancelar de nuevo se rechaza.
- El reembolso se pide a la pasarela configurada en ese momento. Si cambió después del cobro, no se garantiza el mismo medio de pago (RN-10).

## Cambios que esto exige en otros casos de uso

No se hacen en este pull request:

- **CU-07:** antes de guardar un "aprobado" debe comprobar si la reserva fue anulada (D-13). Hoy confirmarla produce un error interno. Es el mismo punto que la P-05 de CU-09.
- **CU-07:** distinguir la reserva anulada de la vencida (D-08).
- **CU-09:** incluir los pagos iniciados de reservas anuladas (D-14).

## Pendiente para el `plan.md`

- El [ADR-006](../../docs/adr/ADR-006-persistencia.md) fija el orden de bloqueos comprador → localidad → reserva → pago, sin el evento. La P-04 de [CU-03](../003-publicar-evento/spec.md) decidió agregar el evento a ese orden y el ADR todavía no lo recoge. CU04-E15 lo necesita.
