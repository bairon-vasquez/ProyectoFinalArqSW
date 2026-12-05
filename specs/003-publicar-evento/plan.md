# Plan CU-03: Publicar evento

Autora: Mariana García · Aprueba frente a la arquitectura: Sergio Velásquez · Estado: aprobado (PR #15, 2026-12-03)

Spec: [spec.md](spec.md). Este plan solo usa los ADR, puertos, adaptadores y archivos que ya fijan los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los nombres que no aparecen allí están marcados *propuesta* y los confirma Sergio al aprobar el plan.

## 1. ADR que aplica

| ADR | Qué aplica a este caso de uso |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | `PublicarEvento` es un puerto de entrada que implementa `ServicioPublicarEvento`; los adaptadores solo conocen el puerto y `arranque.py` entrega el servicio; el núcleo no importa adaptadores |
| [ADR-002](../../docs/adr/ADR-002-backend.md) | La ruta usa FastAPI y Pydantic solo en el adaptador de entrada; la regla de estado vive en el dominio |
| [ADR-003](../../docs/adr/ADR-003-frontend.md) | La pantalla vive en `admin/` y no contiene reglas: muestra los errores que devuelve la API |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | El cambio de estado se guarda en una unidad de trabajo, con mapeo explícito. No toma bloqueos de cupo; el bloqueo del evento frente a CU-02 está pendiente (spec P-04) |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | La hora sale del puerto Reloj, una vez por operación, para rechazar un evento ya iniciado (spec P-03) |

## 2. Puertos y adaptadores que toca

| Componente | Archivo | Papel |
|---|---|---|
| Puerto de entrada `PublicarEvento` y sus DTO | `nucleo/puertos/entrada/publicar_evento.py` | Interfaz que usa la API |
| Servicio `ServicioPublicarEvento` | `nucleo/aplicacion/publicar_evento.py` | Orquesta la publicación y la lista de borradores |
| Dominio `Evento`, `EstadoEvento` | `nucleo/dominio/evento.py` | `Evento.publicar(ahora)` ya definido en la vista lógica: pasa de `BORRADOR` a `PUBLICADO`; las localidades quedan inmutables |
| Excepciones de dominio | `nucleo/dominio/excepciones.py` | Evento no encontrado y evento que no está en borrador (*propuesta de nombres*) |
| Puerto `RepositorioEventos` | `nucleo/puertos/salida/repositorios.py` | Obtener un evento por identificador, guardar su estado y listar los borradores (*propuesta de métodos*) |
| Puerto `UnidadDeTrabajo` | `nucleo/puertos/salida/repositorios.py` | Confirma o revierte el cambio |
| Puerto `Reloj` | `nucleo/puertos/salida/reloj.py` | Hora actual, para comprobar que el evento no ha iniciado |
| Adaptador de persistencia | `adaptadores/salida/persistencia/repositorios_sql.py`, `mapeadores.py` | Implementa los métodos nuevos del repositorio. **No hay migración nueva**: la columna de estado la crea la de CU-01 |
| Adaptador de entrada | `adaptadores/entrada/api/rutas_admin.py`, `esquemas.py`, `errores.py` | Endpoint de publicación, endpoint de la lista de borradores y traducción de errores a HTTP |
| Frontend | `src/frontend/src/app/admin/` y `api/` | Lista de borradores con la acción de publicar |

No se crean puertos ni adaptadores nuevos. CU-03 usa el puerto `Reloj` solo para rechazar un evento ya iniciado (spec P-03, CU03-E10).

## 3. Diseño

**Dominio.** `Evento.publicar(ahora)` comprueba su estado: solo desde `BORRADOR` pasa a `PUBLICADO`; desde cualquier otro estado lanza una excepción de dominio (spec CU03-E05 y E06). Comprueba también que tiene al menos una localidad y que su fecha y hora de inicio son posteriores a `ahora`, que recibe como parámetro (spec P-03, CU03-E10). Una vez publicado, las operaciones que agregan, quitan o cambian localidades lanzan una excepción de dominio (spec CU03-E04): la regla ya está en la vista lógica ("localidades inmutables tras publicar").

**Pasos de `PublicarEvento`:**

1. Pedir `ahora` al Reloj y obtener el evento por identificador; si no existe, excepción de dominio (CU03-E07).
2. Llamar a `evento.publicar(ahora)`.
3. Guardar el evento en la unidad de trabajo y confirmar.
4. Devolver el evento publicado.

La lista de borradores (spec P-01) es una consulta de solo lectura al `RepositorioEventos`: devuelve los eventos en estado `BORRADOR`.

**Entrada y salida** (*propuesta*): solicitud y respuesta como `dataclass` simples del núcleo ([AGENTS.md](../../AGENTS.md)).

```mermaid
sequenceDiagram
    actor O as Organizador
    participant A as Angular (admin/)
    participant API as rutas_admin
    participant CU as PublicarEvento
    participant D as Evento (dominio)
    participant UT as UnidadDeTrabajo
    participant RE as RepositorioEventos
    O->>A: abrir la lista y elegir un borrador
    A->>API: GET borradores
    API->>CU: listar_borradores()
    CU->>RE: eventos en BORRADOR
    O->>A: publicar
    A->>API: POST publicación del evento
    API->>CU: publicar(evento_id)
    CU->>UT: abrir
    CU->>RE: obtener(evento_id)
    CU->>D: publicar(ahora)
    alt no existe o no está en borrador
        D-->>CU: excepción de dominio
        CU-->>API: excepción de dominio
        API-->>A: error
    else en borrador
        CU->>RE: guardar(evento)
        CU->>UT: confirmar
        CU-->>API: evento publicado
        API-->>A: respuesta según el contrato OpenAPI
    end
```

## 4. API

- Dos endpoints en `rutas_admin.py`. Las rutas exactas se fijan en el contrato OpenAPI (*propuesta*: `GET /eventos?estado=borrador` y `POST /eventos/{id}/publicacion`).
- Los esquemas de respuesta se declaran en `esquemas.py`: el evento con su identificador, datos, estado y localidades.
- **Errores** (*propuesta*; la tabla se confirma al aprobar el plan), traducidos en `errores.py`: evento no encontrado → **404**; evento que no está en borrador → **409**; borrador cuya fecha y hora de inicio ya pasaron (CU03-E10) → **422**, el mismo `EventoInvalido` de CU-01 (*propuesta* del 04/12/2026, T-03-03; la revisa Sergio). Sin trazas internas.

## 5. Frontend

Pantalla en `admin/` con la lista de eventos en borrador y una acción de publicar por evento. Muestra los errores que devuelve la API y no los reinterpreta. No contiene reglas de negocio: no decide qué eventos se pueden publicar (checklist 3.4).

## 6. Dependencias

| Depende de | Motivo |
|---|---|
| CU-01 | Sin eventos en borrador no hay qué publicar; la columna de estado y las tablas vienen de su migración |
| TEC-01, TEC-03, TEC-04, TEC-05, TEC-06 | Estructura, Reloj, persistencia y esqueletos de la API y de Angular |
| TEC-07 | Datos de demostración para validar |

CU03-E02 y CU03-E03 se validan cuando CU-05 y CU-06 existan, porque esas dos pantallas son quienes prueban el efecto de publicar.

## 7. Verificación

- Regla de dependencia: los comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) devuelven vacío; en particular, nada de `sqlalchemy` ni `pydantic` en `nucleo/`.
- Los escenarios de [spec.md](spec.md) se validan uno por uno en [validacion.md](validacion.md). CU03-E08 exige reiniciar el backend y consultar la base.

## Revisión frente a la arquitectura

Revisor: gerente de desarrollo (Sergio Velásquez) · Fecha: 27/11/2026 · Lista de criterios: [vista de desarrollo](../../docs/vistas/03-desarrollo.md), ADR y [checklist](../../docs/equipo/checklist-revision.md), grupo 3.

| Criterio | Resultado |
|---|---|
| Cita los ADR que aplican | Sí (001, 002, 003, 006) |
| Solo usa puertos, adaptadores y archivos de la vista de desarrollo; lo nuevo está marcado *propuesta* | Sí |
| Respeta la regla de dependencia (Pydantic, SQLAlchemy y FastAPI fuera del núcleo; DTO como `dataclass`) | Sí |
| El tiempo llega por el puerto `Reloj` o el plan justifica no usarlo | Sí, desde el 03/12/2026 (spec P-03) |
| Errores: excepciones de dominio traducidas a HTTP solo en `errores.py` | Sí: no encontrado → 404, no está en borrador → 409 |
| El frontend no contiene reglas de negocio | Sí |
| Respeta el orden de bloqueos del ADR-006 | Sí: no toma bloqueos de cupo; ver O-01 |

**Observaciones:**

| ID | Observación |
|---|---|
| O-01 | **Bloqueo del evento frente a CU-02 (spec P-04).** CU-02 queda fuera de las dos iteraciones ([drivers.md](../../docs/drivers.md) 5.4), así que en la iteración 1 no se necesita bloquear el evento. Si CU-02 entra, el evento se agrega al orden del ADR-006 como **comprador → evento → localidad → reserva → pago**, y ese cambio lo hace un ajuste del ADR-006. |
| O-02 | La lista de borradores dentro de `PublicarEvento` es una lectura sin reglas nuevas; se acepta como método aparte del caso de uso (`listar_borradores`), sin mezclarlo con `publicar`. |
| O-03 | La misma carrera existe entre CU-04 (cancelar) y CU-06 (reservar): se resuelve en el plan de CU-04, no aquí. |

**Dictamen:** **aprobar**; O-01 queda registrado para cuando se construya CU-02.

**Aprobación:** aprobado por Sergio Velásquez en el PR #15 (2026-12-03). El 03/12/2026 se agregó el uso del `Reloj` para rechazar un evento ya iniciado (spec P-02 / P-03), decidido por Sergio Velásquez; ese cambio se revisa en su propio PR.
