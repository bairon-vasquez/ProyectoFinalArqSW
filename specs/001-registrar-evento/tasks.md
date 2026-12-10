# Tareas CU-01: Registrar evento en borrador con sus localidades

Autora: Mariana García · Revisa: Bairon Vásquez · Estado: aprobadas en [#178](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/178) por Sergio Velásquez, 04/12/2026

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea es un sub-issue de máximo 4 horas y termina en un commit con su ID.

**ID de tarea:** `T-01-NN`, donde `01` es el número del caso de uso, como define [AGENTS.md](../../AGENTS.md) (sección 4).

**Estimaciones:** ajustadas, como están en el tablero (actualizado el 04/12/2026, E-06). La fila CU-01 de `drivers.md` 5.4 da 6 h con spec, plan, tareas, implementación y validación incluidas.

| ID | Tarea | Responsable propuesto | Estimación | Iteración | Depende de | Escenarios |
|---|---|---|---|---|---|---|
| [x] T-01-01 | Dominio `Evento` y `Localidad` con sus invariantes, excepción de validación y caso de uso `RegistrarEvento` | Sergio Velásquez | 0,75 h | 1 | TEC-01, TEC-03 | CU01-E01, E02, E04 a E08, E10 |
| [x] T-01-02 | Persistencia: modelos, mapeadores, repositorio y migración de evento y localidad, con guardado en una unidad de trabajo | Mariana García | 1 h | 1 | TEC-04, T-01-01 | CU01-E01, E06, E09 |
| [x] T-01-03 | Endpoint de registro, esquemas de entrada y salida, y traducción del error de validación a HTTP | Mariana García | 0,75 h | 1 | TEC-05, T-01-01 | CU01-E01, E04 a E08, E10 |
| [x] T-01-04 | Formulario de registro en `admin/` con localidades dinámicas y cliente de la API | Bairon Vásquez | 1 h | 1 | TEC-06, T-01-03 | CU01-E01, E02, E04 |
| [x] T-01-05 | Validar los escenarios y llenar `validacion.md` | Mariana García | 0,5 h | 1 | T-01-01 a T-01-04, TEC-07 | CU01-E01 a E10 |

**Total: 4 h** (la propuesta inicial era de 8 h), frente a 6 h en `drivers.md`. Por persona: Sergio 0,75 h, Mariana 2,25 h, Bairon 1 h.

Sergio Velásquez hace T-01-01 (núcleo, según `roles.md`); el resto de tareas sigue las áreas de `roles.md` (persistencia y API: Mariana; frontend: Bairon).
