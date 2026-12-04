# Secuencia CU-07: Pagar reserva

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-07](../../../specs/007-pagar-reserva/plan.md). Cubre el flujo básico (CU07-E01) y los resultados rechazado y pendiente de la pasarela.

```mermaid
---
title: CU-07 Pagar reserva
---
sequenceDiagram
    actor C as Comprador
    participant A as Angular (comprador/)
    participant API as rutas_comprador
    participant CU as PagarReserva
    participant R as Reloj
    participant BD as Repositorios + UnidadDeTrabajo
    participant P as PasarelaPago (adaptador activo)
    C->>A: pagar reserva
    A->>API: solicitud de pago
    API->>CU: pagar(reserva)
    CU->>R: hora actual
    CU->>BD: T1: bloquear reserva, validar, crear pago INICIADO
    CU->>P: iniciar_pago(solicitud)
    P-->>CU: ResultadoPago (aprobado, rechazado o pendiente)
    CU->>BD: T2: guardar resultado (si aprobado, confirmar reserva)
    CU-->>API: estado del pago
    API-->>A: respuesta
    A-->>C: resultado
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas. T1 y T2 son las dos transacciones cortas del [ADR-006](../../adr/ADR-006-persistencia.md): entre ellas se llama a la pasarela sin sostener bloqueos.
