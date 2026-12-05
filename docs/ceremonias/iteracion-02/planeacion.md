# Acta de planeación de la iteración 2

Registra: Bairon Vásquez (líder) · Equipo LasPalomas · Estado: **borrador**. La reunión no se ha realizado: los datos que faltan están marcados "por completar al cierre" y las decisiones son propuestas hasta que el equipo las apruebe.

Fuentes: [priorización](../../priorizacion.md), [matriz de los drivers](../../drivers.md#5-matriz-de-priorización), [capacidad](../../equipo/capacidad-y-sub-issues.md), el tablero y los issues de GitHub (consultados el 04/12/2026), la [retrospectiva de la iteración 1](../iteracion-01/retrospectiva.md), los `tasks.md` y `validacion.md` de [specs/](../../../specs/) y `git log` de `main` en `0cc3d22` (04/12/2026, 20:37).

## Verificación del acta

- **El total de horas no supera la capacidad:** **No se cumple.** La capacidad es de 9,6 h y los casos de uso de la iteración 2 suman **36 h** (sección 3).
- **Cada persona tiene tareas de código:** **Por completar al cierre.** Cada persona tiene casos de uso asignados (sección 5), pero todavía no están descompuestos en tareas.
- **Todas las tareas tienen responsable:** **Por completar al cierre.** Los siete casos de uso tienen responsable en sus issues; sus tareas no existen todavía.
- **El total incluye todo el trabajo:** **No.** Las 36 h no incluyen lo que quede pendiente de la iteración 1 (sección 4), que no está estimado en conjunto.

## 1. Datos de la reunión

- **Fecha:** por completar al cierre.
- **Asistentes:** por completar al cierre.
- **Iteración:** la 2, del 05/12 al 11/12/2026 (versión v1.0).

## 2. Objetivo

Propuesto a partir del enunciado y de la [priorización](../../priorizacion.md): completar la venta de punta a punta con la emisión y el envío de las boletas (CU-08), cubrir el vencimiento, la confirmación tardía y la cancelación (CU-09, CU-10 y CU-04), cerrar lo que quede de la iteración 1 y entregar la v1.0 un día antes de la sustentación. Lo que no se construya queda en el tablero y como deuda técnica en la [arquitectura](../../arquitectura.md#9-riesgos-y-deuda-técnica) (DT-05).

## 3. Capacidad

Se toma la misma de la iteración 1: 9,6 h del equipo completo (7 h por persona, menos 3 h de reuniones y 20 % de imprevistos, ver [capacidad](../../equipo/capacidad-y-sub-issues.md)). Las horas que cada integrante declare para esta iteración están por completar al cierre.

Por persona:

- **Bairon Vásquez:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Sergio Velásquez:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Mariana García:** 3,2 h, calculado como (7 h − 3 h) × 0,8.
- **Total:** 9,6 h.

Frente a las 36 h de los casos de uso, según la [matriz de los drivers](../../drivers.md#54-orden-del-backlog-según-dependencias) (incluyen especificación, plan, tareas, implementación y validación):

- **Realista (9,6 h redondeadas):** 10 h de capacidad, holgura de −26 h. ¿Alcanza? No.
- **Máximo (las 7 h de cada uno solo construyendo):** 21 h de capacidad, holgura de −15 h. ¿Alcanza? No.

## 4. Ítems seleccionados

### 4.1. Tareas de prioridad B: lo que no quede en `main` al cierre de la iteración 1

**Lista final: por completar al cierre.**

Corte provisional, con `main` en `0cc3d22`:

- Todas las tareas de los cinco `tasks.md` tienen su commit en `main`: CU-01 (5 de 5), CU-03 (5 de 5), CU-05 (10 de 10), CU-06 (21 de 21) y CU-07 (23 de 23). Esto incluye T-07-23.
- También la base técnica (T-00, 10 de 10), la verificación en cada pull request (T-08-01) y los entregables E-02, E-04, E-05 y E-06. E-01 está cerrado (#95) y E-03 es esta acta.
- Las seis tareas que la [retrospectiva](../iteracion-01/retrospectiva.md) proponía pasar a la iteración 2 (T-01-04, T-01-05 y T-03-02 a T-03-05) se integraron después de su corte.

Asuntos abiertos de la iteración 1 en ese corte, para revisar al cierre:

- **Etiqueta v0.1:** el repositorio no tiene etiquetas.
- **CU03-E04 no cumple:** el dominio no protege las localidades de un evento publicado ([validación de CU-03](../../../specs/003-publicar-evento/validacion.md), O-01). El issue #45 sigue abierto.
- **CU03-E06 no validado:** depende de CU-04.
- **Otras observaciones de CU-03:** publicaciones simultáneas que responden varias veces como aceptadas (O-02) y un error 500 con un identificador fuera de rango (O-03).
- **Observación de CU-01:** error 500 con un aforo fuera de rango ([validación de CU-01](../../../specs/001-registrar-evento/validacion.md), O-01).
- **Hallazgos de CU-07** ([validación](../../../specs/007-pagar-reserva/validacion.md)): no se ve el registro de la pasarela activa (H-01) y agregar una pasarela toca más de una línea (H-02). H-03 se registró antes de integrar el formulario de reserva y falta volver a validarlo. El issue #70 sigue abierto.
- **Validaciones:** las de los cinco casos de uso siguen en estado "pendiente de revisión".
- **Datos de demostración:** `cargar_datos.py` repite los eventos si se ejecuta dos veces (issue #94) y no carga un organizador ni eventos en borrador (TEC-07, #24).
- **Dependencias:** `requirements.txt` no fija `opentelemetry-api`; con la versión 1.46.0 la API respondía 500.
- **Retrospectiva:** faltan las horas reales (issue #99).
- **Trazabilidad:** T-01-01 y T-03-01 están integradas pero sin marcar en sus `tasks.md`. Siguen abiertos los issues de CU-01, CU-03, CU-05, CU-06 y CU-07 y los de TEC-01 a TEC-08.

### 4.2. Casos de uso de la iteración 2

Selección propuesta, en el orden de la [priorización](../../priorizacion.md) (DP-02). Las horas son las de la matriz de los drivers y la prioridad es la del tablero. Ninguno tiene todavía especificación, plan ni tareas.

- **CU-08, Emitir y enviar boletas con QR** (#29): 6 h. Prioridad: hacer ya. Depende de CU-07.
- **CU-09, Vencer reservas sin pago confirmado** (#30): 4 h. Prioridad: atender primero. Depende de CU-06.
- **CU-10, Procesar la confirmación de la pasarela** (#31): 8 h. Prioridad: atender primero. Depende de CU-07 y CU-09.
- **CU-04, Cancelar evento** (#32): 8 h. Prioridad: atender primero. Depende de CU-08 y CU-10.
- **CU-12, Acceder a la parte de administración** (#33): 4 h. Prioridad: si sobra tiempo. Depende de CU-01.
- **CU-11, Consultar el estado de la reserva y del pago** (#34): 3 h. Prioridad: si sobra tiempo. Depende de CU-07.
- **CU-02, Editar evento en borrador** (#35): 3 h. Prioridad: si sobra tiempo. Depende de CU-01. La matriz de los drivers lo deja fuera, aunque el tablero lo tiene en la iteración 2.

En total, 36 h. Si no alcanza, el orden de recorte propuesto (DP-04) es sacar primero CU-04, luego CU-10 y luego CU-09. Los tres son casos de uso primarios.

## 5. Tareas por persona

Las tareas están por completar al cierre: no hay `tasks.md` de estos casos de uso. El reparto es el de los responsables de cada issue.

### Sergio Velásquez: 12 h

- **CU-09** (4 h): Vencer reservas sin pago confirmado.
- **CU-10** (8 h): Procesar la confirmación de la pasarela.

### Mariana García: 15 h

- **CU-04** (8 h): Cancelar evento.
- **CU-12** (4 h): Acceder a la parte de administración.
- **CU-02** (3 h): Editar evento en borrador.

### Bairon Vásquez: 9 h

- **CU-08** (6 h): Emitir y enviar boletas con QR.
- **CU-11** (3 h): Consultar el estado de la reserva y del pago.

### Resumen

- **Sergio Velásquez:** 12 h.
- **Mariana García:** 15 h.
- **Bairon Vásquez:** 9 h.
- **Total:** 36 h, sin los asuntos abiertos de la iteración 1.

## 6. Riesgos

- **R-01.** **No alcanzar con el tiempo** ([visión](../../vision.md#riesgos)): 36 h frente a 9,6 h. Además, en la iteración 1 las tareas detalladas superaron las horas de la matriz (32,25 h frente a 29 h). *Mitigación:* ejecutar por prioridad y aplicar el orden de recorte.
- **R-07.** **Documentación que no coincide con el código** ([visión](../../vision.md#riesgos)). *Mitigación:* actualizar la arquitectura en esta iteración y registrar la deuda técnica.
- **Nuevo.** **CU-08 cambia el pago ya construido:** la emisión de boletas debe ir en la misma transacción que confirma el pago, con un ajuste del ADR-006 (DT-06). *Mitigación:* decidirlo en el plan de CU-08 antes de implementar.
- **Nuevo.** **Cadena de dependencias:** CU-04 depende de CU-08 y CU-10, y CU-10 de CU-09. Un atraso en los primeros deja sin construir los demás. *Mitigación:* empezar por CU-08 y CU-09.
- **Nuevo.** **Acceso del organizador sin proteger:** si CU-12 no se construye, cualquiera puede registrar y publicar eventos. *Mitigación:* registrarlo como deuda técnica (DP-06).
- **Nuevo.** **Integración concentrada al cierre**, como en la iteración 1. *Mitigación:* integrar durante la semana.

Los riesgos "Nuevo" no tienen ID en [visión](../../vision.md) todavía.

## 7. Acuerdos

Propuestos, por aprobar en la reunión. Este borrador no registra acuerdos tomados.

1. Completar la lista de tareas de prioridad B con lo que no quede en `main` al cierre y asignarle horas. *Responsable: Mariana García.*
2. Confirmar las horas disponibles de cada integrante y decidir qué casos de uso se recortan. *Responsable: Equipo.*
3. Escribir la especificación, el plan y las tareas de cada caso de uso seleccionado, y volver a estimar CU-08 y CU-09 (DP-03). *Responsable: los autores de cada caso de uso, con Mariana García.*
4. Decidir cómo se corrige CU03-E04 y qué se hace con los hallazgos de CU-07. *Responsable: Mariana García, con Sergio Velásquez.*
5. Crear la etiqueta v0.1. *Responsable: por completar al cierre.*
6. Anotar las horas reales e incluir la línea USO_IA en todos los pull requests. *Responsable: cada integrante.*
7. Integrar durante la semana y no solo al cierre. *Responsable: Equipo.*

## Puntos de esta acta por completar al cierre

1. Fecha, hora y asistentes de la reunión.
2. Lista final de tareas de prioridad B, con lo que no haya quedado en `main`.
3. Horas disponibles de cada integrante.
4. Casos de uso confirmados o recortados.
5. Tareas de cada caso de uso, con responsable y estimación.
6. Responsable de la etiqueta v0.1.
