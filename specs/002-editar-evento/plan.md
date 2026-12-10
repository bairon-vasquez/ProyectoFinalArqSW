# Plan: 002 Editar evento en borrador

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 09/12/2026 · Estado: aprobado en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Iteración 2 · Issue #35

Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Spec: [spec.md](spec.md). Lo marcado *propuesta* no lo fija la spec ni un ADR: se aprueba con este plan.

## Decisiones que aplican

| Decisión o vista | Qué fija para este plan |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | Puerto de entrada `EditarEvento`, implementado por `ServicioEditarEvento` |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | La fila del evento la bloquea quien cambia el evento o sus localidades: publicar y editar (ajuste del 08/12/2026) |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | La fecha pasada se rechaza con la hora del puerto `Reloj` |
| [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md) | La ruta nueva entra en el router protegido |
| [Vista lógica](../../docs/vistas/01-logica.md) | `BORRADOR → BORRADOR : editar` |
| [Vista de desarrollo](../../docs/vistas/03-desarrollo.md) | Nombres del puerto y del servicio; pantallas en `admin/` |

**Ajuste a la vista de desarrollo** (*propuesta*): dice que solo registrar y publicar usan el `Reloj`. Editar también lo necesita, para rechazar una fecha pasada (CU02-E03). Se actualiza esa frase.

## Componentes

No hay migración. Las rutas parten de `src/backend/`.

| Componente | Cambio |
|---|---|
| `nucleo/dominio/evento.py` | `Evento.editar(...)`: solo en `BORRADOR`, con las mismas validaciones del registro |
| `nucleo/puertos/entrada/editar_evento.py` | `EditarEvento.editar(solicitud)` y su DTO |
| `nucleo/puertos/salida/repositorios.py` | `RepositorioEventos.reemplazar(evento)`: guarda los datos y reemplaza las localidades (*propuesta* de nombre) |
| `nucleo/aplicacion/editar_evento.py` | `ServicioEditarEvento` |
| `nucleo/aplicacion/publicar_evento.py` | Usa `obtener_bloqueado` en vez de `obtener` (CU02-E09; cierra la DT-09) |
| `adaptadores/salida/persistencia/repositorios_sql.py` | `reemplazar`: borra las localidades anteriores **antes** de insertar las nuevas, para que un nombre repetido entre ambas no choque |
| `adaptadores/entrada/api/rutas_admin.py` | `PUT /eventos/{evento_id}` (*propuesta*) |
| `adaptadores/entrada/api/esquemas.py` | Reutiliza `EsquemaSolicitudEvento`, con la traducción al DTO de edición |
| `adaptadores/entrada/api/aplicacion.py` | Parámetro `editar_evento`, dentro de las rutas protegidas |
| `arranque.py` | `crear_editar_evento` |
| `src/frontend/src/app/api/eventos-api.ts` | Editar, con la clave |
| `src/frontend/src/app/admin/editar-evento/`, `admin.routes.ts` y la lista de borradores | Formulario en `/admin/borradores/:eventoId/editar` y un enlace "Editar" en cada borrador |

| Excepción | HTTP | Cuándo |
|---|---|---|
| `EventoNoEncontrado` | 404 | El evento no existe (E06) |
| `EventoNoEnBorrador` | 409 | Publicado o cancelado (E04, E05) |
| `EventoInvalido` | 422 | Datos inválidos (E03) |
| Sin clave válida | 401 | Lo resuelve CU-12 (E07) |

Todas están ya traducidas en `errores.py`.

## Reglas del servicio

1. En una transacción, bloquea el evento y sus localidades.
2. Si no existe, `EventoNoEncontrado`.
3. `Evento.editar` exige borrador y valida; si falla, no se guarda nada.
4. Guarda y confirma.

Publicar y editar bloquean la misma fila, así que una espera a la otra: si gana publicar, editar ve el evento publicado y se rechaza.

## Flujo

```mermaid
sequenceDiagram
    actor O as Organizador
    participant API as rutas_admin
    participant S as ServicioEditarEvento
    participant DB as Repositorios (UnidadDeTrabajo)

    O->>API: PUT /eventos/{id} (con la clave)
    API->>S: editar(solicitud)
    S->>DB: bloquear evento y localidades
    alt no existe, no está en borrador o datos inválidos
        S-->>API: excepción de dominio
        API-->>O: 404, 409 o 422
    else borrador válido
        S->>DB: reemplazar datos y localidades, confirmar
        S-->>API: evento
        API-->>O: 200
    end
```

## Fuera de alcance

- Lo que excluye la [spec](spec.md#fuera-de-alcance).
