# Vista de procesos

Qué se ejecuta a la vez, qué lo dispara y cómo se evita que dos operaciones se estorben. Complementa la [vista de desarrollo](03-desarrollo.md) (qué piezas hay) y el [ADR-006](../adr/ADR-006-persistencia.md) (por qué se bloquea así).

## 1. Procesos e hilos

```mermaid
flowchart TB
    subgraph NAV["Navegador"]
        SPA["Aplicación Angular<br/>(comprador/ y admin/)"]
    end
    PAS["Pasarela de pago<br/>(notificación simulada)"]
    subgraph API["Proceso del backend: uvicorn, uno solo"]
        HTTP["Hilos de atención HTTP<br/>una solicitud por hilo"]
        TAREA["Tarea periódica<br/>tarea_vencimiento, cada 30 s"]
        NUCLEO["Núcleo<br/>un servicio nuevo por solicitud o por ciclo"]
        HTTP --> NUCLEO
        TAREA --> NUCLEO
    end
    BD[("Proceso de PostgreSQL<br/>transacciones y bloqueos de fila")]
    SPA -- "HTTP / JSON" --> HTTP
    PAS -- "POST /notificaciones/pagos" --> HTTP
    NUCLEO -- "SQL" --> BD
```

- **Solicitudes HTTP.** Varias se atienden a la vez, cada una en su hilo. `arranque.py` crea un servicio nuevo por solicitud, con su propia unidad de trabajo y su sesión de base de datos: dos solicitudes no comparten estado en memoria.
- **Vencimiento (CU-09).** Una tarea asíncrona que arranca y se detiene con la aplicación llama a `VencerReservas` cada 30 segundos, en otro hilo para no frenar la API. Si un ciclo falla, se registra y sigue el siguiente. Los 30 segundos son tiempo real; qué reservas vencieron lo decide el puerto `Reloj` ([ADR-007](../adr/ADR-007-reloj-como-puerto.md)).
- **Un solo proceso del backend.** `RelojControlable` guarda la hora en memoria: con varios procesos, cada uno tendría la suya y la tarea de vencimiento correría en todos.

## 2. Qué dispara cada caso de uso

| Disparador | Casos de uso |
|---|---|
| El organizador, desde `admin/` | CU-01 Registrar, CU-02 Editar, CU-03 Publicar, CU-04 Cancelar |
| El comprador, desde `comprador/` | CU-05 Cartelera, CU-06 Reservar, CU-07 Pagar, CU-11 Consultar la reserva |
| La pasarela, con una notificación | CU-10 Procesar la confirmación |
| La tarea periódica | CU-09 Vencer reservas |
| Otro caso de uso | CU-08 Emitir boletas (lo llaman CU-07 y CU-10); CU-10 también recibe de CU-07 un aprobado que llega tarde |

## 3. Concurrencia

La coordinación entre hilos la hace la base de datos con bloqueos de fila (`SELECT ... FOR UPDATE`); el backend no usa candados en memoria. Todos toman los bloqueos en el mismo orden, para no bloquearse entre sí:

**comprador → evento → localidad → reserva → pago**

| Operación | Filas que bloquea, en orden |
|---|---|
| CU-02 Editar y CU-03 Publicar | evento → sus localidades |
| CU-06 Reservar | comprador → localidad |
| CU-07, registrar el intento | reserva |
| CU-07, guardar un aprobado | localidad → reserva → pago |
| CU-07, guardar un rechazado o pendiente | pago |
| CU-08, leer los datos para enviar | reserva |
| CU-09 Vencer (una transacción por reserva) | reserva → pago |
| CU-10, aprobado | comprador → localidad → reserva → pago |
| CU-10, rechazado | reserva → pago |
| CU-04 Cancelar | evento → sus localidades → sus reservas → sus pagos |
| CU-04 y CU-10, marcar un reembolso | reserva y pago, o solo pago |

CU-05 Cartelera y CU-11 Consultar la reserva solo leen: no bloquean filas.

**Los sistemas externos se llaman sin bloqueos.** La pasarela, la mensajería, el SIA y el generador de QR se usan antes de abrir la transacción o después de confirmarla. Por eso un pago pasa por dos transacciones cortas alrededor de la llamada a la pasarela.

## 4. Situaciones que compiten

| Situación | Cómo se resuelve |
|---|---|
| Varias compras por el último cupo | Esperan el bloqueo de la localidad y cuentan el cupo una por una (EAC-03) |
| Dos publicaciones del mismo evento, o publicar mientras se edita | El bloqueo del evento las pone una tras otra |
| Dos intentos de pagar la misma reserva | El bloqueo de la reserva y un índice único de pago activo: solo uno cobra (EAC-05) |
| Un pago aprobado justo cuando vence la reserva | CU-07 bloquea la localidad antes de confirmar; si ya venció, decide CU-10 |
| La misma notificación llega dos veces | CU-10 vuelve a leer el pago bloqueado: si ya no está pendiente, no hace nada |
| Se cancela el evento mientras alguien compra | La cancelación bloquea el evento y sus localidades: la compra termina antes o se rechaza |
| El proceso se cae entre las dos transacciones de un pago | El pago queda `INICIADO` y CU-09 lo rechaza al vencer la reserva (DT-02) |

## 5. Secuencias

Las de los casos de uso primarios están en [secuencias/](secuencias/): [CU-04](secuencias/CU-04-cancelar-evento.md), [CU-06](secuencias/CU-06-reservar-boletas.md), [CU-07](secuencias/CU-07-pagar-reserva.md), [CU-08](secuencias/CU-08-emitir-boletas.md), [CU-09](secuencias/CU-09-vencer-reservas.md) y [CU-10](secuencias/CU-10-procesar-confirmacion.md).
