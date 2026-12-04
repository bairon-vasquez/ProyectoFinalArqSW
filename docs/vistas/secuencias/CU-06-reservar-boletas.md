# Secuencia CU-06: Reservar boletas

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-06](../../../specs/006-reservar-boletas/plan.md). Cubre el flujo básico (CU06-E01) y los puntos donde se aplican el máximo de 4 boletas, el cupo y el SIA sin respuesta.

```mermaid
---
title: CU-06 Reservar boletas
---
sequenceDiagram
    actor C as Comprador
    participant A as Angular (comprador/)
    participant API as rutas_comprador
    participant PE as ReservarBoletas (puerto de entrada)
    participant SV as ServicioReservarBoletas
    participant R as Reloj
    participant S as ConsultaSIA (SIASimulado)
    participant BD as Repositorios + UnidadDeTrabajo
    C->>A: localidad, cantidad, documento, correo, celular
    A->>API: solicitud de reserva
    API->>PE: reservar(SolicitudReserva)
    PE->>SV: (implementación)
    SV->>R: ahora()
    SV->>S: consultar_tipo_publico(documento)
    alt SIA responde
        S-->>SV: TipoPublico
    else SIA sin respuesta o documento no encontrado (S-05)
        S-->>SV: excepción de dominio
        SV->>SV: tarifa general + aviso
    end
    SV->>BD: obtener_o_crear_bloqueado(comprador)
    SV->>BD: obtener_localidad_bloqueada(localidad_id)
    SV->>SV: evento PUBLICADO y venta_abierta(ahora)
    SV->>BD: contar_boletas_del_comprador(documento, evento_id, ahora)
    SV->>BD: contar_boletas_ocupadas([localidad_id], ahora)
    alt pasa de 4 boletas o no hay cupo
        SV-->>API: LimiteBoletasExcedido / CupoAgotado
        API-->>A: 409 con el mensaje
    else cabe
        SV->>BD: tiene_descuento_en_evento(documento, evento_id, ahora)
        SV->>SV: crear Reserva (monto, vence_en = ahora + 10 min)
        SV->>BD: agregar(reserva) y confirmar
        SV-->>API: ReservaCreada (monto, vence_en, aviso)
        API-->>A: respuesta
        A-->>C: resumen de la reserva
    end
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `alt` marca caminos alternativos. Los bloqueos se toman en el orden del [ADR-006](../../adr/ADR-006-persistencia.md): comprador y luego localidad.
