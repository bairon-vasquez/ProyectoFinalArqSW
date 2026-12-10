# Plan: 004 Cancelar evento

Autora: Mariana García · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobado en [#244](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/244) por Sergio Velásquez, 08/12/2026 · Iteración 2 · Issue #32

Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Spec: [spec.md](spec.md). Lo marcado *propuesta* no lo fija la spec ni un ADR: se aprueba con este plan.

## Decisiones que aplican

| Decisión o vista | Qué fija para este plan |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | Puerto de entrada `CancelarEvento`, implementado por `ServicioCancelarEvento` |
| [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) | `PasarelaPago.reembolsar(referencia, monto)`; avisos por `ServicioMensajeria` |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | Orden de bloqueos comprador → evento → localidad → reserva → pago; ningún sistema externo se llama con filas bloqueadas. El ajuste del 08/12/2026 deja a este plan si CU-04 bloquea el evento |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | La vigencia se decide con la hora del puerto `Reloj` |
| [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md) | Las rutas nuevas entran en el router protegido de CU-12 |
| [Vista lógica](../../docs/vistas/01-logica.md) | `Evento.cancelar()`, `Reserva.anular()`, pago `REEMBOLSADO` y boleta `REEMBOLSADA` |
| [Vista de desarrollo](../../docs/vistas/03-desarrollo.md) | Nombres del puerto y del servicio; pantallas en `admin/` |
| [arquitectura.md](../../docs/arquitectura.md) | DT-01 (reembolso rechazado) y DT-08 (límites de la cancelación) |

## Componentes

No hay migración: los estados `CANCELADO`, `ANULADA`, `REEMBOLSADO` y `REEMBOLSADA` ya existen. Las rutas parten de `src/backend/`. La columna **Depende de** marca lo que espera a otro caso de uso.

| Componente | Cambio | Depende de |
|---|---|---|
| `nucleo/dominio/evento.py` | `cancelar()`: solo desde `PUBLICADO` (E06, E07) | — |
| `nucleo/dominio/reserva.py` | `Reserva.anular()`, solo desde `VIGENTE`; `Boleta.reembolsar()` | — |
| `nucleo/dominio/pago.py` | `Pago.reembolsar()`, solo desde `APROBADO`; `ResultadoReembolso` | Lo comparte con CU-10 |
| `nucleo/dominio/excepciones.py` | `EventoNoPublicado` (*propuesta*) | — |
| `nucleo/puertos/salida/pasarela_pago.py` | `reembolsar(referencia, monto) -> ResultadoReembolso` | Lo comparte con CU-10 |
| `nucleo/puertos/salida/repositorios.py` | `RepositorioEventos.obtener_bloqueado(evento_id)` (bloquea el evento y sus localidades); `RepositorioReservas.listar_del_evento_bloqueadas(evento_id)` y `reembolsar_boletas(reserva_id)`; `RepositorioPagos.obtener_activo_bloqueado(reserva_id)` (*propuesta* de nombres) | CU-08 (boletas, integrado) |
| `nucleo/puertos/entrada/cancelar_evento.py` | `CancelarEvento.cancelar(...)` y `listar_publicados()`, con DTO; el resumen de D-12 | — |
| `nucleo/aplicacion/cancelar_evento.py` | `ServicioCancelarEvento` | `ServicioMensajeria` (CU-08) |
| `nucleo/aplicacion/pagar_reserva.py` | Una reserva `ANULADA` lanza `EventoNoDisponible("El evento fue cancelado.")` antes de evaluar el plazo (D-08, E03) | Mismo archivo que T-08-07 de **CU-08** |
| `adaptadores/salida/pasarelas/pasarela_simulada_a.py` y `_b.py` | `reembolsar`: siempre aprueba (DT-01) | Lo comparte con CU-10 |
| `adaptadores/salida/persistencia/repositorios_sql.py` | Los métodos nuevos, con `FOR UPDATE` | — |
| `adaptadores/entrada/api/rutas_admin.py` | `GET /eventos/publicados` y `POST /eventos/{evento_id}/cancelacion` (*propuesta*) | **CU-12** (PR #235) |
| `adaptadores/entrada/api/esquemas.py` | Esquema del resumen | — |
| `adaptadores/entrada/api/errores.py` | Códigos HTTP (tabla de abajo) | — |
| `adaptadores/entrada/api/aplicacion.py` | Parámetro `cancelar_evento`, dentro de las rutas protegidas | **CU-12** |
| `arranque.py` | `crear_cancelar_evento` | **CU-08**: T-08-18 (mensajería conectada) |
| `src/frontend/src/app/api/eventos-api.ts` | Listar publicados y cancelar, con la clave | **CU-12** |
| `src/frontend/src/app/admin/cancelar-evento/` y `admin.routes.ts` | Lista de publicados, confirmación y resumen (D-01, D-12) | **CU-12** |

La lista usa una ruta propia y no `?estado=publicado` para no mezclar dos casos de uso en la ruta de borradores de CU-03.

| Excepción | HTTP | Cuándo |
|---|---|---|
| `EventoNoEncontrado` | 404 | El evento no existe (E08) |
| `EventoNoPublicado` | 409 | Borrador o ya cancelado (E06, E07). El mensaje dice el estado |
| `EventoNoDisponible` | 409 | Pagar una reserva anulada (E03) |
| Sin clave válida | 401 | Lo resuelve CU-12 (E09) |

## Reglas del servicio

1. **Transacción 1, sin llamadas externas.** Bloquea el evento y sus localidades, exige `PUBLICADO`, lo cancela y bloquea sus reservas y pagos en orden de identificador. Anula las reservas vigentes según el `Reloj`. Anota qué reembolsar y a quién avisar.
2. **Por qué bloquear el evento y las localidades:** CU-06 bloquea la localidad y lee el evento después. Una reserva simultánea termina antes (y se anula) o espera y lee el evento ya cancelado (E15). Dos cancelaciones se serializan por el evento (E06). **CU-06 no cambia.**
3. **Reembolsos:** uno por cada pago `APROBADO` de una reserva `CONFIRMADA`, fuera de la transacción (D-04). Si se aprueba, otra transacción corta bloquea reserva y pago, los marca reembolsados junto con las boletas. Si se rechaza o la pasarela no responde, se registra y nada cambia (D-09, D-10). Un fallo no detiene a los demás.
4. **Avisos:** después de los reembolsos, uno por comprador (D-05 a D-07). Un envío fallido se registra y no se reintenta (D-11).
5. Los pagos `PENDIENTE` e `INICIADO` no se tocan (E10, E11).

## Flujo

```mermaid
sequenceDiagram
    actor O as Organizador
    participant API as rutas_admin
    participant S as ServicioCancelarEvento
    participant DB as Repositorios (UnidadDeTrabajo)
    participant P as PasarelaPago
    participant M as ServicioMensajeria

    O->>API: POST /eventos/{id}/cancelacion (con la clave)
    API->>S: cancelar(solicitud)
    S->>DB: bloquear evento y localidades
    alt no existe o no está publicado
        S-->>API: EventoNoEncontrado / EventoNoPublicado
    else publicado
        S->>DB: cancelar evento, bloquear reservas y pagos, anular vigentes
        S->>DB: confirmar
        loop cada pago aprobado de una reserva confirmada
            S->>P: reembolsar(referencia, monto)
            alt aprobado
                S->>DB: pago y boletas reembolsados, confirmar
            else rechazado o sin respuesta
                S->>S: registrar el fallo
            end
        end
        loop cada comprador afectado
            S->>M: enviar(aviso)
        end
        S-->>API: resumen
        API-->>O: 200
    end
```

## Dependencias de CU-08, CU-09 y CU-10

Estado en `main` el 08/12/2026.

| Caso de uso | Qué necesita CU-04 | Estado | Escenarios afectados |
|---|---|---|---|
| CU-08 | Boletas y su repositorio | Integrado | E01, E12 |
| CU-08 | Mensajería conectada en `arranque.py` (T-08-18) | **Pendiente** | E01, E11 a E13, E18; sin ella el backend no puede armar el servicio |
| CU-08 | Boletas emitidas al pagar (T-08-07 y T-08-19) | **Pendiente** | E01 |
| CU-09 | Rechazar el pago iniciado de una reserva anulada | Integrado | E21 |
| CU-09 | Avisar en ese caso (T-09-11 y T-09-12) | **Pendiente** | E21 |
| CU-10 | Procesar la confirmación posterior a la cancelación | **Pendiente: tiene spec, no tiene plan** | E10, E11, E20 |

CU-04 se puede construir sin CU-10, pero E10, E11 y E20 no se pueden validar.

## Cambios en CU-07 y CU-09: quién los cubre

| Cambio que pide la spec | ¿Lo cubre un plan existente? |
|---|---|
| CU-07: comprobar si la reserva fue anulada antes de guardar "aprobado" (D-13) | **No.** Ni el plan de CU-07 ni el de CU-09. El [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) y la spec de CU-10 (E20) lo asignan a CU-10, que aún no tiene plan. **Este plan no lo implementa** |
| CU-07: distinguir la reserva anulada de la vencida (D-08) | **No.** Lo incluye este plan |
| CU-09: incluir los pagos iniciados de reservas anuladas (D-14) | **Sí.** Plan de CU-09, ya implementado; falta su aviso (T-09-11) |

Hasta que exista CU-10, un "aprobado" que llegue a CU-07 para una reserva anulada sigue produciendo un error interno: el pago queda `INICIADO` y CU-09 lo rechaza al vencer.

## Fuera de alcance

- Lo que excluye la [spec](spec.md#fuera-de-alcance).
- Procesar confirmaciones de la pasarela y guardar el "aprobado" tardío de CU-07: CU-10.
- Reintentar reembolsos o avisos y completar una cancelación interrumpida (DT-01, DT-08).
- Que publicar bloquee el evento (DT-09): es de CU-03.
