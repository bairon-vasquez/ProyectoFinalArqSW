# Acta de planeación de la iteración 2

Registra: Bairon Vásquez (líder) · Equipo LasPalomas · Estado: **aprobada** por el equipo. Completada el 09/12/2026 (E-14, #266).

Fuentes: [priorización](../../priorizacion.md), [matriz de los drivers](../../drivers.md#5-matriz-de-priorización), [capacidad](../../equipo/capacidad-y-sub-issues.md), el tablero y los issues de GitHub (consultados el 04/12/2026), la [retrospectiva de la iteración 1](../iteracion-01/retrospectiva.md), los `tasks.md` y `validacion.md` de [specs/](../../../specs/) y `git log` de `main` en `0cc3d22` (04/12/2026, 20:37). La sección 5 usa además los `tasks.md` de `main` en `997bef8` y los issues consultados el 09/12/2026.

## Verificación del acta

- **El total de horas no supera la capacidad:** **No se cumple.** La capacidad es de 57,6 h y el trabajo de la sección 5 suma 58,75 h: faltan 1,15 h.
- **Cada persona tiene tareas de código:** **Sí** (sección 5).
- **Todas las tareas tienen responsable:** **Sí.** CU-11 y CU-02 tenían responsable sin estar descompuestos en tareas; se descompusieron el 09/12/2026.
- **El total incluye todo el trabajo:** **Sí**, lo conocido al 09/12/2026, incluidos los entregables y las revalidaciones.

## 1. Datos de la reunión

- **Fecha:** 05/12/2026.
- **Asistentes:** Bairon Vásquez, Sergio Velásquez y Mariana García.
- **Iteración:** la 2, del 05/12 al 11/12/2026 (versión v1.0).

## 2. Objetivo

Acordado a partir del enunciado y de la [priorización](../../priorizacion.md): completar la venta de punta a punta con la emisión y el envío de las boletas (CU-08), cubrir el vencimiento, la confirmación tardía y la cancelación (CU-09, CU-10 y CU-04), cerrar lo que quede de la iteración 1 y entregar la v1.0 un día antes de la sustentación. Lo que no se construya queda en el tablero y como deuda técnica en la [arquitectura](../../arquitectura.md#9-riesgos-y-deuda-técnica) (DT-05).

## 3. Capacidad

57,6 h del equipo completo, 19,2 h por persona. Equivale a 27 h disponibles de cada uno, menos 3 h de reuniones y 20 % de imprevistos.

El [cálculo inicial](../../equipo/capacidad-y-sub-issues.md) era de 9,6 h (7 h por persona), pero en la iteración 1 el equipo trabajó [66 h reales](../iteracion-01/retrospectiva.md). Por eso se ajustó el 09/12/2026 a seis veces esa cifra.

Por persona:

- **Bairon Vásquez:** 19,2 h, calculado como (27 h − 3 h) × 0,8.
- **Sergio Velásquez:** 19,2 h, calculado como (27 h − 3 h) × 0,8.
- **Mariana García:** 19,2 h, calculado como (27 h − 3 h) × 0,8.
- **Total:** 57,6 h.

Las 36 h de los casos de uso según la [matriz de los drivers](../../drivers.md#54-orden-del-backlog-según-dependencias) (incluyen especificación, plan, tareas, implementación y validación) caben en esa capacidad. Con las tareas ya detalladas y los entregables, el trabajo sube a 58,75 h (sección 5) y la supera por 1,15 h.

## 4. Ítems seleccionados

### 4.1. Tareas de prioridad B: lo que no quede en `main` al cierre de la iteración 1

**Lista final: vacía.** No queda ninguna tarea de prioridad B por integrar.

Corte, con `main` en `c837ac6` (04/12/2026, 23:39):

- Los cinco `tasks.md` no tienen casillas sin marcar: CU-01 (5 de 5), CU-03 (5 de 5), CU-05 (10 de 10), CU-06 (21 de 21) y CU-07 (23 de 23).
- CU03-E04 ahora cumple (PR #179 y revalidación del PR #181, [validación de CU-03](../../../specs/003-publicar-evento/validacion.md)). El identificador fuera de rango al publicar (O-03) también quedó resuelto.
- Los hallazgos de CU-07 se revisaron (PR #180): H-01 y H-03 están resueltos y H-02 se aceptó ([validación de CU-07](../../../specs/007-pagar-reserva/validacion.md)). El issue #70 está cerrado.
- `requirements.txt` fija `opentelemetry-api==1.46.1`.
- La repetición de eventos al ejecutar dos veces `cargar_datos.py` se corrigió (PR #178). El issue #94 está cerrado.

Asuntos de la iteración 1 que seguían abiertos en ese corte (el 08/12/2026 se revisaron las cinco validaciones, se revalidó el aforo fuera de rango y las horas reales ya están en la retrospectiva):

- **CU03-E06 no validado:** depende de CU-04. El issue #45 sigue abierto.
- **Aforo fuera de rango en CU-01:** el error 500 se corrigió en el código (PR #178), pero la [validación de CU-01](../../../specs/001-registrar-evento/validacion.md) (O-01) no se ha repetido.
- **Publicación simultánea:** varias solicitudes sobre el mismo borrador se responden como aceptadas ([validación de CU-03](../../../specs/003-publicar-evento/validacion.md), O-02).
- *Organizador en los datos de demostración:* resuelto por decisión (TEC-07, #24). El ADR-008 protege la administración con una clave única en el .env, así que no hay organizador que cargar.
- **Validaciones:** las de los cinco casos de uso siguen en estado "pendiente de revisión".
- **Horas reales:** faltan en la retrospectiva (issue #99).

### 4.2. Casos de uso de la iteración 2

Selección aprobada, en el orden de la [priorización](../../priorizacion.md) (DP-02). Las horas son las de la matriz de los drivers y la prioridad es la del tablero. Al planear, ninguno tenía especificación, plan ni tareas.

- **CU-08, Emitir y enviar boletas con QR** (#29): 6 h. Prioridad: hacer ya. Depende de CU-07.
- **CU-09, Vencer reservas sin pago confirmado** (#30): 4 h. Prioridad: atender primero. Depende de CU-06.
- **CU-10, Procesar la confirmación de la pasarela** (#31): 8 h. Prioridad: atender primero. Depende de CU-07 y CU-09.
- **CU-04, Cancelar evento** (#32): 8 h. Prioridad: atender primero. Depende de CU-08 y CU-10.
- **CU-12, Acceder a la parte de administración** (#33): 4 h. Prioridad: si sobra tiempo. Depende de CU-01.
- **CU-11, Consultar el estado de la reserva y del pago** (#34): 3 h. Prioridad: si sobra tiempo. Depende de CU-07.
- **CU-02, Editar evento en borrador** (#35): 3 h. Prioridad: si sobra tiempo. Depende de CU-01. La matriz de los drivers lo deja fuera, aunque el tablero lo tiene en la iteración 2.

En total, 36 h. No se recorta ninguno: CU-11 y CU-02 siguen en la iteración. Si el tiempo no alcanza, el orden de recorte (DP-04) es sacar primero CU-04, luego CU-10 y luego CU-09. Los tres son casos de uso primarios.

## 5. Tareas por persona

Estado al 09/12/2026. Las horas y el avance de cada caso de uso salen de su `tasks.md`; las de las demás tareas, de sus issues.

### Sergio Velásquez: 20 h

- **CU-09**, vencer reservas: 13 tareas, 5,25 h. Las 13 en `main` ([tareas](../../../specs/009-vencer-reservas/tasks.md)).
- **CU-10**, procesar la confirmación: 16 tareas, 11,75 h. Las 16 en `main` ([tareas](../../../specs/010-procesar-confirmacion/tasks.md)).
- **E-07** (#258), vistas de procesos y física y secuencias: 1,5 h.
- **T-07-25** (#265), cerrar el margen de sobreventa de CU-07: 1,5 h.

### Mariana García: 20,75 h

- **CU-04**, cancelar evento: 24 tareas, 12,25 h. Ninguna en `main` todavía ([tareas](../../../specs/004-cancelar-evento/tasks.md)).
- **CU-12**, acceso a la administración: 13 tareas, 4,75 h. Las 13 en `main` ([tareas](../../../specs/012-acceso-administracion/tasks.md)).
- **T-03-06** (#255) y **T-07-24** (#256), revalidaciones: 0,75 h.
- **E-08** (#259), **E-10** (#261), **E-11** (#262) y **E-13** (#264), arquitectura, retrospectiva, tablero y acta de revisión: 3 h.

### Bairon Vásquez: 17 h

- **CU-08**, emitir y enviar boletas: 22 tareas, 9,25 h. Las 22 en `main` ([tareas](../../../specs/008-emitir-boletas/tasks.md)).
- **CU-11**, consultar el estado (#34): 3 h. Sin tareas todavía.
- **CU-02**, editar un borrador (#35): 3 h. Sin tareas todavía. Pasó de Mariana García a Bairon Vásquez el 09/12/2026.
- **E-09** (#260), **E-12** (#263) y **E-14** (#266), README y demo, etiqueta v1.0 y esta acta: 1,75 h.

### Compartida

- **T-03-07** (#257), bloquear el evento al publicar: 1 h, Sergio Velásquez y Mariana García. Solo si sobra tiempo.

### Resumen

- **Sergio Velásquez:** 20 h.
- **Mariana García:** 20,75 h.
- **Bairon Vásquez:** 17 h.
- **Compartida:** 1 h.
- **Total:** 58,75 h. De ellas, 49,25 h son de casos de uso, frente a las 36 h de la matriz.

### Cierre: estimaciones y avance (09/12/2026, E-11)

La lista anterior se conserva como estaba. Cambios hasta `main` en `ea52613`:

- **CU-04:** las 24 tareas en `main` y [validado](../../../specs/004-cancelar-evento/validacion.md).
- **CU-02:** descompuesto en 16 tareas, 4,5 h (antes 3 h). Todas en `main` ([tareas](../../../specs/002-editar-evento/tasks.md)).
- **CU-11:** descompuesto en 14 tareas, 3,75 h (antes 3 h). Todas en `main` ([tareas](../../../specs/011-consultar-estado-reserva/tasks.md)).
- **T-03-07:** resuelta dentro de CU-02 (T-02-06), así que su hora no se suma aparte.
- **T-03-06, T-07-24, T-07-25 y E-08:** en `main`.
- **Total estimado:** 60 h (Sergio Velásquez 20 h, Mariana García 20,75 h, Bairon Vásquez 19,25 h), frente a 57,6 h de capacidad.

Los siete casos de uso de la sección 4.2 quedaron construidos; no se aplicó el orden de recorte. Lo que sigue abierto está en el tablero.

## 6. Riesgos

- **R-01.** **No alcanzar con el tiempo** ([visión](../../vision.md#riesgos)): 58,75 h de trabajo frente a 57,6 h de capacidad. Además, en la iteración 1 las tareas detalladas superaron las horas de la matriz (32,25 h frente a 29 h). *Mitigación:* ejecutar por prioridad y aplicar el orden de recorte.
- **R-07.** **Documentación que no coincide con el código** ([visión](../../vision.md#riesgos)). *Mitigación:* actualizar la arquitectura en esta iteración y registrar la deuda técnica.
- **Nuevo.** **CU-08 cambia el pago ya construido:** la emisión de boletas debe ir en la misma transacción que confirma el pago, con un ajuste del ADR-006 (DT-06). *Mitigación:* decidirlo en el plan de CU-08 antes de implementar.
- **Nuevo.** **Cadena de dependencias:** CU-04 depende de CU-08 y CU-10, y CU-10 de CU-09. Un atraso en los primeros deja sin construir los demás. *Mitigación:* empezar por CU-08 y CU-09.
- **Nuevo.** **Acceso del organizador sin proteger:** si CU-12 no se construye, cualquiera puede registrar y publicar eventos. *Mitigación:* registrarlo como deuda técnica (DP-06).
- **Nuevo.** **Integración concentrada al cierre**, como en la iteración 1. *Mitigación:* integrar durante la semana.

Los riesgos "Nuevo" no tienen ID en [visión](../../vision.md) todavía.

## 7. Acuerdos

Aprobados por el equipo.

1. No queda ninguna tarea de prioridad B por integrar de la iteración 1 (sección 4.1).
2. Los siete casos de uso siguen en la iteración 2, con el orden de recorte de DP-04 si el tiempo no alcanza. *Responsable: Equipo.*
3. Escribir la especificación, el plan y las tareas de cada caso de uso, y volver a estimar CU-08 y CU-09 (DP-03). *Responsable: los autores de cada caso de uso, con Mariana García.*
4. Decidir cómo se corrige CU03-E04 y qué se hace con los hallazgos de CU-07. *Responsable: Mariana García, con Sergio Velásquez.* Hecho: PR #179 a #181.
5. Crear la etiqueta v0.1. *Responsable: Bairon Vásquez.* Hecha el 04/12/2026.
6. Anotar las horas reales e incluir la línea USO_IA en todos los pull requests. *Responsable: cada integrante.*
7. Integrar durante la semana y no solo al cierre. *Responsable: Equipo.*
