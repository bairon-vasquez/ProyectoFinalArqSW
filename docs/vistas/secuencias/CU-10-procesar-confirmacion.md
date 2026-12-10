# Secuencia CU-10: Procesar la confirmación de la pasarela

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-10](../../../specs/010-procesar-confirmacion/plan.md).

```mermaid
---
title: CU-10 Procesar la confirmación
---
sequenceDiagram
    participant P as Pasarela de pago
    participant API as rutas_notificaciones_pago
    participant PP as PasarelaPago
    participant SV as ServicioProcesarConfirmacionPago
    participant BD as Persistencia
    participant R as Reloj
    participant E as ServicioEmitirBoletas
    participant M as ServicioMensajeria
    P->>API: POST /notificaciones/pagos
    API->>PP: interpretar_notificacion(datos)
    PP-->>API: ResultadoPago
    API->>SV: procesar_notificacion(resultado)
    SV->>BD: obtener_por_referencia(referencia)
    alt no hay un pago con esa referencia
        SV-->>API: PagoNoEncontrado (404)
    else el pago ya no está PENDIENTE, o la respuesta sigue pendiente
        SV-->>API: estado actual, sin cambios
    else RECHAZADO
        SV->>BD: bloquear reserva y pago, guardar RECHAZADO y confirmar
        opt la reserva sigue vigente
            SV->>M: enviar(aviso de rechazo)
        end
        SV-->>API: pago rechazado
    else APROBADO
        SV->>BD: bloquear comprador, localidad, reserva y pago
        SV->>R: ahora(), con los bloqueos tomados
        SV->>SV: ¿se puede confirmar la reserva?
        alt sí: vigente, o vencida con cupo
            SV->>BD: pago APROBADO y reserva CONFIRMADA
            SV->>E: emitir(reserva), en la misma transacción
            SV->>BD: confirmar
            SV->>E: enviar(reserva_id)
            SV-->>API: pago aprobado
        else no: cancelada, evento iniciado, sin cupo, límite o descuento usado
            SV->>BD: pago APROBADO con el motivo y confirmar
            SV->>PP: reembolsar(referencia, monto), sin bloqueos
            alt la pasarela reembolsa
                SV->>BD: pago REEMBOLSADO
                SV->>M: enviar(aviso de reembolso)
                SV-->>API: pago reembolsado
            else el reembolso falla (DT-01)
                SV->>M: enviar(aviso para contactar a la pasarela)
                SV-->>API: pago aprobado, con el motivo
            end
        end
    end
    API-->>P: respuesta
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `alt` marca caminos alternativos y `opt`, uno que solo ocurre si se cumple la condición.

CU-07 usa este mismo caso de uso (`procesar_aprobacion_tardia`) cuando la pasarela le responde "aprobado" y la reserva ya no se puede confirmar de inmediato ([ADR-005](../../adr/ADR-005-integracion-pasarelas-mensajeria.md)): entra por la rama `APROBADO`.

**Correspondencia con el código:** `adaptadores/entrada/api/rutas_notificaciones_pago.py` y `nucleo/aplicacion/procesar_confirmacion_pago.py`.
