# Spec CU-05: Consultar cartelera

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 27/11/2026, formato de la plantilla el 04/12/2026 · Estado: aprobada en [#101](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/101) por Sergio Velásquez, 04/12/2026 · Iteración 1

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios conservan sus ID `CU05-Enn`, que son los criterios de aceptación del issue de CU-05 y las filas de [validacion.md](validacion.md).

Fuentes: [drivers.md](../../docs/drivers.md) (CU-05, RN-02, RN-03), [vista lógica](../../docs/vistas/01-logica.md) y [vision.md](../../docs/vision.md). Los ID (RN, EAC, S, OB) son los de esos documentos. Los escenarios de esta spec tienen ID propio `CU05-Enn` y son los criterios de aceptación del issue de CU-05.

```gherkin
# language: es
# Traza: CU-05, RN-01, RN-02, RN-03, RN-04, RN-05, RN-10, RN-11, EAC-04, RT-04
Característica: CU-05 Consultar cartelera
  Como comprador
  quiero consultar la cartelera
  para elegir un evento publicado y no cancelado y ver el cupo disponible de cada localidad antes de reservar (CU-06)

  # Trazas: RN-01, RN-02
  Escenario: CU05-E01 Eventos publicados en la cartelera
    Dado hay dos eventos publicados con sus localidades
    Cuando el comprador abre la cartelera
    Entonces ve los dos eventos con nombre, fecha, hora de inicio y lugar, y de cada localidad su nombre, precio en COP y cupo disponible

  # Trazas: RN-02
  Escenario: CU05-E02 Un borrador no aparece
    Dado hay un evento en borrador
    Cuando el comprador abre la cartelera
    Entonces el evento no aparece

  # Trazas: RN-10
  Escenario: CU05-E03 Un evento cancelado no aparece
    Dado un evento publicado fue cancelado
    Cuando el comprador abre la cartelera
    Entonces el evento no aparece

  # Trazas: RN-03
  Escenario: CU05-E04 El cupo descuenta pagadas y reservas vigentes
    Dado una localidad con aforo 10, 3 boletas pagadas y 2 en reservas vigentes
    Cuando el comprador abre la cartelera
    Entonces el cupo de esa localidad es 5

  # Trazas: RN-05, EAC-04
  Escenario: CU05-E05 El vencimiento libera el cupo
    Dado una reserva vigente de 2 boletas en una localidad con aforo 10 (cupo mostrado: 8) y el reloj controlable activo
    Cuando se adelanta el reloj 10 minutos y se abre la cartelera
    Entonces el cupo de esa localidad es 10

  # Trazas: RN-03
  Escenario: CU05-E06 Localidad agotada
    Dado una localidad cuyo cupo disponible es 0
    Cuando el comprador abre la cartelera
    Entonces se muestra cupo 0, nunca un valor negativo

  # Trazas: RN-02
  Escenario: CU05-E07 Cartelera vacía
    Dado no hay eventos publicados
    Cuando el comprador abre la cartelera
    Entonces ve un mensaje de que no hay eventos disponibles

  # Trazas: RN-11
  Escenario: CU05-E08 Evento ya iniciado
    Dado un evento publicado cuya hora de inicio ya pasó según el Reloj
    Cuando el comprador abre la cartelera
    Entonces el evento no aparece

  # Trazas: RN-04
  Escenario: CU05-E09 Consulta sin identificarse
    Dado el comprador no ha dado documento, correo ni celular
    Cuando abre la cartelera
    Entonces la ve completa
```

## Actor y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Comprador (estudiante, egresado o público general) |
| Identificación | Ninguna: el comprador consulta sin contraseña y sin dar su documento (RN-04) |
| Precondición | Ninguna. Si no hay eventos publicados, la cartelera está vacía |
| Dependencias | CU-03 (los eventos se publican) y el puerto Reloj |

## Reglas de negocio que aplica

| RN | Regla | Cómo se aplica aquí |
|---|---|---|
| RN-02 | Solo un evento publicado aparece en la cartelera | Los eventos en borrador no se muestran |
| RN-10 | Un evento cancelado sale de la cartelera | Los eventos cancelados no se muestran |
| RN-03 | Cupo disponible = aforo − boletas pagadas − boletas en reservas vigentes | Se muestra el cupo de cada localidad, calculado con esa fórmula |
| RN-05 | Una reserva vence a los 10 minutos y libera el cupo | Una reserva vencida no cuenta en el cupo; su vigencia se decide con la hora del puerto Reloj (RT-04) |
| RN-11 | Desde la hora de inicio no se aceptan reservas | Un evento cuya hora de inicio ya pasó no se muestra (decidido, ver P-01) |

## Qué muestra la cartelera

Por cada evento: nombre, fecha, hora de inicio y lugar (RN-01). Por cada localidad del evento: nombre, precio en pesos colombianos y cupo disponible (entero, nunca negativo).

La consulta es de solo lectura: no reserva, no bloquea cupo y no cambia ningún dato. El cupo mostrado es informativo; la reserva (CU-06) vuelve a comprobarlo al apartar las boletas.

## Fuera de alcance

- Reservar o pagar: CU-06 y CU-07.
- Filtros, búsqueda y paginación: el enunciado no los pide.
- Detalle de un evento en pantalla aparte: la lista ya muestra todo lo que el enunciado define para el evento y sus localidades.
- Diseño visual: no se evalúa.

## Supuestos y preguntas abiertas

| ID | Tema | Decisión provisional |
|---|---|---|
| P-01 | Evento cuya hora de inicio ya pasó | **Decisión (02/12/2026, confirmada el 03/12/2026):** desaparece de la cartelera, como dice la [vista lógica](../../docs/vistas/01-logica.md) ("estado PUBLICADO y venta abierta"). El enunciado solo dice que desde esa hora no se aceptan reservas ni pagos |
| P-02 | Orden de la lista | Propuesta: por fecha y hora de inicio, el más próximo primero. El enunciado no define orden. Confirmado. |

No quedan marcas `[NECESITA ACLARACIÓN]`.
