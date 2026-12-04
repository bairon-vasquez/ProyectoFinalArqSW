# Estándares de desarrollo

Autora: Mariana García (gerente de calidad y proceso) · Equipo LasPalomas · 27/11/2026

Aplican a todo el código: backend en Python 3.12 con FastAPI ([ADR-002](../adr/ADR-002-backend.md)), frontend en Angular ([ADR-003](../adr/ADR-003-frontend.md)) y PostgreSQL con SQLAlchemy y Alembic ([ADR-004](../adr/ADR-004-base-de-datos.md)). Cada pull request se revisa con la [lista de verificación](checklist-revision.md).

## 1. Ramas y commits

- **Rama:** `feature/T-CC-NN-descripcion`, con el ID de la tarea y una descripción corta en minúsculas, con guiones y sin tildes. Ejemplo: `feature/T-06-04-reservar-boletas`.
- **Commit:** `T-CC-NN: descripción en presente`. Ejemplo: `T-06-04: Agrega el caso de uso ReservarBoletas`.
- **Una tarea por commit.** Si cambia el comportamiento, `spec.md` va en el mismo commit.
- **Todo entra por pull request**, con la plantilla del repositorio y revisado por alguien distinto del autor ([normas](normas.md)).

`CC` es el número del caso de uso y `NN` el de la tarea en su `tasks.md` ([AGENTS](../../AGENTS.md)).

## 2. Formateo y lint

- **Python:** Ruff para formateo y lint.
- **Tipos en Python:** `mypy`, en modo estricto para el núcleo.
- **Angular:** ESLint para lint y Prettier para formateo.
- **Versiones:** Python 3.12, Angular 21 y Node 22 LTS, fijadas en el README.

No debe quedar ningún aviso antes de abrir el pull request.

## 3. Nombres

- Los nombres del dominio van **en español**, según el [glosario](../arquitectura.md#10-glosario): `Reserva`, `Boleta`, `Localidad`. Un concepto se llama igual en el código, la base de datos, la API y las pantallas.
- En Python, `snake_case` para módulos, funciones y variables, y `PascalCase` para clases. En Angular, la guía oficial de estilo.
- Los identificadores no llevan tildes ni `ñ`. Los textos que ve el usuario sí.
- Tablas y columnas de PostgreSQL en `snake_case`, en español y con los nombres del dominio.

## 4. Estructura de carpetas

Seguimos el estilo hexagonal, con el backend en `src/backend/` y el frontend aparte. El detalle está en la [vista de desarrollo](../vistas/03-desarrollo.md).

Reglas que no se negocian (RT-02):

- Nada en `src/backend/nucleo/` importa adaptadores, `fastapi`, `pydantic`, `sqlalchemy`, `datetime.now` ni librerías de proveedores. La hora llega por el puerto Reloj.
- Los adaptadores solo conocen puertos: ninguno importa `nucleo/aplicacion/`. Solo `arranque.py` crea los servicios ([ADR-001](../adr/ADR-001-estilo-arquitectonico.md)).
- FastAPI y Pydantic solo en los adaptadores de entrada. SQLAlchemy y Alembic solo en el adaptador de persistencia.
- Angular no tiene reglas de negocio y solo habla con el backend por la API REST.

## 5. Manejo de errores

1. El **núcleo lanza excepciones de dominio**, con nombres del glosario y sin nada de FastAPI ni de HTTP.
2. El **adaptador de la API las convierte a códigos HTTP** en un solo lugar. Ningún caso de uso conoce un código HTTP.
3. Los errores de formato (campos faltantes o tipos incorrectos) los valida el adaptador con Pydantic antes de llegar al núcleo.
4. La respuesta de error siempre tiene la misma forma y no muestra trazas ni detalles internos.
5. Cada `plan.md` define su tabla de excepción y código HTTP, Sergio la aprueba y queda en el contrato OpenAPI.

## 6. Contrato de la API

El contrato es el **OpenAPI** que genera FastAPI. Cada endpoint declara lo que recibe, lo que devuelve y sus errores. Angular consume ese contrato. Si un endpoint cambia, el contrato cambia en el mismo commit.

## 7. Contenido de `validacion.md`

Cada caso de uso tiene su `validacion.md`, revisado según los [roles](roles.md). Incluye **todos los escenarios de `spec.md`**, uno por fila:

| Escenario (ID de `spec.md`) | Resultado | Evidencia |
|---|---|---|
| Nombre o ID tal como aparece en `spec.md` | Cumple / No cumple, con lo obtenido frente a lo esperado | Captura, salida de consola o log, con fecha |

- Un escenario sin evidencia cuenta como no validado.
- No se piden pruebas automatizadas: se valida escenario por escenario.
- Los escenarios con reloj controlable indican la hora simulada que se usó.

## 8. Formato de los artefactos de SDD

Decisión del 04/12/2026 (Sergio Velásquez, issue #72): **todos los artefactos siguen el formato de [prompts/](../../prompts/), también los de la iteración 1** (CU-01, CU-03, CU-05, CU-06 y CU-07), que se escribieron antes de que existiera la plantilla.

- `spec.md`: Gherkin de [1-especificar.md](../../prompts/1-especificar.md) (`# language: es`, `# Traza:`, `Característica:` y un `Escenario:` por flujo y por EAC). Se conservan los mismos escenarios y sus IDs (por ejemplo, `Escenario: CU06-E13 Último cupo con compras simultáneas`), para no romper la trazabilidad con `validacion.md`, los issues y los commits.
- `plan.md`: las cuatro secciones de [2-planear.md](../../prompts/2-planear.md). El contenido que hoy está en otras secciones (errores, frontend, dependencias, revisión frente a la arquitectura) pasa a "Componentes", "Flujo" o "Fuera de alcance", o se conserva al final como anexo, sin perderse.
- `tasks.md`: lista con casillas de [3-descomponer.md](../../prompts/3-descomponer.md). **Cada tarea toca una sola clase o archivo**, en orden de adentro hacia afuera, con una tarea final de validación. El ID sigue siendo `T-CC-NN` (sección 1), con máximo 4 h por tarea.
- Cada autor convierte sus propios artefactos (Mariana: CU-01 y CU-03; Bairon: CU-05 y CU-07; Sergio: CU-06) y la conversión pasa por pull request con la revisión de [roles.md](roles.md). Al cambiar las tareas, la gerente de planeación actualiza los sub-issues del tablero y la capacidad.
- Los diagramas de secuencia del "Flujo" de los casos de uso primarios viven en `docs/vistas/secuencias/`, como pide el enunciado (vistas y secuencias en `docs/vistas/`); el plan los enlaza o los incluye.
