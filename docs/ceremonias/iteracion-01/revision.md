# Acta de revisión de la iteración 1

Registra: Bairon Vásquez (líder) · Equipo LasPalomas · Iteración 1, del 28/11 al 04/12/2026 (etiqueta v0.1) · Estado: **aprobado** por el equipo. Mariana García completó el 08/12/2026 la sección de la demostración y las observaciones. Horas reales agregadas por Mariana García el 05/12/2026.

Fuentes: la [planeación](planeacion.md), la [retrospectiva](retrospectiva.md), los `validacion.md` de [specs/](../../../specs/), el [guion de la demostración](../../demo.md), y `git log` de `main` y los issues de GitHub consultados el 04/12/2026, con `main` en `b0a5476`.

## 1. Datos de la reunión

- **Fecha:** 04/12/2026.
- **Asistentes:** Sergio Velásquez Buitrago, Mariana García Ramírez y Bairon Duvier Vásquez Ceballos.
- **Versión revisada:** etiqueta v0.1, sobre `b0a5476`.

## 2. Qué se entregó

- **Base técnica:** raíz de composición y `.env`, puerto Reloj, persistencia en PostgreSQL, esqueleto de la API y de Angular, y script de datos de demostración.
- **CU-01, Registrar evento:** dominio, caso de uso, persistencia, API y formulario.
- **CU-03, Publicar evento:** dominio, caso de uso, persistencia, API y pantalla de borradores.
- **CU-05, Consultar cartelera:** completo, con su pantalla.
- **CU-06, Reservar boletas:** completo, con descuento por tipo de público y control del último cupo.
- **CU-07, Pagar reserva:** completo, con las dos pasarelas simuladas.
- **Verificación en cada pull request:** la regla de dependencia se revisa automáticamente.

Los cinco `tasks.md` no tienen casillas sin marcar.

## 3. Resultado de las validaciones

De 61 escenarios, 60 cumplen y 1 no está validado. Los cinco documentos siguen en estado "pendiente de revisión".

- [CU-01](../../../specs/001-registrar-evento/validacion.md): los 10 cumplen.
- [CU-03](../../../specs/003-publicar-evento/validacion.md): cumplen 9 de 10, contando la revalidación de CU03-E04. CU03-E06 no está validado porque depende de CU-04. Pasa a la iteración 2.
- [CU-05](../../../specs/005-consultar-cartelera/validacion.md): los 9 cumplen.
- [CU-06](../../../specs/006-reservar-boletas/validacion.md): los 20 cumplen, incluida la concurrencia.
- [CU-07](../../../specs/007-pagar-reserva/validacion.md): los 12 cumplen con las dos pasarelas. En la revisión posterior se resolvieron dos hallazgos de arquitectura y se aceptó el tercero.

## 4. Objetivos de la planeación

- **Núcleo, evento, cartelera, reserva y pago con las dos pasarelas:** cumplido, con CU03-E06 sin validar.
- **ADR-001 aceptado:** cumplido.
- **Vistas y secuencias:** parcial. Faltan las vistas de procesos y física.
- **Demostración:** el [guion](../../demo.md) está escrito y probado. De su presentación en la reunión no quedó registro (sección 4.2).
- **Retrospectiva:** escrita y aprobada. Las horas reales quedaron integradas con el PR #183 y se resumen en la sección 4.1.
- **Acta de planeación de la iteración 2:** escrita, en borrador.
- **Etiqueta v0.1:** cumplido.

### 4.1. Horas reales frente a estimadas

Los tres integrantes trabajaron en el mismo horario, cada uno en tareas distintas: el 03/12 de 5:00 p. m. a 3:00 a. m. (10 h) y el 04/12 de 12:00 m. a cerca de las 12:00 a. m. (cerca de 12 h). Las horas son aproximadas, incluyen pausas cortas sin medir y no se anotaron por tarea. Aparte, cada día hubo una reunión presencial de 1 h para organizarse antes de empezar: 2 h por persona y 6 h de equipo, que no están en la tabla porque las estimadas no incluyen reuniones.

| Integrante | Estimadas | Reales (aprox.) | Diferencia | Capacidad | Diferencia |
|---|---|---|---|---|---|
| Sergio Velásquez | 12,5 h | 22 h | +9,5 h | 3,2 h | +18,8 h |
| Mariana García | 13 h | 22 h | +9 h | 3,2 h | +18,8 h |
| Bairon Vásquez | 14,75 h | 22 h | +7,25 h | 3,2 h | +18,8 h |
| **Equipo** | **40,25 h** | **66 h** | **+25,75 h** | **9,6 h** | **+56,4 h** |

El equipo usó cerca de 1,6 veces las horas estimadas y 6,9 veces la capacidad calculada. Las estimadas y la capacidad salen de [capacidad](../../equipo/capacidad-y-sub-issues.md).

### 4.2. Demostración

El [guion](../../demo.md) muestra el objetivo OB-03: comprar con `PASARELA_PAGO=simulada_a`, cambiar a `simulada_b` editando solo el `.env`, reiniciar y comprar de nuevo, sin tocar código. Se probó el 04/12/2026 en un clon limpio. Durante la reunión no se anotó cómo se presentó ni su resultado, así que esta acta no lo afirma.

## 5. Qué quedó abierto

- **CU-03 y su validación** (#25, #45): falta CU03-E06.
- **Configuración de adaptadores** (TEC-02, #19): la mensajería no tiene adaptador. Llega con CU-08.
- **Datos de demostración** (TEC-07, #24): no se carga un organizador. Depende de una decisión sobre el ADR-008.
- **Retrospectiva** (#99): las horas reales ya están integradas (PR #183); el issue sigue abierto.
- **Publicación simultánea:** varias solicitudes sobre el mismo borrador se responden como aceptadas (observación O-02 de CU-03).
- **Aforo fuera de rango:** el error 500 se corrigió, pero al cierre de la iteración la validación de CU-01 no se había repetido. Se [revalidó el 08/12/2026](../../../specs/001-registrar-evento/validacion.md#revalidación-de-o-01-08122026) y responde 422.

**Aprobado:** CU03-E06 (#25, #45), la configuración de adaptadores (#19) y el organizador de los datos de demostración (#24) pasan a la iteración 2.

## 6. Comentarios de la revisión

No se anotaron comentarios durante la reunión. Estas son observaciones de calidad de Mariana García, escritas el 08/12/2026 a partir de las validaciones y la retrospectiva:

- La venta de punta a punta funciona con las dos pasarelas y 60 de los 61 escenarios cumplen.
- El esfuerzo real (66 h) superó con mucho la capacidad calculada (9,6 h); hay que priorizar la iteración 2 con ese dato.
- Los cinco `validacion.md` quedaron sin revisión al cerrar la iteración; los de CU-01 y CU-03 se revisaron el 08/12/2026.
- La publicación simultánea del mismo borrador sigue abierta (O-02 de CU-03), registrada como deuda DT-09.
- Las horas se anotaron por día y no por tarea, lo que impide ajustar las estimaciones con precisión.

## 7. Acuerdos

Aprobados por el equipo.

1. CU03-E06 (#25, #45), #19 y #24 pasan a la iteración 2 y se mueven en el tablero. *Responsable: Equipo.*
2. Revisar los cinco `validacion.md`. *Responsable: el revisor que indica cada documento.*
3. Anotar las horas reales. *Responsable: cada integrante.* Avance al 05/12: registradas por día (sección 4.1 y [retrospectiva](retrospectiva.md)); las reuniones sumaron 2 h por persona; falta el detalle por tarea.
