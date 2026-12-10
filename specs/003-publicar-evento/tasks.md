# Tareas CU-03: Publicar evento

Autora: Mariana García · Revisa: Bairon Vásquez · Estado: aprobadas en [#178](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/178) por Sergio Velásquez, 04/12/2026

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea es un sub-issue de máximo 4 horas y termina en un commit con su ID.

**ID de tarea:** `T-03-NN`, donde `03` es el número del caso de uso, como define [AGENTS.md](../../AGENTS.md) (sección 4).

**Estimaciones:** ajustadas, como están en el tablero (actualizado el 04/12/2026, E-06). La fila CU-03 de `drivers.md` 5.4 da 2 h con spec, plan, tareas, implementación y validación incluidas.

| ID | Tarea | Responsable propuesto | Estimación | Iteración | Depende de | Escenarios |
|---|---|---|---|---|---|---|
| [x] T-03-01 | `Evento.publicar(ahora)` con sus comprobaciones, las excepciones de dominio y el caso de uso `PublicarEvento` (publicar y listar borradores) | Sergio Velásquez | 0,5 h | 1 | TEC-01, TEC-03, T-01-01 | CU03-E01, E04 a E07, E09, E10 |
| [x] T-03-02 | Repositorio: obtener un evento por identificador, guardar su estado y listar los borradores | Mariana García | 0,5 h | 1 | TEC-04, T-01-02, T-03-01 | CU03-E01, E08, E09 |
| [x] T-03-03 | Endpoints de publicación y de la lista de borradores, esquemas y traducción de errores a HTTP | Mariana García | 0,5 h | 1 | TEC-05, T-03-01 | CU03-E01, E05 a E07, E09, E10 |
| [x] T-03-04 | Pantalla de borradores con la acción de publicar en `admin/` y cliente de la API | Bairon Vásquez | 0,75 h | 1 | TEC-06, T-01-04, T-03-03 | CU03-E01, E05, E09 |
| [x] T-03-05 | Validar los escenarios y llenar `validacion.md` | Mariana García | 0,5 h | 1 | T-03-01 a T-03-04, TEC-07; CU-05 y CU-06 para E02 y E03 | CU03-E01 a E10 |

**Total: 2,75 h** (la propuesta inicial era de 5,5 h), frente a 2 h en `drivers.md`. Por persona: Sergio 0,5 h, Mariana 1,5 h, Bairon 0,75 h.

Sergio Velásquez hace T-03-01 (núcleo, según `roles.md`); el resto de tareas sigue las áreas de `roles.md` (persistencia y API: Mariana; frontend: Bairon).
