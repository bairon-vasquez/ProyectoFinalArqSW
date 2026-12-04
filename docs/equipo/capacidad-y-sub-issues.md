# Capacidad y sub-issues de la iteración 1

Autora: Mariana García (gerente de planeación; tarea M8) · Equipo LasPalomas · Fecha: 27/11/2026 · Estado: borrador para revisión

Fuentes: los `tasks.md` de [CU-01](../../specs/001-registrar-evento/tasks.md), [CU-03](../../specs/003-publicar-evento/tasks.md), [CU-05](../../specs/005-consultar-cartelera/tasks.md), [CU-06](../../specs/006-reservar-boletas/tasks.md) y [CU-07](../../specs/007-pagar-reserva/tasks.md); [drivers](../drivers.md) (sección 5.4) y [priorización](../priorizacion.md) (DP-01, DP-04, DP-07). Las estimaciones son las propuestas por cada autor; este documento no las cambia.

## 1. Capacidad

El equipo declaró **7 h disponibles por persona** esta semana (21 h en total). Fórmula: (horas disponibles − 3 h de reuniones) × (1 − 20 % de imprevistos). Los imprevistos se calculan sobre lo que queda después de las reuniones.

- Bairon Vásquez: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Sergio Velásquez: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Mariana García: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Equipo: 21 h disponibles, menos 9 h de reuniones = 12 h; menos 2,4 h de imprevistos = 9,6 h.

Decisión del 2026-12-02: se descuentan 3 h de reunión por semana (una reunión semanal de 2 h y 1 h de seguimiento). Quedó así en las [normas](normas.md).

Se comparan dos escenarios para el equipo completo, por iteración: **10 h** (la capacidad realista, 9,6 h redondeadas) y **21 h** (el máximo, si las 7 h de cada uno se dedicaran solo a construir). Con las horas de las tareas, en 10 h cabe CU-01 (8 h) y en 21 h caben CU-01, CU-03 y CU-05 (21 h justas). En ninguno caben además CU-06 y CU-07, y falta sumar los TEC.

## 2. Sub-issues

Todos pertenecen a la iteración 1. **Ninguna tarea supera 4 h**, así que no hubo que dividir ninguna. T-06-05 está justo en el máximo; si se quiere margen, se propone dividirla en dos de 2 h (modelos y migración; repositorios con bloqueo y conteos), **marcada para revisión** de Sergio y Mariana.

Las tres tareas de la API del comprador (T-05-03, T-06-07 y T-07-06) no tenían responsable en los `tasks.md`, porque los roles solo asignaban la API de administración. El 2026-12-02 se decidió que la construye Mariana García.

### CU-01

- **T-01-01** (1,5 h, Sergio Velásquez): Dominio `Evento` y `Localidad`, excepción de validación y caso de uso `RegistrarEvento`.
- **T-01-02** (2 h, Mariana García): Persistencia de evento y localidad, con migración y unidad de trabajo.
- **T-01-03** (1,5 h, Mariana García): Endpoint de registro, esquemas y traducción de errores a HTTP.
- **T-01-04** (2 h, Bairon Vásquez): Formulario de registro en `admin/` con localidades dinámicas.
- **T-01-05** (1 h, Mariana García): Validar los escenarios de CU-01.

### CU-03

- **T-03-01** (1 h, Sergio Velásquez): `Evento.publicar(ahora)`, excepciones y caso de uso `PublicarEvento`.
- **T-03-02** (1 h, Mariana García): Repositorio: obtener, guardar estado y listar borradores.
- **T-03-03** (1 h, Mariana García): Endpoints de publicación y de borradores, y errores a HTTP.
- **T-03-04** (1,5 h, Bairon Vásquez): Pantalla de borradores con la acción de publicar en `admin/`.
- **T-03-05** (1 h, Mariana García): Validar los escenarios de CU-03.

### CU-05

- **T-05-01** (1,5 h, Sergio Velásquez): Caso de uso `ConsultarCartelera` con las reglas del dominio.
- **T-05-02** (2 h, Mariana García): Repositorios: eventos publicados y conteo de boletas por localidad.
- **T-05-03** (1 h, Mariana García): Endpoint de cartelera y esquemas de respuesta.
- **T-05-04** (2 h, Bairon Vásquez): Pantalla de cartelera en `comprador/`.
- **T-05-05** (1 h, Bairon Vásquez): Validar los escenarios de CU-05.

### CU-06

- **T-06-01** (2 h, Sergio Velásquez): Dominio: `Comprador`, `TipoPublico`, cupo disponible y venta abierta.
- **T-06-02** (3 h, Sergio Velásquez): Dominio: `Reserva` con cantidad, vencimiento, descuento y monto.
- **T-06-03** (1 h, Sergio Velásquez): Puerto `ConsultaSIA` y métodos de repositorio de la reserva.
- **T-06-04** (3 h, Sergio Velásquez): Caso de uso `ReservarBoletas` con bloqueos, máximo de 4 y cupo.
- **T-06-05** (4 h, Mariana García): Persistencia de comprador y reserva, con bloqueo y conteos.
- **T-06-06** (2 h, Bairon Vásquez): Adaptador `SIASimulado`.
- **T-06-07** (2 h, Mariana García): Endpoint de reserva y errores a HTTP.
- **T-06-08** (3 h, Bairon Vásquez): Formulario de reserva en `comprador/`.
- **T-06-09** (1 h, Bairon Vásquez): Archivo del SIA simulado y compradores de prueba.
- **T-06-10** (3 h, Sergio Velásquez): Validar los escenarios de CU-06, incluida la concurrencia.

### CU-07

- **T-07-01** (1,5 h, Sergio Velásquez): Dominio: `Pago`, sus estados y `esta_activo()`.
- **T-07-02** (3 h, Sergio Velásquez): Caso de uso `PagarReserva` con dos transacciones.
- **T-07-03** (3 h, Mariana García): Persistencia del pago con el índice único parcial.
- **T-07-04** (2 h, Bairon Vásquez): Adaptador `PasarelaSimuladaA`.
- **T-07-05** (1,5 h, Bairon Vásquez): Adaptador `PasarelaSimuladaB`.
- **T-07-06** (2 h, Mariana García): Endpoint de pago y errores a HTTP.
- **T-07-07** (3 h, Bairon Vásquez): Pantalla de pago en `comprador/`.
- **T-07-08** (1 h, Bairon Vásquez): Compradores de prueba y respuestas de A y B en el script de datos.
- **T-07-09** (2 h, Bairon Vásquez): Validar los escenarios de CU-07.

### TEC-08 (#75)

- **T-08-01** (#79, 2 h, Bairon Vásquez): Verificación automática de la regla de dependencia con GitHub Actions.

**35 sub-issues, 66 h.** Por caso de uso: CU-01 8 h, CU-03 5,5 h, CU-05 7,5 h, CU-06 24 h y CU-07 19 h. A eso se suman las 2 h de TEC-08.

Los siete issues técnicos TEC-01 a TEC-07 no tienen `tasks.md` y **no están incluidos**: [drivers](../drivers.md) los agrupa en una base de 4 h que DP-07 considera corta. Con esas 4 h, la carga sube a 70 h.

## 3. Carga frente a la capacidad

- **Sergio Velásquez:** carga de 20,5 h frente a 3,2 h de capacidad (−17,3 h, 6,4 veces la capacidad).
- **Bairon Vásquez:** carga de 24 h (incluye 2 h de T-08-01) frente a 3,2 h de capacidad (−20,8 h, 7,5 veces la capacidad).
- **Mariana García (incluye 5 h de API del comprador):** carga de 21,5 h frente a 3,2 h de capacidad (−18,3 h, 6,7 veces la capacidad).
- **Equipo:** carga de 66 h frente a 9,6 h de capacidad (−56,4 h, 6,9 veces la capacidad).

**La carga supera la capacidad en las tres personas y en el total.**

## 4. Qué ítem sale

Con las reglas dadas (nunca el núcleo, CU-06 ni CU-07), **no hay recorte que sea suficiente**:

- CU-06 y CU-07 suman 43 h, 4,5 veces la capacidad del equipo (9,6 h). Con esas dos intocables, ya se supera.
- CU-01, CU-03 y CU-05 son los únicos ítems que podrían salir, y por el orden del backlog saldría primero CU-05, luego CU-03 y luego CU-01. Pero CU-06 depende de CU-05, CU-05 de CU-03 y CU-03 de CU-01 ([drivers](../drivers.md), sección 5.4). Quitarlos deja sin evento publicado ni cartelera a CU-06 y CU-07.
- Aun quitando CU-01, CU-03 y CU-05 completos (21 h), quedan 43 h contra 9,6 h.
- Ni siquiera CU-01 solo cabe por persona: Mariana tiene 4,5 h en CU-01 y su capacidad es 3,2 h.

Por eso **no propongo sacar ningún ítem**: el problema es la capacidad, no el alcance. Las opciones son:

- **A. Dedicar las 7 h de cada uno a construir** (escenario de 21 h). Las reuniones y los imprevistos quedarían por fuera de esas horas. *Efecto:* no alcanza: 21 h frente a 64 h. Solo entran CU-01, CU-03 y CU-05, sin margen.
- **B. Horas necesarias con 3 h de reuniones.** Cada persona necesita disponibles: carga ÷ 0,8 + 3 h. *Efecto:* Sergio 28,6 h, Bairon 30,5 h y Mariana 29,9 h.
- **C. Mantener 7 h por persona.** *Efecto:* la iteración 1 no puede entregar el flujo completo. Hay que llevarlo al docente: es la pregunta 2 de [priorización](../priorizacion.md), sobre aceptar casos de uso sin construir y registrarlos como deuda técnica.
- **D. Reducir las estimaciones.** *Efecto:* los autores suman 64 h frente a las 29 h de CU-01, 03, 05, 06 y 07 en [drivers](../drivers.md) (6 + 2 + 3 + 10 + 8). Aun llevándolas a las de [drivers](../drivers.md), 29 h siguen siendo 3 veces la capacidad.

## 5. Decisiones y pendientes

- **Decidido:** se mantienen las 7 h por persona; si alguien declara otras, se cambia el dato de la sección 1 y se recalcula.
- **Decidido:** se descuentan 3 h de reuniones (sección 1).
- **Pendiente:** estimar los siete issues técnicos (TEC-01 a TEC-07).
