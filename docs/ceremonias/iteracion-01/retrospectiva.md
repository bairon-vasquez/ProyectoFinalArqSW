# Retrospectiva de la iteración 1

Registra: Mariana García (planeación y calidad) · Equipo LasPalomas · Iteración 1, del 28/11 al 04/12/2026 · Estado: **borrador**, por revisar en equipo.

Fuentes: `git log` de `main` en `ebb5e17`, los pull requests integrados, los `validacion.md`, el tablero (consultado el 04/12/2026) y la [planeación](planeacion.md). Solo se registra lo que se puede comprobar allí. El uso de IA está en [USO_IA.md](../../USO_IA.md).

## 1. Qué se entregó

| Bloque | Tareas integradas en `main` | Horas estimadas integradas |
|---|---|---|
| Base técnica (T-00) | 10 de 10 | 4,5 h de 4,5 h |
| CU-01 Registrar evento | 3 de 5 | 2,5 h de 4 h |
| CU-03 Publicar evento | 1 de 5 | 0,5 h de 2,75 h |
| CU-05 Consultar cartelera | 10 de 10 | 3,75 h de 3,75 h |
| CU-06 Reservar boletas | 21 de 21 | 12 h de 12 h |
| CU-07 Pagar reserva | 23 de 23 | 9,75 h de 9,75 h |
| Verificación en cada PR (T-08) | 1 de 1 | 1 h de 1 h |
| Entregables (E) | 2 de 6 | 0,75 h de 2,5 h |

E-05 y E-06 se cuentan como pendientes hasta que se integre el pull request que las trae.

| Validación | Resultado registrado | Estado del documento |
|---|---|---|
| [CU-05](../../../specs/005-consultar-cartelera/validacion.md) | Los 9 escenarios cumplen; sin incumplimientos de arquitectura; 4 observaciones | Pendiente de revisión |
| [CU-06](../../../specs/006-reservar-boletas/validacion.md) | Los 20 escenarios cumplen, incluida la concurrencia (10 solicitudes × 5 repeticiones) | Pendiente de revisión |
| [CU-07](../../../specs/007-pagar-reserva/validacion.md) | Los 12 escenarios cumplen con las dos pasarelas; no cumplen dos puntos de arquitectura (H-01 a H-03) | Pendiente de revisión; el issue #70 sigue abierto |
| [CU-01](../../../specs/001-registrar-evento/validacion.md) y [CU-03](../../../specs/003-publicar-evento/validacion.md) | Sin validar | Todas las filas en "Pendiente" |

| Objetivo de la planeación | Estado en `main` |
|---|---|
| Núcleo, cartelera, reserva y pago con las dos pasarelas | Integrados y validados (tabla anterior) |
| Evento: registrar y publicar | Parcial: `POST /eventos` y el caso de uso de publicar; sin pantalla de administración ni endpoint de publicación |
| ADR-001 aceptado | Hecho (#77) |
| Vistas y secuencias | Secuencias de CU-06 y CU-07 actualizadas (#161); `docs/vistas/` no tiene las vistas de procesos ni física |
| Retrospectiva | Este documento |
| Demostración y README desde cero (E-04) | Pendiente |
| Acta de planeación de la iteración 2 (E-03) | Pendiente |
| Etiqueta v0.1 | Pendiente: el repositorio no tiene etiquetas |

## 2. Qué salió bien

- Los 41 escenarios de CU-05, CU-06 y CU-07 quedaron registrados como cumplidos, con evidencia fechada.
- La regla de dependencia se revisa sola en cada pull request (T-08-01, #135) y las tres validaciones la registran como cumplida.
- La pasarela se cambia editando el `.env`, sin cambios en el código (CU07-E12).
- El último cupo no se vende dos veces con solicitudes simultáneas (CU06-E13) y no se crean dos pagos activos (CU07-E09).
- El trabajo entró por pull requests, repartido entre los tres integrantes.

## 3. Qué no salió bien

- La carga superó la capacidad desde la planeación: 64 h de tareas de casos de uso frente a 9,6 h. Aun con las estimaciones ajustadas (40,25 h en total) es varias veces la capacidad.
- La integración se concentró al final: de los 54 pull requests integrados, 41 entraron el 04/12 o el 05/12 (fechas UTC).
- CU-01 y CU-03 quedaron incompletos, así que un organizador no puede publicar un evento desde el sistema; los datos publicados salen del script de demostración (observación O-03 de CU-05).
- Cambios en paralelo sobre `arranque.py` y `aplicacion.py` produjeron conflictos al integrar (#159 y #162).
- El README no permite instalar ni arrancar desde cero.
- `requirements.txt` no fija `opentelemetry-api`; con la versión 1.46.0 la API respondía 500.
- `cargar_datos.py` repite los eventos si se ejecuta dos veces: T-00-10 está integrada, pero el issue #94 sigue abierto.
- La arquitectura de CU-07 tiene hallazgos abiertos: el registro de la pasarela activa no se ve al arrancar (H-01) y agregar una pasarela toca más de una línea (H-02). H-03 (resumen en la pantalla de pago) se registró antes de integrar el formulario de reserva (#165) y falta volver a validarlo.
- No se registraron horas reales. En el uso de IA, 16 PR con tareas no traen la línea y las 21 líneas que hay no dicen qué corrigió la persona.

## 4. Horas estimadas frente a reales

Las estimadas son las ajustadas que tiene el tablero. **Las horas reales no están registradas** en el repositorio ni en el tablero; cada integrante debe anotarlas. Hasta entonces la comparación que pide el issue #99 no está completa.

| Integrante | Estimadas | De tareas integradas | De tareas pendientes | Reales | Capacidad |
|---|---|---|---|---|---|
| Sergio Velásquez | 12,5 h | 12,5 h | 0 h | no registradas | 3,2 h |
| Mariana García | 13 h | 10 h | 3 h | no registradas | 3,2 h |
| Bairon Vásquez | 14,75 h | 12,25 h | 2,5 h | no registradas | 3,2 h |
| **Equipo** | **40,25 h** | **34,75 h** | **5,5 h** | no registradas | **9,6 h** |

## 5. Lo que pasa a la iteración 2

**Propuesta, por confirmar el equipo.** En el tablero estas tareas siguen en la iteración 1; no se movieron.

| Tarea | Qué es | Responsable | Estimación |
|---|---|---|---|
| T-01-04 (#39) | Crear el formulario de registro en `admin/` con localidades dinámicas y cliente de la API | Bairon Vásquez | 1 h |
| T-01-05 (#40) | Validar los escenarios y llenar `validacion.md` | Mariana García | 0,5 h |
| T-03-02 (#42) | Implementar el repositorio: obtener un evento por identificador, guardar su estado y listar los borradores | Mariana García | 0,5 h |
| T-03-03 (#43) | Crear los endpoints de publicación y de la lista de borradores, esquemas y traducción de errores a HTTP | Mariana García | 0,5 h |
| T-03-04 (#44) | Crear la pantalla de borradores con la acción de publicar en `admin/` y cliente de la API | Bairon Vásquez | 0,75 h |
| T-03-05 (#45) | Validar los escenarios y llenar `validacion.md` | Mariana García | 0,5 h |
| **Total** | | | **3,75 h** |

También quedan abiertos E-03 y E-04, la revisión de los tres `validacion.md` y la etiqueta v0.1. CU-02, CU-04 y CU-08 a CU-12 ya estaban planeados para la iteración 2.

## 6. Acciones propuestas

Por aprobar en equipo.

1. Anotar las horas reales en cada pull request o en el tablero. *Responsable: cada integrante.*
2. Incluir la línea USO_IA, con lo que corrigió la persona, en todas las descripciones de PR. *Responsable: cada autor.*
3. Integrar durante la semana y no solo al cierre. *Responsable: Equipo.*
4. Fijar `opentelemetry-api` en `requirements.txt` y completar el README (E-04). *Responsable: Bairon Vásquez.*
5. Revisar los tres `validacion.md` y decidir los hallazgos H-01 a H-03. *Responsable: Mariana García, con Sergio Velásquez.*
