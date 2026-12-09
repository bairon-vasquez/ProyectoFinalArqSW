# Plan: 009 Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Aprueba frente a la arquitectura: Sergio Velásquez · Estado: aprobado (08/12/2026) · Iteración 2 · Issue #30

Spec: [spec.md](spec.md). Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Lo marcado *propuesta* se aprueba con este plan.

## Decisiones que aplican

- **[ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md):** `VencerReservas` es un puerto de entrada que implementa `ServicioVencerReservas`; la tarea periódica es un adaptador de entrada.
- **[ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md):** el aviso sale por `ServicioMensajeria`. Su ajuste del 08/12/2026 (PR #230) asigna a CU-10 la respuesta aprobada tardía.
- **[ADR-006](../../docs/adr/ADR-006-persistencia.md):** bloqueos en el orden reserva → pago; el cupo se calcula, no se guarda; la base nunca decide la hora.
- **[ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md):** V3, tarea cada 30 segundos reales más evaluación al consultar o pagar; la hora siempre viene del puerto `Reloj`.
- **[arquitectura.md](../../docs/arquitectura.md):** DT-02, que la [D-14 de CU-04](../004-cancelar-evento/spec.md) extiende a las reservas anuladas.
- **[Vista de desarrollo](../../docs/vistas/03-desarrollo.md):** nombres de puertos y servicios. **[Vista lógica](../../docs/vistas/01-logica.md):** estados de `Reserva` y `Pago`.

## Componentes

No se crean puertos de salida ni carpetas nuevas. No hay migración: el esquema ya admite `VENCIDA`. Las rutas parten de `src/backend/`.

**Ya existe y no cambia**

La evaluación al consultar o pagar está construida: `Reserva.esta_vigente(ahora)`, los conteos del cupo y `ServicioPagarReserva` ya descartan una reserva vencida. CU09-E02 a E05, E12 y E13 solo necesitan validación en esa parte, y el reloj se adelanta con `rutas_demo.py`.

**Núcleo**

- `nucleo/dominio/reserva.py`: `Reserva.vencer(ahora)`, que pasa de `VIGENTE` a `VENCIDA` solo si ya llegó `vence_en`.
- `nucleo/dominio/pago.py`: `Pago.rechazar_sin_respuesta()`, solo desde `INICIADO`, con el motivo "sin respuesta de la pasarela" (*propuesta*).
- `nucleo/puertos/salida/repositorios.py`: métodos nuevos en puertos que ya existen (*propuesta*).
  - `RepositorioReservas.listar_por_vencer(ahora)`: identificadores, sin bloqueo, de las reservas con `vence_en <= ahora` que estén `VIGENTE`, o `ANULADA` con un pago `INICIADO` (D-14).
  - `RepositorioPagos.obtener_iniciado_bloqueado(reserva_id)`: el pago `INICIADO` de la reserva, si lo hay.
  - `RepositorioCompradores.obtener(documento)`: lo agrega CU-08 (T-08-04); aquí solo se usa.
- `nucleo/puertos/entrada/vencer_reservas.py`: `VencerReservas.vencer()`, con un DTO de salida con las reservas vencidas.
- `nucleo/aplicacion/vencer_reservas.py`: `ServicioVencerReservas`. Recibe `UnidadDeTrabajo`, los repositorios de reservas, pagos y compradores, `ServicioMensajeria` y `Reloj`.

**Adaptadores**

- `adaptadores/salida/persistencia/repositorios_sql.py`: los dos métodos nuevos.
- `adaptadores/entrada/tarea_vencimiento.py` (*propuesta* de nombre; la vista solo dice "en `adaptadores/entrada/`"): llama a `vencer()` cada 30 segundos, fuera del hilo que atiende la API. Si un ciclo falla, lo registra y sigue con el siguiente. El intervalo es fijo, sin variable nueva en el `.env`.
- `adaptadores/entrada/api/aplicacion.py`: parámetro opcional `vencer_reservas`; si llega, la tarea arranca y se detiene con la aplicación.

**Composición**

- `arranque.py`: `crear_vencer_reservas`, con un servicio nuevo en cada ciclo, y entrega del puerto a `crear_aplicacion`.

**Documentos**

- Vista de desarrollo: agregar `tarea_vencimiento.py` al árbol.

**Sin cambios:** API HTTP, frontend, `cargar_datos.py` y `ServicioPagarReserva`.

## Reglas del servicio

- La hora se pide al `Reloj` una vez por ciclo.
- Cada reserva se vence en **su propia transacción**: así un fallo no detiene a las demás.
- Con la reserva bloqueada se vuelve a comprobar su estado y que ya llegó `vence_en`. Una `VIGENTE` pasa a `VENCIDA`; una `ANULADA` no cambia de estado (CU09-E17); en cualquier otro estado no se hace nada (CU09-E06, E11).
- Un pago `PENDIENTE` o `RECHAZADO` no se toca (CU09-E07, E08). Solo se rechaza el `INICIADO` (CU09-E10, E17).
- El aviso se envía **después de confirmar** y solo si había un pago `INICIADO`. Un fallo del envío se registra y no se reintenta (CU09-E14).
- Texto del aviso: la reserva venció, no se emitieron boletas y, si hubo cobro, hay que contactar a la pasarela (P-02). Asunto: "Tu reserva venció: <nombre del evento>" (*propuesta*).

## Flujo

```mermaid
sequenceDiagram
    participant T as tarea_vencimiento
    participant S as ServicioVencerReservas
    participant R as Reloj
    participant DB as Repositorios (UnidadDeTrabajo)
    participant M as ServicioMensajeria
    T->>S: vencer() (cada 30 s)
    S->>R: ahora()
    S->>DB: listar_por_vencer(ahora)
    loop cada reserva, en su transacción
        S->>DB: obtener_bloqueada(reserva)
        alt ya venció y está VIGENTE o ANULADA
            opt está VIGENTE
                S->>DB: guardar reserva VENCIDA
            end
            S->>DB: obtener_iniciado_bloqueado(reserva)
            opt hay pago INICIADO
                S->>DB: guardar pago RECHAZADO
                S->>DB: obtener comprador
            end
            S->>DB: confirmar
            opt había pago INICIADO
                S->>M: enviar(aviso)
            end
        end
    end
```

## Dependencias

| Necesita | De dónde | Estado |
|---|---|---|
| Reservas y pagos | CU-06 y CU-07 | Integrado |
| Reservas `ANULADA` | CU-04 las produce; el estado ya existe en el dominio | CU-04 pendiente: CU09-E17 se valida preparando el estado en la base |
| `RepositorioCompradores.obtener` | CU-08, T-08-04 y T-08-11 | Pendiente |
| Adaptadores de mensajería conectados en `arranque.py` | CU-08, T-08-15 a T-08-18 | Pendiente |

El vencimiento sin aviso se construye y se conecta antes; el aviso espera a CU-08. Hasta entonces, un pago sin respuesta se rechaza sin avisar y ese aviso no se envía después.

## Escenarios que no se implementan aquí

| Escenario | Qué pasa |
|---|---|
| CU09-E09 | CU-09 solo garantiza que el pago siga `PENDIENTE`; procesar la confirmación es CU-10 |
| CU09-E15 | **La regla se implementa en CU-10 y se valida allí** |
| CU09-E16 | **La regla se implementa en CU-10 y se valida allí** |

CU-09 no tiene tareas que cambien el código de CU-07.

## Fuera de alcance

- Procesar la confirmación de la pasarela y reembolsar: CU-10.
- Anular las reservas de un evento cancelado: CU-04.
- Consultar el estado de la reserva: CU-11.

## Preguntas abiertas

**Decidido el 08/12/2026 (Sergio Velásquez):** una respuesta "aprobado" posterior al vencimiento es una confirmación tardía (RN-07). La aplica CU-10 y CU-07 depende de ella ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md), PR #230). CU09-E15 y E16 se implementan y validan en CU-10 (su spec los recoge en CU10-E19 y E20 solo para "aprobado").

**Riesgo hasta que exista CU-10:** `ServicioPagarReserva` guarda la respuesta de la pasarela sin releer el pago. Un "aprobado" tardío sobrescribe el rechazo de CU-09 y confirma la reserva aunque su cupo ya se haya vendido.

**Para el plan de CU-10:** el ajuste del ADR-005 y la spec de CU-10 solo cubren "aprobado"; ningún escenario de CU-10 recoge todavía CU09-E16. Hay que comprobarlo allí: hoy CU-07 guardaría un "pendiente" o "rechazado" tardío encima del rechazo, sin devolver la reserva a vigente, que es lo que pide el escenario.
