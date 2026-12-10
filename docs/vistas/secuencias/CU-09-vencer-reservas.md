# Secuencia CU-09: Vencer reservas sin pago confirmado

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-09](../../../specs/009-vencer-reservas/plan.md).

```mermaid
---
title: CU-09 Vencer reservas
---
sequenceDiagram
    participant T as tarea_vencimiento (cada 30 s)
    participant SV as ServicioVencerReservas
    participant R as Reloj
    participant RR as RepositorioReservasSQL
    participant RP as RepositorioPagosSQL
    participant RC as RepositorioCompradoresSQL
    participant M as ServicioMensajeria
    T->>SV: vencer()
    SV->>R: ahora() — una vez por ciclo
    SV->>RR: listar_por_vencer(ahora)
    loop cada reserva, en su propia transacción
        SV->>RR: obtener_bloqueada(reserva_id)
        alt sigue sin resolver y cumplió su plazo
            opt estaba VIGENTE
                SV->>RR: reserva.vencer(ahora) y actualizar(reserva)
            end
            SV->>RP: obtener_iniciado_bloqueado(reserva_id)
            opt tenía un pago sin respuesta (DT-02)
                SV->>RP: pago RECHAZADO, "sin respuesta de la pasarela"
                SV->>RC: obtener(documento)
            end
            SV->>SV: confirmar la transacción
            opt hubo un pago sin respuesta
                SV->>M: enviar(aviso), ya sin bloqueos
            end
        else ya la resolvió otra operación
            SV->>SV: no cambia nada
        end
    end
    SV-->>T: ResultadoVencimiento
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `loop` se repite, `alt` marca caminos alternativos y `opt`, uno que solo ocurre si se cumple la condición. Si una reserva falla, se registra y el ciclo sigue con las demás.

**Correspondencia con el código:** `adaptadores/entrada/tarea_vencimiento.py` y `nucleo/aplicacion/vencer_reservas.py`.
