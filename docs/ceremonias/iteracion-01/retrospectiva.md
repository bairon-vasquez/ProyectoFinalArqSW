# Retrospectiva de la iteración 1

Registra: Mariana García (planeación y calidad) · Equipo LasPalomas · Iteración 1, del 28/11 al 04/12/2026 · Actualizada el 05/12/2026 · Estado: **aprobado** por el equipo.

Fuentes: `git log` de `main` en `b0a5476` (etiqueta `v0.1`), los pull requests integrados, los `validacion.md`, el tablero (consultado al cierre del 04/12/2026), la [planeación](planeacion.md) y las horas reales que declaró el equipo. El uso de IA está en [USO_IA.md](../../USO_IA.md).

## 1. Qué se entregó

| Bloque | Tareas integradas en `main` | Horas estimadas integradas |
|---|---|---|
| Base técnica (T-00) | 10 de 10 | 4,5 h de 4,5 h |
| CU-01 Registrar evento | 5 de 5 | 4 h de 4 h |
| CU-03 Publicar evento | 5 de 5 | 2,75 h de 2,75 h |
| CU-05 Consultar cartelera | 10 de 10 | 3,75 h de 3,75 h |
| CU-06 Reservar boletas | 21 de 21 | 12 h de 12 h |
| CU-07 Pagar reserva | 23 de 23 | 9,75 h de 9,75 h |
| Verificación en cada PR (T-08) | 1 de 1 | 1 h de 1 h |
| Entregables (E) | 5 de 6 | 2 h de 2,5 h |
| **Total** | **80 de 81** | **39,75 h de 40,25 h** |

E-05 se cuenta como pendiente: su primera versión entró con #169, pero el issue #99 sigue abierto. T-03-05 está integrada, pero en el tablero sigue "En Revisión" porque CU03-E06 no está validado (#45).

| Validación | Resultado registrado | Pendiente |
|---|---|---|
| [CU-01](../../../specs/001-registrar-evento/validacion.md) | Los 10 escenarios cumplen | El error 500 con un aforo fuera de rango (O-01) se corrigió en #178 y no se ha repetido en la validación |
| [CU-03](../../../specs/003-publicar-evento/validacion.md) | 9 cumplen, tras revalidar E04; 1 no validado (E06) | E06 depende de CU-04; publicación simultánea (O-02) |
| [CU-05](../../../specs/005-consultar-cartelera/validacion.md) | Los 9 escenarios cumplen | Ningún incumplimiento de arquitectura |
| [CU-06](../../../specs/006-reservar-boletas/validacion.md) | Los 20 escenarios cumplen, incluida la concurrencia (10 solicitudes × 5 repeticiones) | |
| [CU-07](../../../specs/007-pagar-reserva/validacion.md) | Los 12 escenarios cumplen con las dos pasarelas; H-01 y H-03 resueltos y H-02 aceptado (#180) | |

En total, 60 de 61 escenarios cumplen y 1 no está validado. Los cinco documentos siguen en estado "pendiente de revisión".

| Objetivo de la planeación | Estado en `main` |
|---|---|
| Núcleo, cartelera, reserva y pago con las dos pasarelas | Integrados y validados (tabla anterior) |
| Evento: registrar y publicar | Hecho, con endpoints y pantallas de administración (#171, #173, #174) |
| ADR-001 aceptado | Hecho (#77) |
| Vistas y secuencias | Secuencias de CU-06 y CU-07 actualizadas (#161); `docs/vistas/` no tiene las vistas de procesos ni física |
| Retrospectiva | Este documento |
| Demostración y README desde cero (E-04) | Hecho (#172, [guion de la demo](../../demo.md)) |
| Acta de planeación de la iteración 2 (E-03) | Integrada (#177, #182), todavía en [borrador](../iteracion-02/planeacion.md) |
| Etiqueta v0.1 | Creada |

## 2. Qué salió bien

- Los cinco casos de uso de la iteración quedaron construidos y con validación registrada con evidencia fechada.
- La regla de dependencia se revisa sola en cada pull request (T-08-01, #135).
- La pasarela se cambia editando el `.env`, sin cambios en el código (CU07-E12).
- El último cupo no se vende dos veces con solicitudes simultáneas (CU06-E13) y no se crean dos pagos activos (CU07-E09).
- Los fallos que encontraron las validaciones se corrigieron y se volvieron a probar en CU-03 y CU-07 (#178 a #181).
- El README se probó desde cero y `requirements.txt` fija `opentelemetry-api`.
- El trabajo entró por pull requests, repartido entre los tres integrantes.

## 3. Qué no salió bien

- El esfuerzo real (cerca de 66 h) superó las 40,25 h estimadas y la capacidad de 9,6 h (sección 4).
- La carga superó la capacidad desde la planeación: 64 h de tareas de casos de uso frente a 9,6 h. Aun con las estimaciones ajustadas (40,25 h en total) es varias veces la capacidad.
- El trabajo se concentró en dos días: de los 68 pull requests integrados, 55 entraron el 04/12 (hora de Colombia).
- Cambios en paralelo sobre `arranque.py` y `aplicacion.py` produjeron conflictos al integrar (#159 y #162).
- Las validaciones encontraron fallos al final: CU03-E04, errores 500 con números fuera de rango y los hallazgos de CU-07.
- Quedan abiertos CU03-E06, la publicación simultánea y el organizador en los datos de demostración (TEC-07, #24).
- En el uso de IA, de los 68 pull requests integrados, 34 traen la línea USO_IA y ninguna dice qué corrigió la persona.
- Las horas no se anotaron por tarea: solo se conocen por bloques de trabajo (sección 4).

## 4. Horas estimadas frente a reales

**Horas reales declaradas por el equipo.** Los tres trabajaron en el mismo horario, cada uno en tareas distintas, así que las horas del equipo son la suma de las tres personas. Son aproximadas: incluyen pausas cortas que no se midieron y el segundo día terminó cerca de la medianoche. No hay medición por tarea. Toda la iteración es una sola semana y el trabajo declarado es el de dos días.

| Día | Horario | Por persona | Equipo (3 personas) |
|---|---|---|---|
| 03/12 | 5:00 p. m. a 3:00 a. m. | 10 h | 30 h |
| 04/12 | 12:00 m. a cerca de las 12:00 a. m. | cerca de 12 h | cerca de 36 h |
| **Total** | | **cerca de 22 h** | **cerca de 66 h** |

**Reuniones:** una hora presencial cada día, para organizarse antes de empezar y fuera de los horarios de la tabla: 2 h por persona y 6 h de equipo. Sumadas al trabajo en tareas son cerca de 24 h por persona y 72 h de equipo. La comparación usa solo las horas de tareas, porque las estimadas no incluyen reuniones.

**Comparación.** Las estimadas son las [horas ajustadas](../../equipo/capacidad-y-sub-issues.md) que tiene el tablero. La capacidad se calcula como (7 h disponibles − 3 h de reuniones) × 0,8. La diferencia es horas reales menos la otra cifra.

| Integrante | Estimadas | De tareas integradas | Reales (aprox.) | Diferencia con las estimadas | Capacidad | Diferencia con la capacidad |
|---|---|---|---|---|---|---|
| Sergio Velásquez | 12,5 h | 12,5 h | 22 h | +9,5 h | 3,2 h | +18,8 h |
| Mariana García | 13 h | 12,5 h | 22 h | +9 h | 3,2 h | +18,8 h |
| Bairon Vásquez | 14,75 h | 14,75 h | 22 h | +7,25 h | 3,2 h | +18,8 h |
| **Equipo** | **40,25 h** | **39,75 h** | **66 h** | **+25,75 h** | **9,6 h** | **+56,4 h** |

- El equipo usó cerca de 1,6 veces las horas estimadas. Frente a las 39,75 h de tareas integradas, la diferencia es de +26,25 h.
- Trabajó cerca de 6,9 veces la capacidad calculada y cerca de 3,1 veces las 7 h disponibles que declaró cada persona, sin contar las reuniones. Las reuniones sumaron 2 h por persona, frente a las 3 h semanales que descuenta la capacidad.
- Como no hay horas por tarea, no se puede saber en cuáles estuvo la diferencia.

## 5. Aprendizajes

Los tres hallazgos de la validación de CU-03:

| Hallazgo | Qué pasó | Estado al cierre | Aprendizaje |
|---|---|---|---|
| CU03-E04 no cumplía | El dominio dejaba cambiar las localidades de un evento publicado, aunque el plan daba la protección por hecha | Corregido en #178 y #179; revalidado en #181: cumple. `evento.estado` sigue siendo asignable desde el código | Probar en el dominio las protecciones que el plan da por hechas, incluida la reasignación |
| Doble publicación simultánea (O-02) | Con 10 solicitudes sobre el mismo borrador, en 4 de 5 repeticiones 5 respondieron 200 y 5 respondieron 409; en la otra, 1 y 9. El estado final es `publicado` | **Abierto.** No se volvió a probar; la lectura para publicar no bloquea el evento. Corregirlo toca el orden de bloqueos del ADR-006 | Decidir la concurrencia en el plan de toda operación que cambie un estado |
| Error 500 con un identificador enorme (O-03) | `POST /eventos/99999999999/publicacion` respondía 500 | Corregido en #178; revalidado en #181: responde 422 | Limitar en el contrato los números al rango de la base y probar los extremos |

## 6. Lo que pasa a la iteración 2

**Aprobado por el equipo.** No quedan tareas de la iteración 1 por construir. Siguen abiertos:

- CU03-E06, que se valida cuando exista CU-04 (#45).
- La publicación simultánea (CU-03 O-02).
- El organizador en los datos de demostración (TEC-07, #24).
- Repetir en la validación de CU-01 el aforo fuera de rango (O-01).
- La revisión de los cinco `validacion.md`.
- Las vistas de procesos y física.

Los casos de uso de la iteración 2 están en su [acta de planeación](../iteracion-02/planeacion.md).

## 7. Acciones

Aprobadas por el equipo.

1. Anotar las horas reales por tarea y persona, en cada pull request o en el tablero. *Responsable: cada integrante.*
2. Completar en la línea USO_IA lo que corrigió la persona. *Responsable: cada autor.*
3. Integrar durante la semana y no solo al cierre. *Responsable: Equipo.*
4. Validar cada caso de uso apenas se integre, para corregir antes del cierre. *Responsable: Mariana García.*
5. Decidir cómo se corrige la publicación simultánea. *Responsable: Sergio Velásquez, con Mariana García.*
6. Revisar los cinco `validacion.md`. *Responsable: Equipo.*
