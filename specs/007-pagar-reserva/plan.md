# Plan: 007 Pagar reserva

Autor: Bairon Vásquez · Aprueba frente a la arquitectura: Sergio Velásquez · Revisa: Mariana García · Estado: aprobado (PR #17, 2026-12-03); formato de la plantilla el 04/12/2026, sin cambios de diseño

Spec: [spec.md](spec.md). Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Este plan solo usa los ADR, puertos, adaptadores y archivos que ya fijan los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Lo marcado *propuesta* lo confirma Sergio al aprobar el plan.

## Decisiones que aplican

| ADR | Qué aplica a este caso de uso |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | `PagarReserva` es un puerto de entrada que implementa `ServicioPagarReserva`; los adaptadores solo conocen el puerto y `arranque.py` entrega el servicio; el núcleo no importa adaptadores |
| [ADR-002](../../docs/adr/ADR-002-backend.md) | FastAPI y Pydantic solo en `rutas_comprador` y `esquemas`; las excepciones de dominio se traducen a HTTP en `errores.py` |
| [ADR-003](../../docs/adr/ADR-003-frontend.md) | La pantalla en `comprador/` informa el resultado y no decide reglas |
| [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) | Puerto `PasarelaPago` con `iniciar_pago`; dos adaptadores simulados elegidos por `PASARELA_PAGO`; resultado `APROBADO`, `RECHAZADO` o `PENDIENTE` |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | Dos transacciones cortas alrededor de la llamada a la pasarela; estado `INICIADO`; índice único parcial de pago activo por reserva; bloqueo de la reserva |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | La hora sale del puerto Reloj; con un `APROBADO` se pide otra vez en la transacción 2 |

## Componentes

| Componente | Archivo | Papel |
|---|---|---|
| Dominio `Pago` | `src/backend/nucleo/dominio/pago.py` | `Pago` y sus estados, `Pago.esta_activo()`, `SolicitudPago`, `ResultadoPago` |
| Dominio `Reserva` | `src/backend/nucleo/dominio/reserva.py` | `Reserva.esta_vigente(ahora)`, `Reserva.confirmar()` |
| Dominio `Evento` | `src/backend/nucleo/dominio/evento.py` | `Evento.venta_abierta(ahora)` |
| Excepciones de dominio | `src/backend/nucleo/dominio/excepciones.py` | Errores de la tabla de abajo |
| Puerto `PasarelaPago` | `src/backend/nucleo/puertos/salida/pasarela_pago.py` | `iniciar_pago(solicitud) -> ResultadoPago` |
| Puertos `RepositorioReservas`, `RepositorioPagos`, `UnidadDeTrabajo` | `src/backend/nucleo/puertos/salida/repositorios.py` | Leer y bloquear la reserva; guardar el intento y su resultado |
| Puerto `Reloj` | `src/backend/nucleo/puertos/salida/reloj.py` | Hora actual |
| Puerto de entrada `PagarReserva` y sus DTO | `src/backend/nucleo/puertos/entrada/pagar_reserva.py` | Interfaz que usa la API |
| Servicio `ServicioPagarReserva` | `src/backend/nucleo/aplicacion/pagar_reserva.py` | Orquesta el pago |
| Persistencia: modelos | `src/backend/adaptadores/salida/persistencia/modelos.py` | Modelo del pago |
| Persistencia: migración | `src/backend/adaptadores/salida/persistencia/migraciones/` | Tabla del pago e índice único parcial |
| Persistencia: mapeo | `src/backend/adaptadores/salida/persistencia/mapeadores.py` | Dominio ↔ modelo del pago |
| Persistencia: repositorios | `src/backend/adaptadores/salida/persistencia/repositorios_sql.py` | Repositorio de pagos y bloqueos |
| Persistencia: unidad de trabajo | `src/backend/adaptadores/salida/persistencia/unidad_trabajo.py` | Transacciones (la crea TEC-04) |
| Adaptador `PasarelaSimuladaA` | `src/backend/adaptadores/salida/pasarelas/pasarela_simulada_a.py` (*propuesta*) | Cobro simulado y su archivo de respuestas por documento |
| Adaptador `PasarelaSimuladaB` | `src/backend/adaptadores/salida/pasarelas/pasarela_simulada_b.py` (*propuesta*) | Igual que A, con su propio archivo de respuestas |
| Raíz de composición | `src/backend/arranque.py` | Conecta `PasarelaPago` con el adaptador de `PASARELA_PAGO` |
| API: esquemas | `src/backend/adaptadores/entrada/api/esquemas.py` | Esquemas de la solicitud y la respuesta del pago |
| API: errores | `src/backend/adaptadores/entrada/api/errores.py` | Excepciones de dominio a HTTP |
| API: ruta | `src/backend/adaptadores/entrada/api/rutas_comprador.py` | Endpoint de pago |
| Frontend | `src/frontend/src/app/comprador/` y `src/frontend/src/app/api/` | Pantalla de pago y cliente de la API |
| Script de datos | `src/backend/scripts/` | Compradores de prueba |

No se crean puertos ni adaptadores nuevos. Los puertos de mensajería y de QR no se usan en esta spec (CU-08 y CU-10).

**Errores de negocio y respuesta HTTP:**

Las excepciones viven en el dominio y las traduce `errores.py` ([estandares.md](../../docs/equipo/estandares.md)). Nombres y códigos son *propuesta*, que Sergio fija al aprobar el plan (Decisión: cada `plan.md` define la lista y Sergio la aprueba al revisarlo).

| Situación | Excepción de dominio (*propuesta*) | HTTP (*propuesta*) | Escenario |
|---|---|---|---|
| La reserva no existe | `ReservaNoEncontrada` | 404 | CU07-E11 |
| La reserva venció | `ReservaVencida` | 409 | CU07-E06, E07 |
| La venta del evento está cerrada | `VentaCerrada` | 409 | CU07-E08 |
| Hay un pago pendiente o en curso | `PagoPendiente` | 409 | CU07-E05, E09 |
| La reserva ya está pagada | `ReservaYaPagada` | 409 | CU07-E10 |

Un pago **rechazado** no es un error: es una respuesta válida con el estado `RECHAZADO` y su motivo.

**Adaptadores de pasarela:**

Las dos pasarelas implementan `iniciar_pago` con el mismo contrato y responden según el documento del comprador, con un archivo de respuestas propio. `PasarelaSimuladaA` genera referencias que empiezan por `A-` y `PasarelaSimuladaB` por `B-`. Al arrancar, cada una escribe en el registro `Pasarela activa: simulada_a` o `simulada_b`. Cambiar de una a otra es editar `PASARELA_PAGO` y reiniciar, sin tocar código (EAC-01, CU07-E12).

El script de datos (TEC-07) debe incluir compradores de prueba para los tres resultados y los mismos documentos en los archivos de respuestas de A y B.

**Frontend:** Pantalla de pago en `comprador/`: resumen de la reserva (monto y vencimiento), el aviso de tarifa general si el SIA no verificó al comprador (EAC-06) y botón para pagar. Muestra el resultado (aprobado, rechazado con su motivo, o pendiente con el aviso de esperar) y los errores de la tabla de errores con el mensaje que devuelve la API. No calcula montos ni valida plazos (checklist 3.4).

## Flujo

Diagrama de secuencia, también en [docs/vistas/secuencias/CU-07-pagar-reserva.md](../../docs/vistas/secuencias/CU-07-pagar-reserva.md).

Pasos de `PagarReserva`:

1. **Hora:** `ahora` del Reloj.
2. **Transacción 1:** bloquear la reserva; comprobar que existe, que no está pagada, que sigue vigente con `ahora`, que la venta del evento está abierta con `ahora` y que no tiene un pago activo; crear el pago en `INICIADO` con el monto de la reserva; confirmar.
3. **Sin transacción:** `PasarelaPago.iniciar_pago(solicitud)`. No se sostiene ningún bloqueo mientras se espera a la pasarela.
4. **Transacción 2:** bloquear el pago; guardar su resultado y su referencia. Si es `APROBADO`, bloquear antes la localidad y la reserva, y confirmar la reserva en la misma transacción. Con `RECHAZADO` o `PENDIENTE` la reserva sigue vigente.

   Con un `APROBADO`, T2 vuelve a pedir la hora, ya con los bloqueos tomados. Si la reserva venció o se anuló, o ya es la hora de inicio, no guarda nada y entrega la aprobación a `ProcesarConfirmacionPago` (CU-10, [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)).

5. Devolver el estado del pago.

Orden de bloqueos del ADR-006: comprador, evento, localidad, reserva y pago. Este caso de uso toma reserva y luego pago; con un resultado `APROBADO` toma antes la localidad (ajuste del 09/12/2026, T-07-25).

Defensa en la base: el índice único parcial de pago activo por reserva rechaza un segundo intento aunque el código fallara; el adaptador lo traduce a la excepción de pago activo.

```mermaid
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
    participant P as PasarelaSimuladaA o PasarelaSimuladaB (según PASARELA_PAGO)
    C->>A: pagar reserva
    A->>API: solicitud de pago (reserva_id)
    API->>PE: pagar(SolicitudPagarReserva)
    PE->>SV: (implementación)
    SV->>R: ahora() — una sola vez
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
            Note over SV,RP: T2: guardar el resultado (reserva antes que pago, ADR-006)
            SV->>UT: abrir la transacción (with)
            opt APROBADO
                SV->>RR: obtener_bloqueada(reserva_id)
            end
            SV->>RP: obtener_bloqueado(pago_id) y actualizar(pago)
            opt APROBADO
                SV->>RR: reserva.confirmar() y actualizar(reserva)
            end
            SV->>UT: confirmar()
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

## Fuera de alcance

- Resolver un pago pendiente, la confirmación tardía y el reembolso automático: CU-10.
- Consultar el estado de la reserva y del pago: CU-11. En esta spec la pantalla solo informa el resultado del intento.
- Emitir las boletas al aprobar el pago: CU-08, iteración 2 (spec P-01, DT-06).
- Los puertos de mensajería y de QR (CU-08 y CU-10).
- Los datos del medio de pago (por ejemplo, tarjeta): la respuesta de la pasarela simulada depende del documento del comprador de prueba.
- Diseño visual: no se evalúa.

---

## Anexo: dependencias y verificación

**Dependencias:**

| Depende de | Motivo |
|---|---|
| CU-06 | Sin reserva no hay qué pagar |
| TEC-01 | Estructura y puertos del núcleo |
| TEC-02 | Selección de la pasarela por `.env` |
| TEC-03 | Puerto Reloj y reloj controlable para E06 a E08 |
| TEC-04 | Persistencia, transacciones y el índice único parcial |
| TEC-05, TEC-06 | Esqueletos de la API y de Angular |
| TEC-07 | Compradores de prueba y archivos de respuestas |

**Verificación:**

- Regla de dependencia: los comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) devuelven vacío.
- EAC-01 (D6): `git diff --name-only HEAD` vacío tras cambiar la pasarela.
- Los escenarios de [spec.md](spec.md) se validan en [validacion.md](validacion.md). CU07-E06 a E08 usan el reloj controlable y CU07-E09 la concurrencia de EAC-05.

## Anexo: revisión frente a la arquitectura

Los ID de tarea que cita esta revisión son los anteriores a la conversión; la equivalencia está en [tasks.md](tasks.md).

Revisor: gerente de desarrollo (Sergio Velásquez) · Fecha: 27/11/2026 · Lista de criterios: [vista de desarrollo](../../docs/vistas/03-desarrollo.md), ADR y [checklist](../../docs/equipo/checklist-revision.md), grupo 3.

| Criterio | Resultado |
|---|---|
| Cita los ADR que aplican | Sí (001, 002, 003, 005, 006, 007) |
| Solo usa puertos, adaptadores y archivos de la vista de desarrollo; lo nuevo está marcado *propuesta* | Sí |
| Respeta la regla de dependencia (Pydantic, SQLAlchemy y FastAPI fuera del núcleo; DTO como `dataclass`) | Sí |
| El tiempo llega por el puerto `Reloj` o el plan justifica no usarlo | Sí: al recibir la solicitud y, con un `APROBADO`, otra vez en T2 |
| Errores: excepciones de dominio traducidas a HTTP solo en `errores.py` | Sí: 404 y 409, con `VentaCerrada` compartida con CU-06 |
| El frontend no contiene reglas de negocio | Sí |
| Respeta el orden de bloqueos del ADR-006 | Sí: localidad (solo al confirmar), reserva y pago |

**Observaciones:**

| ID | Observación |
|---|---|
| O-01 | **Boletas en la iteración 1 (spec P-01).** El ADR-006 pide confirmar la reserva y emitir las boletas en la misma transacción. Recomendación: en la iteración 1, T2 confirma la reserva sin emitir boletas; cuando exista CU-08, `EmitirBoletas` se llama **dentro de esa misma T2**, sin cambiar el resto del diseño. La diferencia temporal se registra como deuda técnica en [arquitectura.md](../../docs/arquitectura.md), sección 9. La otra opción, adelantar CU-08 a la iteración 1, es decisión de la planeación (acta, riesgo nuevo). |
| O-02 | El cupo cuenta como **boletas pagadas** la cantidad de las reservas `CONFIRMADA`, no las filas de `Boleta`. Así el cálculo funciona en la iteración 1, cuando CU-07 confirma reservas sin emitir boletas (CU-08 es de la iteración 2), y sigue igual después (ver O-02 de CU-05). |
| O-03 | Si la reserva vence mientras se espera a la pasarela, T2 usa la `ahora` tomada al inicio, así que el pago aprobado confirma la reserva: el plazo se evalúa al momento de la solicitud. Con las pasarelas simuladas la espera es inmediata; se acepta y se documenta en el plan. |
| O-04 | Agregar TEC-01 a las dependencias. |

**Dictamen:** **aprobar con cambios menores**; O-01 necesita una decisión del equipo antes de implementar T-07-02.

**Aprobación:** aprobado por Sergio Velásquez en el PR #17 (2026-12-03). O-01 quedó resuelto en la spec (P-01) y registrado como DT-06 en `arquitectura.md`.
