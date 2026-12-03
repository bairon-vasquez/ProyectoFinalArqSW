# Acta de planeación de la iteración 1

Equipo LasPalomas · Registra: Bairon Vásquez (líder) · Asistimos: Bairon Vásquez, Sergio Velásquez y Mariana García

Iteración 1: del 28/11 al 04/12/2026 (etiqueta v0.1)

Partimos de la [priorización](../../priorizacion.md), el [backlog](../../equipo/backlog-issues.md) y los `tasks.md` de [specs/](../../../specs/).

## 1. Objetivo

Implementar y validar el núcleo y los primeros ítems: registrar y publicar eventos, consultar la cartelera, reservar y pagar con las dos pasarelas. Para la revisión en clase queremos tener la demostración, la retrospectiva, el acta de planeación de la iteración 2 y la etiqueta v0.1. En esta iteración también aceptamos el ADR-001 y completamos las vistas y las secuencias.

## 2. Capacidad

Cada uno declaró 7 horas para la iteración. Descontamos 3 horas de reuniones y dejamos un 20 % para imprevistos: (7 − 3) × 0,8.

| Integrante | Capacidad | Horas en tareas |
|---|---|---|
| Bairon Vásquez | 3,2 h | 22 h |
| Sergio Velásquez | 3,2 h | 20,5 h |
| Mariana García | 3,2 h | 21,5 h |
| **Total** | **9,6 h** | **64 h** |

Sabemos que las tareas no caben: ni usando las 7 horas completas de cada uno solo en construir (21 h) alcanzaríamos las 64 h, y todavía falta estimar los ítems técnicos. Por eso trabajamos por prioridad, empezando por el núcleo, CU-06 y CU-07, y lo que no terminemos pasa a la iteración 2. El detalle está en [capacidad y sub-issues](../../equipo/capacidad-y-sub-issues.md).

## 3. Ítems seleccionados

Los issues están en el tablero del proyecto en GitHub Projects.

| Ítem | Nombre | Issue | Horas en tareas | Horas en drivers | Especificación |
|---|---|---|---|---|---|
| CU-01 | Registrar evento en borrador con sus localidades | #23 | 8 h | 6 h | [spec](../../../specs/001-registrar-evento/) |
| CU-03 | Publicar evento | #25 | 5,5 h | 2 h | [spec](../../../specs/003-publicar-evento/) |
| CU-05 | Consultar cartelera | #26 | 7,5 h | 3 h | [spec](../../../specs/005-consultar-cartelera/) |
| CU-06 | Reservar boletas | #51 | 24 h | 10 h | [spec](../../../specs/006-reservar-boletas/) |
| CU-07 | Pagar reserva (dos pasarelas) | #28 | 19 h | 8 h | [spec](../../../specs/007-pagar-reserva/) |
| **Total** | | | **64 h** | **29 h** | |

También entran los ítems técnicos TEC-01 a TEC-07 (estructura, `.env` y raíz de composición, puerto Reloj, persistencia, API, Angular y datos de demostración), porque todos los casos de uso dependen de ellos. En el tablero son TEC-01 (#3), TEC-02 (#19), TEC-03 (#20), TEC-04 (#21), TEC-05 (#27), TEC-06 (#22) y TEC-07 (#24). No llevan carpeta `specs/`, solo tareas. En [drivers](../../drivers.md) aparecen como una base de 4 h que creemos corta, así que nos queda pendiente estimarlos.

## 4. Tareas por persona

Ninguna tarea pasa de 4 horas.

### Sergio Velásquez (núcleo): 20,5 h

| Tarea | Descripción | Horas |
|---|---|---|
| T-01-01 | Dominio `Evento` y `Localidad` y caso de uso `RegistrarEvento` | 1,5 |
| T-03-01 | `Evento.publicar()` y caso de uso `PublicarEvento` | 1 |
| T-05-01 | Caso de uso `ConsultarCartelera` | 1,5 |
| T-06-01 | Dominio: `Comprador`, `TipoPublico`, cupo y venta abierta | 2 |
| T-06-02 | Dominio: `Reserva` con monto y vigencia | 3 |
| T-06-03 | Puerto `ConsultaSIA` y métodos de repositorio de la reserva | 1 |
| T-06-04 | Caso de uso `ReservarBoletas` | 3 |
| T-06-10 | Validación de CU-06, con la concurrencia | 3 |
| T-07-01 | Dominio `Pago` y excepciones de pago | 1,5 |
| T-07-02 | Caso de uso `PagarReserva` | 3 |

### Mariana García (persistencia y API): 21,5 h

| Tarea | Descripción | Horas |
|---|---|---|
| T-01-02 | Persistencia de evento y localidad | 2 |
| T-01-03 | Endpoint de registro de eventos | 1,5 |
| T-01-05 | Validación de CU-01 | 1 |
| T-03-02 | Repositorio de publicación y lista de borradores | 1 |
| T-03-03 | Endpoints de publicación y de borradores | 1 |
| T-03-05 | Validación de CU-03 | 1 |
| T-05-02 | Repositorios de cartelera y conteo de cupo | 2 |
| T-05-03 | Endpoint de cartelera | 1 |
| T-06-05 | Persistencia de comprador y reserva, con bloqueos | 4 |
| T-06-07 | Endpoint de reserva | 2 |
| T-07-03 | Persistencia del pago con el índice único parcial | 3 |
| T-07-06 | Endpoint de pago | 2 |

### Bairon Vásquez (adaptadores y Angular): 22 h

| Tarea | Descripción | Horas |
|---|---|---|
| T-01-04 | Formulario de registro de eventos en `admin/` | 2 |
| T-03-04 | Pantalla de borradores y publicación en `admin/` | 1,5 |
| T-05-04 | Pantalla de cartelera en `comprador/` | 2 |
| T-05-05 | Validación de CU-05 | 1 |
| T-06-06 | Adaptador `SIASimulado` | 2 |
| T-06-08 | Formulario de reserva en `comprador/` | 3 |
| T-06-09 | SIA simulado y compradores de prueba en el script de datos | 1 |
| T-07-04 | Adaptador `PasarelaSimuladaA` | 2 |
| T-07-05 | Adaptador `PasarelaSimuladaB` | 1,5 |
| T-07-07 | Pantalla de pago en `comprador/` | 3 |
| T-07-08 | Compradores de prueba y respuestas de las pasarelas en el script | 1 |
| T-07-09 | Validación de CU-07 | 2 |

## 5. Riesgos

| Riesgo | Qué vamos a hacer |
|---|---|
| **R-01, capacidad y plazo:** 64 h de tareas contra 9,6 h de capacidad, sin contar los TEC | Reestimar, trabajar por prioridad y recortar en el orden CU-04, CU-10 y CU-09 si hace falta. Lo recortado se queda en el tablero |
| **R-09:** el ADR-001 puede cambiar después de la clase de arquitectura hexagonal | Ajustar la vista de desarrollo si cambia |
| Los TEC no están estimados y todo depende de ellos | Estimarlos y sumarlos a la carga |
| Bairon tiene la carga más alta y además los TEC de adaptadores, `.env`, Angular y datos | Revisar el reparto en el seguimiento |
| CU-07 queda sin emitir boletas mientras no exista CU-08 | Dejar el pago aprobado confirmando la reserva y construir la emisión con CU-08 en la iteración 2 |

## 6. Acuerdos

| Acuerdo | Responsable |
|---|---|
| Mariana construye la API del comprador (T-05-03, T-06-07 y T-07-06) | Mariana García |
| Estimar TEC-01 a TEC-07 | Mariana García |
| Mantener el tablero al día y registrar las tareas como sub-issues | Mariana García |
| Cada cambio entra por pull request con `Closes #` y lo revisa alguien distinto del autor | Todos |
| Aceptar el ADR-001 después de la clase de arquitectura hexagonal | Sergio Velásquez |
| Firmar la revisión de los `plan.md` | Sergio Velásquez; el de CU-06, Mariana García |
| Seguimiento diario en GitHub Discussions | Todos |
