# Acta de planeación de la iteración 1

Registra: Bairon Vásquez (líder) · Equipo LasPalomas · Estado: **histórico**. Se conserva como se escribió al planear la iteración 1: lo que dice "propuesta" o "pendiente" no se actualizó aquí. Lo que pasó está en la [retrospectiva](retrospectiva.md) y el [acta de revisión](revision.md).

Fuentes: [priorización](../../priorizacion.md), [backlog](../../equipo/backlog-issues.md) y los `tasks.md` de los cinco casos de uso de la iteración 1 (CU-01, CU-03, CU-05, CU-06 y CU-07, en [specs/](../../../specs/)).

## Verificación del acta

- **El total de horas no supera la capacidad:** **No se cumple.** La capacidad es de 9,6 h y las tareas suman **64 h** (sección 3).
- **Cada persona tiene tareas de código:** **Sí.** Sergio (núcleo), Mariana (persistencia y API) y Bairon (adaptadores y Angular), sección 5.
- **Todas las tareas tienen responsable:** **Sí.** Las 3 tareas (5 h) de la API del comprador quedaron con Mariana García.
- **El total incluye toda la base técnica:** **No.** Los issues TEC-01 a TEC-07 no tienen tareas ni horas estimadas.

## 1. Datos de la reunión

- **Fecha:** Se anota cuando se realice la reunión.
- **Asistentes:** Bairon Vásquez, Sergio Velásquez, Mariana García.
- **Iteración:** la 1, del 28/11 al 04/12/2026 (etiqueta v0.1).

## 2. Objetivo

Propuesto a partir del enunciado: implementar y validar el núcleo y los primeros ítems (evento, cartelera, reserva y pago con las dos pasarelas), y dejar listos para la revisión en clase la demostración, la retrospectiva, el acta de planeación de la iteración 2 y la etiqueta v0.1. En la iteración 1 se acepta además el ADR-001 y se completan las vistas y las secuencias. Objetivo confirmado el 2026-12-02 en esta revisión.

## 3. Capacidad

Cálculo de Mariana García (gerente de planeación; tarea M8): 9,6 h del equipo completo (7 h por persona declaradas, menos 3 h de reuniones y 20 % de imprevistos, ver [capacidad](../../equipo/capacidad-y-sub-issues.md)). La carga propuesta (cerca de 64 h de tareas) la supera: se ejecuta por prioridad (DP-02), con el núcleo, CU-06 y CU-07 primero, y lo que no se termine pasa a la iteración 2.

Por persona:

- **Bairon Vásquez:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Sergio Velásquez:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Mariana García:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Total:** 9,6 h.

Frente a las 64 h de tareas:

- **Realista (9,6 h redondeadas):** 10 h de capacidad, holgura de −54 h. ¿Alcanza? No.
- **Máximo (las 7 h de cada uno solo construyendo):** 21 h de capacidad, holgura de −43 h. ¿Alcanza? No.

## 4. Ítems seleccionados

Selección propuesta: los de la iteración 1 en el orden de [backlog](../../equipo/backlog-issues.md) y de [priorización](../../priorizacion.md) (DP-02). Los issues aún no se crearon en GitHub. Los números se anotan cuando Mariana los cree en el tablero.

- **CU-01, Registrar evento en borrador con sus localidades:** 8 h en tareas y 6 h en los drivers. Issue: pendiente. Ver la [spec de CU-01](../../../specs/001-registrar-evento/).
- **CU-03, Publicar evento:** 5,5 h en tareas y 2 h en los drivers. Issue: pendiente. Ver la [spec de CU-03](../../../specs/003-publicar-evento/).
- **CU-05, Consultar cartelera:** 7,5 h en tareas y 3 h en los drivers. Issue: pendiente. Ver la [spec de CU-05](../../../specs/005-consultar-cartelera/).
- **CU-06, Reservar boletas:** 24 h en tareas y 10 h en los drivers. Issue: pendiente. Ver la [spec de CU-06](../../../specs/006-reservar-boletas/).
- **CU-07, Pagar reserva (dos pasarelas):** 19 h en tareas y 8 h en los drivers. Issue: pendiente. Ver la [spec de CU-07](../../../specs/007-pagar-reserva/).

En total, 64 h de tareas frente a 29 h en los drivers.

Además, los issues técnicos TEC-01 a TEC-07 (estructura, `.env` y raíz de composición, puerto Reloj, persistencia, API, Angular y script de datos) están en la iteración 1 del backlog y todos los casos de uso dependen de ellos. No tienen especificación ni horas estimadas: [drivers](../../drivers.md) los cuenta como una base de 4 h, que [priorización](../../priorizacion.md) (DP-07) considera corta. Decisión: los TEC no llevan carpeta `specs/`, solo tareas.

## 5. Tareas por persona

Todas las tareas son de máximo 4 horas y salen de los `tasks.md`. Las horas son una propuesta de cada autor, que Mariana ajusta.

### Sergio Velásquez: 20,5 h

- **T-01-01** (1,5 h): Dominio `Evento` y `Localidad` y caso de uso `RegistrarEvento`.
- **T-03-01** (1 h): `Evento.publicar(ahora)` y caso de uso `PublicarEvento`.
- **T-05-01** (1,5 h): Caso de uso `ConsultarCartelera`.
- **T-06-01** (2 h): Dominio: `Comprador`, `TipoPublico`, cupo y venta abierta.
- **T-06-02** (3 h): Dominio: `Reserva` con monto y vigencia.
- **T-06-03** (1 h): Puerto `ConsultaSIA` y métodos de repositorio de la reserva.
- **T-06-04** (3 h): Caso de uso `ReservarBoletas`.
- **T-06-10** (3 h): Validar los escenarios de CU-06, con la concurrencia.
- **T-07-01** (1,5 h): Dominio `Pago` y excepciones de pago.
- **T-07-02** (3 h): Caso de uso `PagarReserva`.

### Mariana García: 21,5 h

- **T-01-02** (2 h): Persistencia de evento y localidad.
- **T-01-03** (1,5 h): Endpoint de registro de eventos.
- **T-01-05** (1 h): Validar CU-01.
- **T-03-02** (1 h): Repositorio de publicación y lista de borradores.
- **T-03-03** (1 h): Endpoints de publicación y de borradores.
- **T-03-05** (1 h): Validar CU-03.
- **T-05-02** (2 h): Repositorios: eventos publicados y conteos de cupo.
- **T-05-03** (1 h): Endpoint de cartelera.
- **T-06-05** (4 h): Persistencia de comprador y reserva, con bloqueos.
- **T-06-07** (2 h): Endpoint de reserva.
- **T-07-03** (3 h): Persistencia del pago con el índice único parcial.
- **T-07-06** (2 h): Endpoint de pago.

La API del comprador (T-05-03, T-06-07 y T-07-06) la construye Mariana García (decisión del 2026-12-02).

### Bairon Vásquez: 22 h

- **T-01-04** (2 h): Formulario de registro de eventos en `admin/`.
- **T-03-04** (1,5 h): Pantalla de borradores y publicar en `admin/`.
- **T-05-04** (2 h): Pantalla de cartelera en `comprador/`.
- **T-05-05** (1 h): Validar CU-05.
- **T-06-06** (2 h): Adaptador `SIASimulado`.
- **T-06-08** (3 h): Formulario de reserva en `comprador/`.
- **T-06-09** (1 h): SIA simulado y compradores de prueba en el script de datos.
- **T-07-04** (2 h): Adaptador `PasarelaSimuladaA`.
- **T-07-05** (1,5 h): Adaptador `PasarelaSimuladaB`.
- **T-07-07** (3 h): Pantalla de pago en `comprador/`.
- **T-07-08** (1 h): Compradores de prueba y respuestas de las pasarelas en el script.
- **T-07-09** (2 h): Validar CU-07.

### Resumen

- **Sergio Velásquez:** 20,5 h. Tareas de código: núcleo.
- **Mariana García:** 21,5 h. Tareas de código: persistencia y API.
- **Bairon Vásquez:** 22 h. Tareas de código: adaptadores y Angular.
- **Total:** 64 h.

## 6. Riesgos

- **R-01.** **Capacidad y plazo** ([visión](../../vision.md)): las tareas suman 64 h, más de lo que cabe en los dos escenarios (10 h y 21 h), sin contar los TEC. *Mitigación:* Reestimar, ejecutar por prioridad y aplicar el orden de recorte de DP-04; los ítems recortados quedan en el tablero.
- **R-09.** El ADR-001 puede cambiar tras la clase de arquitectura hexagonal ([visión](../../vision.md)). *Mitigación:* La vista de desarrollo se ajusta si cambia.
- **Nuevo.** **TEC-01 a TEC-07 sin estimar**: todos los casos de uso dependen de ellos. *Mitigación:* Estimarlos antes de cerrar la selección de ítems.
- **Nuevo.** **Carga desbalanceada**: Bairon concentra 22 h, y los TEC de adaptadores, `.env`, Angular y script de datos le corresponden por [roles](../../equipo/roles.md). *Mitigación:* Repartir en M8; su capacidad es de 3,2 h.
- **Nuevo.** **CU-07 sin emitir boletas**: CU-08 está en la iteración 2 y el ADR-006 pide confirmar la reserva y emitir las boletas en la misma transacción. *Mitigación:* Decidir si CU-08 entra en la iteración 1 (pregunta P-01 de la spec de CU-07).

Los riesgos "Nuevo" no tienen ID en [visión](../../vision.md) todavía.

## 7. Acuerdos

Propuestos, por aprobar en la reunión. Este borrador no registra acuerdos tomados, porque no se informaron.

1. Confirmar las horas reales de cada integrante y reestimar las tareas antes de aprobar la selección. *Responsable: Mariana García.*
2. Estimar TEC-01 a TEC-07 y sumarlos a la capacidad. *Responsable: Mariana García.*
3. Aprobar que la API del comprador (T-05-03, T-06-07 y T-07-06) la construya Mariana García. *Responsable: Bairon Vásquez, como líder.*
4. Crear en GitHub Projects un issue por caso de uso y un sub-issue por tarea, con "Closes #" en los pull requests. *Responsable: Mariana García.*
5. Decidir si CU-08 entra en la iteración 1. *Responsable: Equipo.*
6. Aceptar el ADR-001 en esta iteración, después de la clase de arquitectura hexagonal. *Responsable: Sergio Velásquez.*
7. Revisar los `plan.md` de la iteración 1 frente a la arquitectura. *Responsable: Sergio Velásquez.*

## Puntos de esta acta que dependen de datos del equipo

Las decisiones de diseño quedaron resueltas el 2026-12-02 (ver [decisiones del 02/12](../../decisiones-2026-12-02.md)). Quedan solo datos que el equipo debe anotar:

1. Fecha y hora de la reunión.
2. Horas reales de cada integrante, si difieren de las 7 h declaradas.
3. Números de los issues de GitHub, cuando Mariana los cree.
