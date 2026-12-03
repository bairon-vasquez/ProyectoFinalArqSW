# Lista de tareas: semana 0 e iteración 1

Equipo LasPalomas · Corte: miércoles 02/12/2026 · Cierre de la iteración 1: viernes 04/12/2026 (etiqueta v0.1)

**Origen de cada exigencia:** **[E]** enunciado · **[Eq]** acuerdo del equipo (normas, roles, estándares) · **[P]** propuesta de esta lista, el equipo la aprueba o la cambia.

El estado sale de los archivos del repositorio y de la API pública de GitHub consultada el 02/12. El tablero de GitHub Projects no se pudo ver porque requiere iniciar sesión.

**Marcas:** `[x]` hecho · `[ ]` falta · **(parcial)** existe pero está incompleto.

---

## 0. Urgente: hoy miércoles 02/12

- [] **Subir el trabajo sin commit** (hay más de 40 archivos, incluidos `prompts/` y `.gitignore`) mediante pull requests. Ver sección 5. Responsable: cada autor; Bairon coordina. [Eq]
- [x] **Activar GitHub Discussions**: Settings → General → Features. Bairon. [Eq]
- [ ] **Crear los issues y el tablero** (sección 3). Mariana. [E]
- [ ] **Reunión de revisión intermedia, 7:00 a 8:00 pm** (sección 4.3). [Eq]

---

## 1. Semana 0 (20/11 al 27/11): lo que ya debía estar hecho

### 1.1 Equipo y repositorio

| Estado | Entregable | Responsable | Qué falta | Origen |
|---|---|---|---|---|
| [x] | Repositorio único en GitHub con `README.md` | Bairon | | [E] |
| [ ] (parcial) | `docs/equipo/normas.md` | Bairon | La columna **Firma** está vacía | [E] |
| [ ] | Tablero en GitHub Projects | Mariana | No hay issues; el tablero no se pudo verificar | [E] |
| [ ] (parcial) | `.gitignore` | Bairon | Existe, falta el commit. Excluye `.env` | [P] |

### 1.2 Arquitectura

| Estado | Entregable | Responsable | Qué falta | Origen |
|---|---|---|---|---|
| [x] | `docs/vision.md` (2 a 3 páginas) | Bairon redacta, Sergio custodia | | [E] |
| [x] | `docs/drivers.md` | Sergio | | [E] |
| [x] | ADR-001 en estado **propuesto** | Sergio | | [E] |
| [ ] (parcial) | ADR-002 a ADR-007 | Autores | Revisión de ADR-002, 004, 006 y 007 registrada en un pull request | [E] [Eq] |
| [x] | Vista lógica y vista de desarrollo | Sergio | | [E] |
| [x] | `AGENTS.md` en la raíz | Sergio | Tiene cambios sin commit | [E] |
| [ ] (parcial) | `prompts/` en la raíz | Sergio | Falta el commit. Verificar que son los de la plantilla SDD del curso | [E] |
| [x] | `docs/arquitectura.md` (versión inicial) y `docs/contexto.md` | Sergio | Se actualiza en la iteración 2 | [E] |

### 1.3 Planeación

| Estado | Entregable | Responsable | Qué falta | Origen |
|---|---|---|---|---|
| [x] | Backlog priorizado con la matriz (`drivers.md`, `priorizacion.md`) | Bairon, Mariana, Sergio | | [E] |
| [ ] | Un issue por cada caso de uso | Mariana | No hay ninguno | [E] |
| [ ] (parcial) | `spec.md`, `plan.md`, `tasks.md` de CU-01, 03, 05, 06 y 07 | Cada autor | No siguen el formato de `prompts/` | [E] |
| [ ] | Aprobación de cada `plan.md` | Sergio; los de Sergio, Mariana | Firmas pendientes. El plan de CU-06 no tiene sección de revisión | [E] [Eq] |
| [ ] (parcial) | Acta de planeación de la iteración 1 | Bairon | Está en borrador (sección 4.1) | [E] |
| [ ] | Estimar TEC-01 a TEC-07 | Mariana | Sin horas ni tareas | [Eq] |

---

## 2. Preparar las specs antes de programar

- [ ] Acordar los choques entre `prompts/` y los documentos actuales: ID `T-CC-NN` frente a `T-NN`; conservar responsable y horas en `tasks.md`; una clase o archivo por tarea; dónde quedan las secuencias. Todo el equipo. [P]
- [ ] Convertir cada `spec.md` a Gherkin conservando los ID `CUxx-Enn` ([fase 1](../../prompts/1-especificar.md)). Autor de cada spec. [E]
- [ ] Revisar cada `spec.md`: Sergio revisa los de Mariana y Bairon; Mariana los de Sergio. [Eq]
- [ ] Confirmar que la columna "Se especifica en" de `drivers.md` enlaza cada carpeta. Sergio. [E]
- [ ] Ajustar cada `plan.md` ([fase 2](../../prompts/2-planear.md)); debe citar ADR, puertos y adaptadores. [E]
- [ ] Ajustar cada `tasks.md` ([fase 3](../../prompts/3-descomponer.md)): tareas de máximo 4 horas. Revisa: Bairon los de Mariana, Mariana los de Sergio, Sergio los de Bairon. [E] [Eq]
- [x] Puertos de entrada del ADR-001: quedaron explícitos, como en la presentación de clase.
- [ ] Sergio revisa ese cambio del ADR-001 en el pull request. [E]

---

## 3. GitHub: tablero e issues (Mariana)

- [ ] Crear las etiquetas `caso de uso`, `técnico` y `mejora`. `mejora` la exige el enunciado; las otras vienen del backlog. [E] [Eq]
- [ ] Crear **12 issues**, CU-01 a CU-12, **incluidos los que no se alcancen a construir**. Texto en [backlog-issues.md](backlog-issues.md). [E]
- [ ] Pegar como **criterios de aceptación** los escenarios de `spec.md` en los CU que se construyen. [E]
- [ ] Crear los **7 issues técnicos** TEC-01 a TEC-07. [Eq]
- [ ] Crear los **34 sub-issues** de la sección 6, cada uno con **estimación (máximo 4 h), responsable e iteración**. [E]
- [ ] Crear el proyecto en GitHub Projects y añadir todos los issues, con los campos Estimación, Responsable e Iteración. [E]
- [ ] Columnas: Por hacer, En curso, En revisión, Hecho. [P]
- [ ] Anotar los números de los issues en el acta de planeación. [Eq]
- [ ] Proteger `main`: Settings → Branches, exigir pull request con 1 aprobación. [P]

**Rutina:** al empezar una tarea, moverla a "En curso"; al abrir el pull request, a "En revisión". Si alguien no puede cumplir, avisa con 2 horas de anticipación por Discord y la tarea se reasigna en el tablero. [Eq]

---

## 4. Ceremonias

El enunciado exige **planeación, seguimiento diario asíncrono, revisión y retrospectiva, con actas** en `docs/ceremonias/iteracion-01/` e `iteracion-02/`. Los nombres de archivo distintos de `planeacion.md` son [P].

### 4.1 Planeación de la iteración 1 (debía cerrarse el 27/11)

| Aspecto | Detalle |
|---|---|
| Convoca y registra | Bairon (líder) |
| Aporta | Mariana: capacidad e ítems |
| Temas | Objetivo, capacidad, ítems seleccionados, tareas estimadas, responsables, riesgos, acuerdos |
| Evidencia | `docs/ceremonias/iteracion-01/planeacion.md` |

- [ ] Anotar la fecha real de la reunión. No poner una fecha que no ocurrió.
- [x] Corregir la tabla de capacidad: 3,2 h por persona, con los escenarios de 10 h y 21 h (el cálculo está en [capacidad-y-sub-issues.md](capacidad-y-sub-issues.md)).
- [x] Actualizar "Verificación del acta" y el resumen por persona: la API del comprador ya es de Mariana.
- [ ] Aprobar los acuerdos y pasar el estado de borrador a aprobado.
- [ ] Anotar los números de los issues.

### 4.2 Seguimiento diario (asíncrono, GitHub Discussions)

| Aspecto | Detalle |
|---|---|
| Quién | Los tres |
| Cuándo | Cada día, sin hora fija |
| Temas | Qué hice, qué haré, qué me bloquea |
| Evidencia | La publicación en Discussions, con enlaces a issues, commits o pull requests |

- [ ] Un hilo por iteración y un comentario diario por persona. [P]
- [ ] Crear `docs/ceremonias/iteracion-01/seguimiento.md` con el enlace al hilo. [P]
- [ ] No reconstruir días pasados como si se hubieran publicado; mencionar el atraso en la retrospectiva.

Plantilla: [P]

```text
Fecha:
Hice:
Haré:
Bloqueos:
Enlaces:
```

### 4.3 Revisión intermedia (miércoles 02/12, 7:00 a 8:00 pm) [Eq]

Temas propuestos [P]:

1. Ratificar [decisiones-2026-12-02.md](../decisiones-2026-12-02.md).
2. Horas reales de cada integrante y qué cabe antes del viernes.
3. Formato de las specs (sección 2) y puertos del ADR-001.
4. Reparto de los primeros pull requests y de sus revisores.
5. Fecha de la revisión en clase y de la sustentación.

- [ ] Evidencia: `docs/ceremonias/iteracion-01/revision-intermedia.md` con acuerdos y responsables. [P]

### 4.4 Revisión de la iteración 1 (con demostración en clase)

| Aspecto | Detalle |
|---|---|
| Convoca y registra | Bairon (líder) [E] |
| Planeado frente a real | Mariana (planeación) [E] |
| Fecha | [NECESITA ACLARACIÓN: ¿qué día es la revisión en clase?] |
| Temas | Qué se construyó, escenarios que cumplen y no cumplen, horas planeadas frente a reales, lo que pasa a la iteración 2, observaciones del docente |
| Evidencia | `docs/ceremonias/iteracion-01/revision.md`, con enlaces a pull requests y a cada `validacion.md` |

Guion de la demostración [P]:

1. Instalar y ejecutar siguiendo el README, y cargar los datos de demostración.
2. Registrar un evento y publicarlo.
3. Consultar la cartelera.
4. Reservar boletas, con un descuento del SIA.
5. Pagar: aprobado, rechazado y pendiente.
6. Cambiar `PASARELA_PAGO`, reiniciar, pagar de nuevo y mostrar el prefijo `A-` o `B-` y `git status` sin cambios.
7. Adelantar el reloj controlable: vencimiento y cierre de la venta.
8. Ejecutar los comandos de la regla de dependencia.

### 4.5 Retrospectiva de la iteración 1

| Aspecto | Detalle |
|---|---|
| Modera | Mariana (calidad y proceso) [E] |
| Temas | Qué funcionó, qué no, acciones de mejora con responsable |
| Evidencia | `docs/ceremonias/iteracion-01/retrospectiva.md` |

- [ ] Crear **un issue con la etiqueta `mejora` por cada acción**. [E]
- [ ] Enlazar esos issues en el acta. Se **verifican en la segunda retrospectiva**. [E]
- [ ] Temas ya visibles: tablero creado tarde, trabajo directo a `main`, capacidad menor que la carga. [P]

### 4.6 Planeación de la iteración 2 (antes de cerrar el 04/12)

| Aspecto | Detalle |
|---|---|
| Convoca y registra | Bairon |
| Temas | Capacidad con horas reales, lo no terminado, CU restantes en el orden de la priorización, tareas de máximo 4 h, riesgos, acciones de mejora |
| Evidencia | `docs/ceremonias/iteracion-02/planeacion.md` [E] |

- [ ] `spec.md`, `plan.md` y `tasks.md` de los CU que entren.
- [ ] Sub-issues con estimación, responsable e iteración 2.

---

## 5. Pull requests

### 5.1 Cuándo se crea uno

**Cada cambio llega por pull request** [E]: código, documentos, specs, actas y configuración. Uno por tarea (`T-CC-NN` o `TEC-NN`), apenas se termina; no acumular para el viernes.

### 5.2 Cómo se crea

| Paso | Acción |
|---|---|
| 1 | `git switch main` y `git pull` |
| 2 | `git switch -c feature/T-CC-NN-descripcion` [Eq]. Para documentos, `docs/tema`; para técnicos, `feature/TEC-NN-descripcion` [P] |
| 3 | Sesión nueva con el agente: [arranque.md](../../prompts/arranque.md) y [fase 4](../../prompts/4-implementar.md), una sola tarea |
| 4 | Leer todo el cambio. Si no puedes explicarlo, no lo subas [E] |
| 5 | Verificar la regla de dependencia y las herramientas: Ruff, `mypy`, ESLint, Prettier |
| 6 | Marcar la tarea en `tasks.md`; actualizar `spec.md` en el mismo commit si cambió el comportamiento |
| 7 | `git add` de los archivos de la tarea y `git commit -m "T-CC-NN: descripción en presente"` |
| 8 | `git push -u origin <rama>` y abrir el pull request con la plantilla |
| 9 | Completar `Closes #N`, la tarea, qué cambia, el escenario probado y su resultado [E] [Eq] |
| 10 | Pedir revisor y avisar en Discord |

### 5.3 Quién revisa

| Autor | Revisor del código [P] | Aprueba `plan.md` [Eq] | Revisa `validacion.md` [Eq] |
|---|---|---|---|
| Bairon | Sergio | Sergio | Sergio y Mariana |
| Mariana | Bairon | Sergio | Sergio |
| Sergio | Mariana | Mariana | Mariana |

El enunciado solo exige que el revisor sea distinto del autor. Mariana, como calidad, vigila la regla de dependencia en cada pull request. [E]

### 5.4 Cómo se revisa

1. `gh pr checkout <número>` o cambiar a la rama.
2. **Primero la regla de dependencia** (grupo 1 de la [lista](checklist-revision.md)) y los comandos de la [vista de desarrollo](../vistas/03-desarrollo.md#4-regla-de-dependencia-verificable). Si falla, no se sigue.
3. Trazabilidad: `Closes #`, ID en el commit, una tarea por commit, `spec.md` al día.
4. Arquitectura: ADR y vistas, nada inventado, Angular sin reglas.
5. Clean Code y SOLID; sin secretos.
6. Probar el escenario que cita el autor.
7. Comentar en las líneas y explicar cada **No**.
8. En GitHub: **Files changed → Review changes → Approve** o **Request changes**. Sin ese registro no hay evidencia de revisión.
9. Integrar solo con aprobación; borrar la rama. El issue se cierra solo y se verifica en el tablero.

Tiempo de respuesta: 2 horas dentro de la franja de 7:00 a 9:00 pm. [Eq]

### 5.5 Primeros pull requests con lo que está sin commit [P]

Los cambios sin commit están en el equipo de Bairon, así que Bairon crea los commits y los pull requests. Cada uno lo revisa quien es dueño de esos documentos. No se hacen commits a nombre de otra persona.

| PR | Contenido | Dueño de los documentos | Revisor |
|---|---|---|---|
| 1 | `.gitignore`, `.env.example`, `docker-compose.yml`, `README.md` | Bairon | Mariana |
| 2 | `AGENTS.md` y `prompts/` | Sergio | Sergio |
| 3 | ADR-001 y 005, `arquitectura.md`, `contexto.md`, `drivers.md`, vistas | Sergio | Sergio |
| 4 | ADR-002, 004 y 006; backlog, capacidad, lista de verificación y estándares | Mariana | Mariana |
| 5 | ADR-003 y 007, `vision.md`, `priorizacion.md`, normas, roles, acta, decisiones y esta lista | Bairon | Sergio |
| 6 | Specs de CU-01 y CU-03 | Mariana | Mariana |
| 7 | Specs de CU-05 y CU-07 | Bairon | Sergio |
| 8 | Specs de CU-06 | Sergio | Sergio |

---

## 6. Iteración 1 (28/11 al 04/12): construcción

Orden [Eq]: base técnica → CU-01 → CU-03 → CU-05 → CU-06 → CU-07. TEC-07 va después de CU-01.

### 6.1 Base técnica

| Hecho | ID | Tarea | Responsable | Depende de |
|---|---|---|---|---|
| [ ] | TEC-01 | Estructura hexagonal y puertos base | Sergio | ADR-001 |
| [ ] | TEC-02 | `.env` y `arranque.py` | Bairon | TEC-01 |
| [ ] | TEC-03 | Puerto Reloj, reloj del sistema y controlable | Bairon (revisa Sergio) | TEC-01 |
| [ ] | TEC-04 | PostgreSQL, SQLAlchemy y Alembic | Mariana | TEC-01 |
| [ ] | TEC-05 | Esqueleto de la API, errores y CORS | Mariana | TEC-01, TEC-02 |
| [ ] | TEC-06 | Esqueleto de Angular con `admin/` y `comprador/` | Bairon | TEC-05 |
| [ ] | TEC-07 | Script de datos: organizador, eventos con localidades, compradores, y estudiantes y egresados en el SIA | Bairon | TEC-04, CU-01 |

### 6.2 Casos de uso

| Hecho | ID | Tarea | Responsable | Horas |
|---|---|---|---|---|
| [ ] | T-01-01 | Dominio `Evento` y `Localidad`; caso de uso `RegistrarEvento` | Sergio | 1,5 |
| [ ] | T-01-02 | Persistencia de evento y localidad | Mariana | 2 |
| [ ] | T-01-03 | Endpoint de registro | Mariana | 1,5 |
| [ ] | T-01-04 | Formulario de registro en `admin/` | Bairon | 2 |
| [ ] | T-01-05 | Validar CU-01 | Mariana | 1 |
| [ ] | T-03-01 | `Evento.publicar()` y `PublicarEvento` | Sergio | 1 |
| [ ] | T-03-02 | Repositorio de publicación y borradores | Mariana | 1 |
| [ ] | T-03-03 | Endpoints de publicación y borradores | Mariana | 1 |
| [ ] | T-03-04 | Pantalla de borradores y publicar | Bairon | 1,5 |
| [ ] | T-03-05 | Validar CU-03 (E02 y E03 necesitan CU-05 y CU-06) | Mariana | 1 |
| [ ] | T-05-01 | Caso de uso `ConsultarCartelera` | Sergio | 1,5 |
| [ ] | T-05-02 | Repositorios de cartelera y cupo | Mariana | 2 |
| [ ] | T-05-03 | Endpoint de cartelera | Mariana | 1 |
| [ ] | T-05-04 | Pantalla de cartelera | Bairon | 2 |
| [ ] | T-05-05 | Validar CU-05 | Bairon | 1 |
| [ ] | T-06-01 | Dominio: `Comprador`, cupo y venta abierta | Sergio | 2 |
| [ ] | T-06-02 | Dominio: `Reserva`, monto y vigencia | Sergio | 3 |
| [ ] | T-06-03 | Puerto `ConsultaSIA` y métodos de repositorio | Sergio | 1 |
| [ ] | T-06-04 | Caso de uso `ReservarBoletas` | Sergio | 3 |
| [ ] | T-06-05 | Persistencia de comprador y reserva con bloqueos | Mariana | 4 |
| [ ] | T-06-06 | Adaptador `SIASimulado` | Bairon | 2 |
| [ ] | T-06-07 | Endpoint de reserva | Mariana | 2 |
| [ ] | T-06-08 | Formulario de reserva | Bairon | 3 |
| [ ] | T-06-09 | SIA simulado y compradores en el script | Bairon | 1 |
| [ ] | T-06-10 | Validar CU-06, con la concurrencia | Sergio | 3 |
| [ ] | T-07-01 | Dominio `Pago` y excepciones | Sergio | 1,5 |
| [ ] | T-07-02 | Caso de uso `PagarReserva` | Sergio | 3 |
| [ ] | T-07-03 | Persistencia del pago | Mariana | 3 |
| [ ] | T-07-04 | `PasarelaSimuladaA` | Bairon | 2 |
| [ ] | T-07-05 | `PasarelaSimuladaB` | Bairon | 1,5 |
| [ ] | T-07-06 | Endpoint de pago | Mariana | 2 |
| [ ] | T-07-07 | Pantalla de pago | Bairon | 3 |
| [ ] | T-07-08 | Compradores y respuestas de las pasarelas en el script | Bairon | 1 |
| [ ] | T-07-09 | Validar CU-07 | Bairon | 2 |

**Carga frente a capacidad:** 64 h de tareas, sin contar TEC, contra 9,6 h declaradas para el equipo. No cabe con esas cifras. Se ejecuta por prioridad, y lo no terminado pasa a la iteración 2 y se muestra tal cual en la revisión.

### 6.3 Validación de cada caso de uso [E]

- [ ] `validacion.md` con **todos** los escenarios de `spec.md`: cumple o no cumple, y evidencia con fecha ([fase 5](../../prompts/5-validar.md)).
- [ ] Sección de validación arquitectónica.
- [ ] En los escenarios de tiempo, anotar la hora simulada.
- [ ] Revisión por la persona indicada en 5.3. Si algo no cumple, se informa; no se marca como cumplido.

### 6.4 Arquitectura de la iteración 1 [E] (Sergio)

- [ ] Tras la clase de arquitectura hexagonal, pasar el ADR-001 a **Aceptado**; si la decisión cambia, ADR nuevo y vista de desarrollo ajustada.
- [ ] Vista de procesos y vista física (`docs/vistas/`).
- [ ] Diagramas de secuencia de los casos de uso primarios: CU-04, 06, 07, 08, 09 y 10.
- [ ] Registrar la deuda técnica en `arquitectura.md`, sección 9.

### 6.5 Soporte (Bairon)

- [ ] Completar en el `README.md` los pasos marcados "Se completa en la Iteración 1" y probarlos en un clon limpio.
- [ ] Mantener `.env.example` y la sección "Configuración de adaptadores".
- [ ] Crear `docs/USO_IA.md` e irlo llenando: agente usado, fases y qué corrigió el equipo a mano. Se exige en v1.0.

### 6.6 Cierre: etiqueta v0.1 (viernes 04/12) [E]

- [ ] Todos los pull requests aprobados e integrados.
- [ ] Tablero al día.
- [ ] Demostración, acta de revisión, retrospectiva con issues `mejora` y planeación de la iteración 2.
- [ ] `git switch main`, `git pull`, `git tag -a v0.1 -m "Cierre de la iteración 1"`, `git push origin v0.1`.

---

## 7. Evidencia por persona

El enunciado asigna la nota a quien tenga **aportes visibles en las dos iteraciones** (commits, revisiones de pull requests y actas) y pueda explicar y modificar su código.

| Persona | Rol | Evidencia que debe quedar |
|---|---|---|
| Bairon | Líder y soporte | Actas de planeación y revisión; README, ramas, `.env`, script de datos; commits propios; revisiones |
| Sergio | Desarrollo | Aprobación de cada `plan.md`; ADR, vistas, `arquitectura.md`; commits del núcleo; revisiones |
| Mariana | Planeación y calidad | Tablero; capacidad y planeado frente a real; revisión de `validacion.md`; retrospectiva; lista de verificación; commits; revisiones |

---

## 8. Datos pendientes

- [NECESITA ACLARACIÓN: ¿qué día es la revisión en clase de la iteración 1?]
- [NECESITA ACLARACIÓN: ¿cuál es la fecha pactada para la sustentación? La etiqueta v1.0 debe existir un día antes.]
- [NECESITA ACLARACIÓN: ¿cuántas horas reales tiene cada integrante hasta el viernes?]
- [NECESITA ACLARACIÓN: ¿cuándo se hizo la reunión de planeación de la iteración 1?]
