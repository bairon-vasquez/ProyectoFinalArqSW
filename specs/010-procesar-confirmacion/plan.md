# Plan: 010 Procesar la confirmación de la pasarela

Autor: Sergio Velásquez · Aprueba frente a la arquitectura: Sergio Velásquez · Estado: aprobado (08/12/2026) · Iteración 2 · Issue #31

Spec: [spec.md](spec.md). Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Lo marcado *propuesta* quedó aprobado con este plan.

## Decisiones que aplican

- **[ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md):** `ProcesarConfirmacionPago` es un puerto de entrada que implementa `ServicioProcesarConfirmacionPago`.
- **[ADR-002](../../docs/adr/ADR-002-backend.md):** las excepciones de dominio se traducen a HTTP solo en `errores.py`.
- **[ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md):** un único endpoint de notificaciones que traduce con `PasarelaPago.interpretar_notificacion` y llama a CU-10; `reembolsar`; notificación idempotente. Ajuste del 08/12/2026: la respuesta aprobada tardía, y la que llega desde la hora de inicio, las aplica CU-10, y CU-07 depende de él.
- **[ADR-006](../../docs/adr/ADR-006-persistencia.md):** bloqueos en el orden comprador → evento → localidad → reserva → pago; ningún sistema externo con filas bloqueadas; se relee el estado con el bloqueo tomado; las boletas se insertan en la transacción que confirma.
- **[ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md):** la hora viene siempre del puerto `Reloj`.
- **[arquitectura.md](../../docs/arquitectura.md):** DT-01 y DT-02.
- **[Vista de desarrollo](../../docs/vistas/03-desarrollo.md):** nombres del puerto, del servicio y de `rutas_notificaciones_pago`. **[Vista lógica](../../docs/vistas/01-logica.md):** estados de `Reserva` y `Pago`.

## Componentes

No se crean puertos de salida ni carpetas. No hay migración: los estados y la referencia `UNIQUE` ya existen. Las rutas parten de `src/backend/`.

**Núcleo**

- `nucleo/dominio/pago.py`: `ResultadoReembolso` y `Pago.reembolsar()`, solo desde `APROBADO`. Se comparten con el [plan de CU-04](../004-cancelar-evento/plan.md) (PR #244): los crea quien integre primero.
- `nucleo/dominio/excepciones.py`: `PagoNoEncontrado` y `NotificacionInvalida` (*propuesta*).
- `nucleo/puertos/salida/pasarela_pago.py`: `interpretar_notificacion(datos) -> ResultadoPago` y `reembolsar(referencia, monto) -> ResultadoReembolso`, que lanza `PasarelaNoDisponible` si no hay respuesta.
- `nucleo/puertos/salida/repositorios.py`: lecturas sin bloqueo, para saber qué filas bloquear después (*propuesta* de nombres): `RepositorioPagos.obtener(pago_id)`, `RepositorioPagos.obtener_por_referencia(referencia)` y `RepositorioReservas.obtener(reserva_id)`.
- `nucleo/puertos/entrada/procesar_confirmacion_pago.py` (*propuesta*; es la forma de la llamada que el ADR-005 deja a este plan), con su DTO de salida:
  - `procesar_notificacion(resultado)`: para el endpoint. Busca el pago por referencia y solo actúa si está `PENDIENTE`.
  - `procesar_aprobacion_tardia(pago_id, referencia)`: para CU-07. Solo actúa si el pago está `INICIADO`, o `RECHAZADO` con "sin respuesta de la pasarela". La referencia llega por parámetro porque ese pago todavía no la tiene guardada.
- `nucleo/aplicacion/procesar_confirmacion_pago.py`: `ServicioProcesarConfirmacionPago`. Recibe `UnidadDeTrabajo`, los repositorios de eventos, compradores, reservas y pagos, `PasarelaPago`, `ServicioMensajeria`, `Reloj` y `EmitirBoletas`.
- `nucleo/aplicacion/pagar_reserva.py`: recibe además `ProcesarConfirmacionPago` (ver "Cambio en CU-07").

**Adaptadores**

- `adaptadores/salida/pasarelas/pasarela_simulada_a.py` y `_b.py`: los dos métodos nuevos. `reembolsar` siempre aprueba (DT-01). La notificación simulada es `{"referencia": "...", "estado": "aprobado" | "rechazado" | "pendiente", "motivo": "..."}`, con `motivo` opcional (*propuesta*). Una referencia ausente o un estado desconocido lanzan `NotificacionInvalida`.
- `adaptadores/salida/persistencia/repositorios_sql.py`: las lecturas nuevas.
- `adaptadores/entrada/api/rutas_notificaciones_pago.py`: `POST /notificaciones/pagos` (*propuesta*). Pasa el cuerpo a `interpretar_notificacion` y el resultado a CU-10; responde 200 con lo que pasó.
- `adaptadores/entrada/api/errores.py`: `PagoNoEncontrado` 404 y `NotificacionInvalida` 422. `EmisionFallida` (500) la entrega CU-08 (T-08-20).
- `adaptadores/entrada/api/aplicacion.py`: parámetro opcional para registrar la ruta.

**Composición y frontend**

- `arranque.py`: `crear_procesar_confirmacion`, con un servicio por solicitud y una misma unidad de trabajo para él y para `ServicioEmitirBoletas`; `crear_pagar_reserva` entrega CU-10 a CU-07.
- `src/frontend/src/app/comprador/pagar-reserva/`: textos para los dos resultados nuevos de CU-07 (*propuesta*).

## Reglas del servicio

**Notificación**

| Llega | Efecto |
|---|---|
| Referencia desconocida | `PagoNoEncontrado`, sin cambios (E13) |
| Pago que no está `PENDIENTE` | Nada (E09, E10) |
| "pendiente" | Nada (E12) |
| "rechazado" | El pago queda rechazado con su motivo. Se avisa solo si la reserva sigue vigente (E02, E03) |
| "aprobado" | Regla de aprobación |

**Regla de aprobación** (la misma para los dos métodos)

1. Lectura sin bloqueo del pago y su reserva.
2. Transacción: bloquea comprador, localidad, reserva y pago, en ese orden, y **relee** el estado del pago.
3. Con la hora del Reloj, hay reembolso si se cumple alguna de estas, en este orden:
   - la reserva está `ANULADA` o el evento `CANCELADO` (E07, E20);
   - ya es la hora de inicio (E06);
   - la reserva venció y el comprador pasaría de 4 boletas (E08);
   - la reserva venció y no hay cupo (E05, E11);
   - la reserva venció, tiene descuento y el comprador ya lo usó en el evento (E21).
4. Sin motivo de reembolso: pago `APROBADO`, reserva `CONFIRMADA` y `emitir(reserva)`; confirmar; después `enviar(reserva_id)`. Si `emitir` falla, se revierte todo (E18).

Una reserva vigente ya cuenta en el cupo, en el límite y en el descuento, por eso esas tres condiciones solo se miran si venció.

**Reembolso** (sin bloqueos mientras se llama a la pasarela)

1. En la transacción de la regla se guarda el pago `APROBADO` con su referencia y se confirma. La reserva no cambia. Desde aquí una notificación repetida no hace nada.
2. Se llama a `reembolsar(referencia, monto)`.
3. Si se aprueba, otra transacción corta deja el pago `REEMBOLSADO` y se avisa con evento, motivo, monto y referencia (E05).
4. Si se rechaza o no hay respuesta, se registra, el pago queda `APROBADO`, no se reintenta y se avisa que contacte a la pasarela (E14).

Un aviso que falla se registra y no se reintenta (E17).

## Cambio en CU-07

Hoy `ServicioPagarReserva` guarda un "aprobado" sin releer nada: confirma una reserva vencida sin revisar el cupo, y en una reserva anulada produce un error interno.

- Al recibir `APROBADO`, en la transacción 2 bloquea la reserva y vuelve a pedir la hora al Reloj.
- **Reserva vigente y antes de la hora de inicio:** como hoy (confirmar, y las boletas que agrega T-08-07).
- **Reserva vencida o anulada, o ya es la hora de inicio (CU10-E22):** no guarda nada y, ya sin bloqueos, llama a `procesar_aprobacion_tardia(pago_id, referencia)`.
- **Reserva anulada (D-13 de CU-04):** por ese camino el pago se reembolsa y se avisa al comprador (CU10-E20). No se llama a `confirmar()` y no hay error interno.
- **"pendiente" o "rechazado" tardíos:** sin cambios. Se guarda la respuesta y la reserva no vuelve a estar vigente (CU09-E16). No hace falta un escenario nuevo; se valida con CU-10.

Respuesta de CU-07 al comprador (*propuesta*; la spec no la fija):

| Qué hizo CU-10 | Estado devuelto | Pantalla |
|---|---|---|
| Confirmó la reserva | `APROBADO` sin motivo | La actual |
| Reembolsó | `REEMBOLSADO` con el motivo | "Tu pago se reembolsó: <motivo>" |
| El reembolso falló | `APROBADO` con motivo | "No se pudo confirmar tu reserva ni reembolsar el pago. Contacta a la pasarela." y la referencia |

La spec de CU-07 se actualiza en el mismo commit que este cambio.

## Flujo

```mermaid
sequenceDiagram
    participant P as Pasarela
    participant API as rutas_notificaciones_pago
    participant Pasarela as PasarelaPago
    participant Pagar as ServicioPagarReserva
    participant S as ServicioProcesarConfirmacionPago
    participant DB as Repositorios (UnidadDeTrabajo)
    participant E as EmitirBoletas
    participant M as ServicioMensajeria

    alt notificación
        P->>API: POST /notificaciones/pagos
        API->>Pasarela: interpretar_notificacion(datos)
        API->>S: procesar_notificacion(resultado)
    else respuesta aprobada tardía o reserva anulada
        Pagar->>S: procesar_aprobacion_tardia(pago_id, referencia)
    end
    S->>DB: leer pago y reserva
    S->>DB: bloquear comprador, localidad, reserva y pago
    alt el pago ya no se puede procesar
        S->>DB: sin cambios
    else se confirma
        S->>DB: pago APROBADO, reserva CONFIRMADA
        S->>E: emitir(reserva)
        S->>DB: confirmar
        S->>E: enviar(reserva_id)
    else hay motivo de reembolso
        S->>DB: pago APROBADO, confirmar
        S->>Pasarela: reembolsar(referencia, monto)
        opt reembolso aprobado
            S->>DB: pago REEMBOLSADO, confirmar
        end
        S->>M: enviar(aviso)
    end
```

El diagrama no muestra el rechazo, que solo guarda el pago y avisa.

## Dependencias

| Necesita | De dónde | Estado (08/12/2026) |
|---|---|---|
| `EmitirBoletas` y su servicio | CU-08, T-08-05 y T-08-06 | Integrado |
| Adaptadores de mensajería y QR conectados en `arranque.py` | CU-08, T-08-18 | **Pendiente**: sin ella el backend no puede armar el servicio |
| Boletas al pagar, en `pagar_reserva.py` y `arranque.py` | CU-08, T-08-07 y T-08-19 | **Pendiente**: tocan los mismos archivos que el cambio en CU-07 |
| `EmisionFallida` en `errores.py` | CU-08, T-08-20 | Pendiente |
| `ResultadoReembolso` y `reembolsar` | Compartido con CU-04 | Sin implementar |
| Evento cancelado y reservas anuladas | CU-04 | Pendiente: CU10-E07 y E20 se validan preparando el estado en la base |

El núcleo, las pasarelas y la persistencia se pueden construir ya. La conexión en `arranque.py` y el cambio en CU-07 esperan a T-08-07, 18 y 19. Este plan no implementa tareas de CU-08.

## Verificación

- **E01 a E09, E12, E13, E19 a E22:** contra la API y la base reales, con `RELOJ=controlable`.
- **E10 y E11:** solicitudes simultáneas reales.
- **E14, E17 y E18:** con dobles que fuerzan el fallo (pasarela, mensajería y código de boleta).
- **E15 y E16:** como los describe la spec; `git diff --name-only HEAD` vacío al cambiar de pasarela.
- **CU09-E09, E15 y E16 y D-13 de CU-04:** se validan aquí.

## Riesgo que se acepta

Si el proceso se cae entre guardar el pago `APROBADO` y reembolsar, el pago queda aprobado, sin boletas y sin reembolso, y se resuelve a mano. Es el costo de no llamar a la pasarela con filas bloqueadas (ADR-006).

## Fuera de alcance

- Lo que excluye la [spec](spec.md#fuera-de-alcance).
- Cancelar el evento y distinguir en CU-07 la reserva anulada de la vencida antes de pagar (D-08): CU-04.
- Los avisos pendientes de CU-09 (T-09-11 y T-09-12).
- Reintentar reembolsos o avisos.
