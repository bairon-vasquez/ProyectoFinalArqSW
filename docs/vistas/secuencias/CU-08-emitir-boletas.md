# Secuencia CU-08: Emitir y enviar boletas

Plan: [specs/008-emitir-boletas/plan.md](../../../specs/008-emitir-boletas/plan.md). Está condicionado al [ADR-009](../../adr/ADR-009-libreria-qr.md), propuesto.

```mermaid
sequenceDiagram
    actor C as Comprador
    participant API as rutas_comprador
    participant Pagar as ServicioPagarReserva
    participant Emitir as ServicioEmitirBoletas
    participant BD as Persistencia
    participant P as PasarelaPago
    participant QR as GeneradorQR
    participant M as ServicioMensajeria

    C->>API: Pagar reserva
    API->>Pagar: pagar(solicitud)
    Pagar->>BD: Transacción 1: pago INICIADO
    Pagar->>P: iniciar_pago(solicitud)
    P-->>Pagar: APROBADO
    rect rgb(235, 235, 235)
        Note over Pagar,BD: Transacción 2
        Pagar->>BD: bloquear reserva y pago, guardar APROBADO y CONFIRMADA
        Pagar->>Emitir: emitir(reserva)
        loop una boleta por cupo, hasta 3 códigos cada una
            Emitir->>BD: agregar_boleta(boleta)
        end
        Pagar->>BD: confirmar
    end
    Pagar->>Emitir: enviar(reserva_id)
    Emitir->>BD: leer reserva, evento, comprador y boletas
    loop cada boleta
        Emitir->>QR: generar(codigo)
    end
    Emitir->>M: enviar(notificacion)
    Note over Emitir,M: Si el QR o el envío fallan, se registra y no se lanza
    Pagar-->>API: Pago aprobado
    API-->>C: Pago aprobado
```
