# Plan: 011 Consultar el estado de la reserva y del pago

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 09/12/2026 · Estado: aprobado en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Iteración 2 · Issue #34

Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Spec: [spec.md](spec.md). Lo marcado *propuesta* no lo fija la spec ni un ADR: se aprueba con este plan.

## Decisiones que aplican

| Decisión o vista | Qué fija para este plan |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | Puerto de entrada `ConsultarEstadoReserva`, implementado por `ServicioConsultarEstadoReserva` |
| [ADR-002](../../docs/adr/ADR-002-backend.md) | DTO en el núcleo; los esquemas Pydantic y los códigos HTTP, en el adaptador |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | Es solo lectura: no bloquea filas |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | "Vencida" se decide con la hora del puerto `Reloj` |
| [Vista de desarrollo](../../docs/vistas/03-desarrollo.md) | El servicio usa los repositorios y `Reloj`; las rutas van en `rutas_comprador` |

## Componentes

No hay migración. Las rutas parten de `src/backend/`.

| Componente | Cambio |
|---|---|
| `nucleo/puertos/entrada/consultar_estado_reserva.py` | `ConsultarEstadoReserva.consultar(solicitud)` y sus DTO |
| `nucleo/puertos/salida/repositorios.py` | `RepositorioEventos.obtener_por_localidad(localidad_id)` y `RepositorioPagos.obtener_ultimo(reserva_id)`, sin bloqueos (*propuesta* de nombres) |
| `nucleo/aplicacion/consultar_estado_reserva.py` | `ServicioConsultarEstadoReserva` |
| `adaptadores/salida/persistencia/repositorios_sql.py` | Los dos métodos nuevos |
| `adaptadores/entrada/api/esquemas.py` | Solicitud y respuesta de la consulta |
| `adaptadores/entrada/api/rutas_comprador.py` | `POST /reservas/consulta` (*propuesta*: así el documento no queda en la dirección ni en el registro del servidor) |
| `adaptadores/entrada/api/aplicacion.py` | Parámetro `consultar_estado` |
| `arranque.py` | `crear_consultar_estado_reserva` |
| `src/frontend/src/app/api/reservas-api.ts` | Consultar el estado |
| `src/frontend/src/app/comprador/consultar-estado-reserva/` y `comprador.routes.ts` | Pantalla en `/comprador/estado` |

| Excepción | HTTP | Cuándo |
|---|---|---|
| `ReservaNoEncontrada` | 404 | No existe o el documento no coincide, con el mismo mensaje (E09) |
| Solicitud incompleta | 422 | Falta el número o el documento (E10) |

## Reglas del servicio

1. Lee la reserva. Si no existe o su documento no es el recibido, lanza `ReservaNoEncontrada` (D-01, D-02).
2. Si está vigente en la base pero ya cumplió su plazo según el `Reloj`, la informa como vencida **sin guardar nada** (E06, E11).
3. Lee el evento y la localidad, y el pago más reciente si lo hay (D-03).
4. No llama a la pasarela ni a la mensajería.

## Flujo

```mermaid
sequenceDiagram
    actor C as Comprador
    participant API as rutas_comprador
    participant S as ServicioConsultarEstadoReserva
    participant DB as Repositorios (UnidadDeTrabajo)

    C->>API: POST /reservas/consulta (número y documento)
    API->>S: consultar(solicitud)
    S->>DB: leer reserva
    alt no existe o el documento no coincide
        S-->>API: ReservaNoEncontrada
        API-->>C: 404
    else es suya
        S->>DB: leer evento, localidad y último pago
        S->>S: decidir si ya venció (Reloj)
        S-->>API: estado de la reserva y del pago
        API-->>C: 200
    end
```

## Fuera de alcance

- Lo que excluye la [spec](spec.md#fuera-de-alcance).
