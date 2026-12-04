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
    participant UT as UnidadDeTrabajoSQLAlchemy
    participant BD as RepositorioCompradoresSQL · RepositorioEventosSQL · RepositorioReservasSQL
    C->>A: localidad, cantidad, documento, correo, celular
    A->>API: solicitud de reserva
    API->>PE: reservar(SolicitudReserva)
    PE->>SV: (implementación)
    SV->>R: ahora()
    opt cantidad fuera de 1 a 4
        SV-->>API: CantidadInvalida
        API-->>A: 422 con el mensaje
    end
    SV->>S: consultar_tipo_publico(documento)
    alt SIA responde
        S-->>SV: TipoPublico
    else SIA sin respuesta o documento no encontrado (S-05)
        S-->>SV: excepción de dominio
        SV->>SV: tarifa general + aviso
    end
    SV->>UT: abrir la transacción (with)
    SV->>BD: obtener_o_crear_bloqueado(comprador)
    SV->>BD: obtener_localidad_bloqueada(localidad_id)
    SV->>SV: evento PUBLICADO y venta_abierta(ahora)
    opt localidad inexistente, evento no publicado o venta cerrada
        SV-->>API: LocalidadNoEncontrada (404) / EventoNoDisponible o VentaCerrada (409)
        API-->>A: error con el mensaje
    end
    SV->>BD: contar_boletas_del_comprador(documento, evento_id, ahora)
    SV->>BD: contar_boletas_ocupadas([localidad_id], ahora)
    alt pasa de 4 boletas o no hay cupo
        SV-->>API: LimiteBoletasExcedido / CupoAgotado
        API-->>A: 409 con el mensaje
    else cabe
        SV->>BD: tiene_descuento_en_evento(documento, evento_id, ahora)
        SV->>SV: crear Reserva (monto, vence_en = ahora + 10 min)
        SV->>BD: agregar(reserva)
        SV->>UT: confirmar()
        SV-->>API: ReservaCreada (monto, vence_en, aviso)
        API-->>A: respuesta
        A-->>C: resumen de la reserva
    end
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `alt` marca caminos alternativos y `opt`, uno que solo ocurre si se cumple la condición. Los bloqueos se toman en el orden del [ADR-006](../../adr/ADR-006-persistencia.md): comprador y luego localidad. Los códigos HTTP son los de `adaptadores/entrada/api/errores.py`.

**Correspondencia con el código** (`main`, 04/12/2026): el servicio es `nucleo/aplicacion/reservar_boletas.py`; los repositorios y la unidad de trabajo, `adaptadores/salida/persistencia/repositorios_sql.py` y `unidad_trabajo.py`; `arranque.py` crea un `ServicioReservarBoletas` con su propia unidad de trabajo en cada solicitud (`ReservarBoletasPorSolicitud`). La ruta HTTP de la reserva la agrega T-06-18.
