# Secuencia CU-04: Cancelar evento

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-04](../../../specs/004-cancelar-evento/plan.md).

```mermaid
---
title: CU-04 Cancelar evento
---
sequenceDiagram
    actor O as Organizador
    participant API as rutas_admin
    participant SV as ServicioCancelarEvento
    participant BD as Persistencia
    participant R as Reloj
    participant P as PasarelaPago
    participant M as ServicioMensajeria
    O->>API: POST /eventos/{evento_id}/cancelacion, con la clave
    API->>SV: cancelar(solicitud)
    Note over SV,BD: Transacción 1, sin llamadas externas
    SV->>BD: obtener_bloqueado(evento_id), con sus localidades
    alt no existe o no está publicado
        SV-->>API: EventoNoEncontrado (404) o EventoNoPublicado (409)
    else publicado
        SV->>BD: evento CANCELADO
        SV->>BD: listar_del_evento_bloqueadas(evento_id)
        loop cada reserva
            SV->>BD: obtener_activo_bloqueado(reserva_id)
            SV->>R: ahora()
            SV->>SV: anular si está vigente, anotar reembolso y comprador por avisar
        end
        SV->>BD: confirmar
        loop cada pago aprobado de una reserva confirmada
            SV->>P: reembolsar(referencia, monto)
            alt la pasarela reembolsa
                SV->>BD: transacción corta: pago y boletas REEMBOLSADOS
            else falla (DT-01)
                SV->>SV: anotar el reembolso fallido
            end
        end
        loop un aviso por comprador afectado
            SV->>M: enviar(aviso de cancelación)
        end
        SV-->>API: ResumenCancelacion
        API-->>O: reservas anuladas, reembolsos y avisos fallidos
    end
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `loop` se repite y `alt` marca caminos alternativos. Un reembolso o un aviso que falla no detiene a los demás ni se reintenta (DT-08).

**Correspondencia con el código:** `adaptadores/entrada/api/rutas_admin.py` y `nucleo/aplicacion/cancelar_evento.py`.
