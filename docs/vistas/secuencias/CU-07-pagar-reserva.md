# Secuencia CU-07: Pagar reserva

Caso de uso primario ([drivers.md](../../drivers.md), sección 1.3). Fuente: [plan de CU-07](../../../specs/007-pagar-reserva/plan.md). Cubre el flujo básico (CU07-E01), los resultados rechazado y pendiente de la pasarela, las validaciones de la transacción 1 y el error técnico de la pasarela (P-02).

```mermaid
---
title: CU-07 Pagar reserva
---
sequenceDiagram
    actor C as Comprador
    participant A as Angular (comprador/)
    participant API as rutas_comprador (POST /pagos)
    participant PE as PagarReserva (puerto de entrada)
    participant SV as ServicioPagarReserva
    participant R as Reloj
    participant UT as UnidadDeTrabajoSQLAlchemy
    participant RR as RepositorioReservasSQL
    participant RP as RepositorioPagosSQL
    participant RE as RepositorioEventosSQL
    participant CF as ProcesarConfirmacionPago (CU-10)
    participant P as PasarelaSimuladaA o PasarelaSimuladaB (según PASARELA_PAGO)
    C->>A: pagar reserva
    A->>API: solicitud de pago (reserva_id)
    API->>PE: pagar(SolicitudPagarReserva)
    PE->>SV: (implementación)
    SV->>R: ahora()
    Note over SV,RP: T1: bloquear, validar y registrar el intento
    SV->>UT: abrir la transacción (with)
    SV->>RR: obtener_bloqueada(reserva_id)
    SV->>SV: ¿existe? ¿ya pagada? esta_vigente(ahora), venta_abierta(ahora)
    SV->>RP: tiene_pago_activo(reserva_id)
    alt reserva inexistente, pagada, vencida, venta cerrada o pago activo
        SV-->>API: ReservaNoEncontrada (404) / ReservaYaPagada, ReservaVencida, VentaCerrada o PagoPendiente (409)
        API-->>A: error con el mensaje
    else válida
        SV->>RP: agregar(Pago INICIADO)
        SV->>UT: confirmar()
        Note over SV,P: Sin transacción ni bloqueos mientras se espera a la pasarela
        SV->>P: iniciar_pago(SolicitudPago)
        alt la pasarela responde
            P-->>SV: ResultadoPago (APROBADO, RECHAZADO o PENDIENTE)
            Note over SV,RE: T2: guardar el resultado (localidad, reserva y pago, ADR-006)
            SV->>UT: abrir la transacción (with)
            opt APROBADO
                SV->>RE: obtener_localidad_bloqueada(localidad_id)
                SV->>RR: obtener_bloqueada(reserva_id)
                SV->>R: ahora(), con los bloqueos tomados
            end
            alt APROBADO y la reserva ya no se puede confirmar
                SV->>CF: sin guardar nada: procesar_aprobacion_tardia(pago_id, referencia)
                CF-->>SV: pago aprobado o reembolsado
            else cualquier otro caso
                SV->>RP: obtener_bloqueado(pago_id) y actualizar(pago)
                opt APROBADO
                    SV->>RR: reserva.confirmar() y actualizar(reserva)
                    Note over SV,RR: En la misma transacción se emiten las boletas (CU-08)
                end
                SV->>UT: confirmar()
            end
            SV-->>API: ResultadoPagarReserva
            API-->>A: 200 (un rechazo también responde 200)
            A-->>C: resultado
        else PasarelaNoDisponible (P-02 de CU-07)
            P-->>SV: PasarelaNoDisponible
            SV->>RP: T2: pago RECHAZADO, "error técnico de la pasarela"
            SV-->>API: PasarelaNoDisponible (se relanza)
            API-->>A: error con el mensaje
        end
    end
```

**Leyenda:** las flechas continuas son llamadas y las punteadas, respuestas; `alt` marca caminos alternativos y `opt`, uno que solo ocurre si se cumple la condición. T1 y T2 son las dos transacciones cortas del [ADR-006](../../adr/ADR-006-persistencia.md): entre ellas se llama a la pasarela sin sostener bloqueos. Los códigos HTTP son los de `adaptadores/entrada/api/errores.py`.

**Correspondencia con el código** (`main`, 09/12/2026): el servicio es `nucleo/aplicacion/pagar_reserva.py`; los repositorios y la unidad de trabajo, `adaptadores/salida/persistencia/repositorios_sql.py` y `unidad_trabajo.py`; las pasarelas, `adaptadores/salida/pasarelas/pasarela_simulada_a.py` y `pasarela_simulada_b.py`; la ruta, `POST /pagos` en `rutas_comprador.py`. `PasarelaNoDisponible` todavía no tiene fila en `errores.py` (hoy responde con el código por defecto, 400).
