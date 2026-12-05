# Vista lógica: modelo de dominio

Autor: Sergio Velásquez (gerente de desarrollo) · Equipo LasPalomas · 27/11/2026

Esta vista describe el **dominio** (`src/backend/nucleo/dominio/`), sin adaptadores, base de datos ni API. Sale de las reglas RN-01 a RN-11 de los [drivers](../drivers.md), los supuestos de la [visión](../vision.md) y los [ADR](../adr/). Los nombres de clases y métodos son los del [glosario](../arquitectura.md#10-glosario).

## 1. Diagrama de clases

```mermaid
---
title: Modelo de dominio del sistema de boletería
---
classDiagram
    direction LR

    class Evento {
        id
        nombre
        fecha
        hora_inicio
        lugar
        estado : EstadoEvento
        publicar(ahora)
        agregar_localidad(localidad)
        cambiar_localidad(nombre, nueva)
        quitar_localidad(nombre)
        cancelar()
        venta_abierta(ahora) bool
    }
    class Localidad {
        id
        nombre
        aforo : int
        precio : int COP
        cupo_disponible(pagadas, en_reservas_vigentes) int
    }
    class Comprador {
        documento
        correo
        celular
    }
    class Reserva {
        id
        cantidad : 1..4
        creada_en
        vence_en
        tipo_publico : TipoPublico
        con_descuento : bool
        monto : int COP
        estado : EstadoReserva
        esta_vigente(ahora) bool
        confirmar()
        anular()
    }
    class Pago {
        id
        referencia
        monto : int COP
        estado : EstadoPago
        esta_activo() bool
    }
    class Boleta {
        codigo
        estado : EstadoBoleta
    }

    class EstadoEvento {
        <<enumeration>>
        BORRADOR
        PUBLICADO
        CANCELADO
    }
    class EstadoReserva {
        <<enumeration>>
        VIGENTE
        CONFIRMADA
        VENCIDA
        ANULADA
    }
    class EstadoPago {
        <<enumeration>>
        INICIADO
        PENDIENTE
        APROBADO
        RECHAZADO
        REEMBOLSADO
    }
    class EstadoBoleta {
        <<enumeration>>
        EMITIDA
        REEMBOLSADA
    }
    class TipoPublico {
        <<enumeration>>
        ESTUDIANTE
        EGRESADO
        AMBOS
        NINGUNO
    }

    Evento "1" *-- "1..*" Localidad : tiene
    Localidad "1" <-- "0..*" Reserva : aparta cupo de
    Comprador "1" <-- "0..*" Reserva : hace
    Reserva "1" *-- "0..*" Pago : intentos
    Reserva "1" *-- "0..4" Boleta : emite
    Evento ..> EstadoEvento
    Reserva ..> EstadoReserva
    Reserva ..> TipoPublico
    Pago ..> EstadoPago
    Boleta ..> EstadoBoleta
```

**Leyenda**

- Rombo lleno (`*--`): composición. La parte no existe sin el todo, como una localidad sin su evento.
- Flecha (`<--`): asociación. La reserva conoce su localidad y su comprador.
- Línea punteada (`..>`): usa un tipo enumerado.
- `<<enumeration>>`: conjunto cerrado de valores.
- Los números (`"1"`, `"0..*"`, `"1..*"`, `"0..4"`) son la multiplicidad.

## 2. Estados

```mermaid
---
title: Estados de Evento, Reserva y Pago
---
stateDiagram-v2
    state "Evento" as E {
        [*] --> BORRADOR : registrar (CU-01)
        BORRADOR --> BORRADOR : editar (CU-02, S-08)
        BORRADOR --> PUBLICADO : publicar antes de la hora de inicio (CU-03)
        PUBLICADO --> CANCELADO : cancelar (CU-04)
    }
    state "Reserva" as R {
        [*] --> VIGENTE : reservar (CU-06)
        VIGENTE --> CONFIRMADA : pago aprobado (CU-07, CU-10)
        VIGENTE --> VENCIDA : pasan 10 min (CU-09)
        VENCIDA --> CONFIRMADA : confirmación tardía con cupo (CU-10, RN-07)
        VIGENTE --> ANULADA : evento cancelado (CU-04)
    }
    state "Pago" as P {
        [*] --> INICIADO : antes de llamar a la pasarela (ADR-006)
        INICIADO --> APROBADO
        INICIADO --> RECHAZADO : error o sin respuesta al vencer la reserva (DT-02)
        INICIADO --> PENDIENTE
        PENDIENTE --> APROBADO : notificación (CU-10)
        PENDIENTE --> RECHAZADO : notificación (CU-10)
        APROBADO --> REEMBOLSADO : reembolso (CU-10, CU-04)
    }
```

`[*]` es el estado inicial y cada flecha dice qué la produce. La boleta pasa de `EMITIDA` a `REEMBOLSADA` cuando se reembolsa su pago (CU-04).

- Una reserva `VIGENTE` cuyo `vence_en` ya pasó según el Reloj no cuenta para el cupo. Además, una tarea periódica la marca como `VENCIDA` (opción V3 del [ADR-007](../adr/ADR-007-reloj-como-puerto.md)).
- Un pago está **activo** si está `INICIADO`, `PENDIENTE` o `APROBADO` ([ADR-006](../adr/ADR-006-persistencia.md)).
- Un pago aprobado se reembolsa si la confirmación llega tarde y no hay cupo, llega después de la hora de inicio, el evento está cancelado o el comprador pasaría de 4 boletas (CU-10, RN-07, S-11, S-12). También al cancelar el evento (CU-04, RN-10).

## 3. Catálogo de elementos

- **`Evento`** agrupa las localidades y controla su ciclo de vida y el cierre de la venta. Tiene nombre, fecha, hora de inicio, lugar y estado (RN-01, RN-02, RN-10, RN-11).
- **`Localidad`** es una zona del escenario con aforo y precio en pesos, y calcula su cupo disponible (RN-01, RN-03).
- **`Comprador`** identifica a quien compra, sin contraseña, con documento (S-10), correo y celular (RN-04).
- **`Reserva`** aparta de 1 a 4 boletas de una localidad durante 10 minutos y guarda cantidad, vencimiento, tipo de público, descuento, monto y estado (RN-04, RN-05, RN-09).
- **`Pago`** registra cada intento de pago de una reserva y su resultado, con referencia, monto y estado (RN-06, RN-07, [ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-006](../adr/ADR-006-persistencia.md)).
- **`Boleta`** es el comprobante de un cupo pagado, con un código único, aleatorio y no consecutivo (RN-08).
- **`TipoPublico`** es la respuesta del SIA: estudiante, egresado, ambos o ninguno (RN-09, S-04).

La imagen QR no es un atributo: el puerto `GeneradorQR` la genera a partir del código (PA-09, [vista de desarrollo](03-desarrollo.md)). Los montos son pesos enteros (S-13).

## 4. Reglas de negocio por entidad

### Cupo disponible (RN-03)

El cupo es el aforo menos las boletas pagadas y las reservas vigentes, y nunca se reserva por encima.
- **Dónde vive:** `Localidad.cupo_disponible(...)`. Si la cantidad supera el cupo, se lanza una excepción de dominio.
- **Apoyo:** la persistencia bloquea la fila de la localidad antes de contar ([ADR-006](../adr/ADR-006-persistencia.md)). Las boletas pagadas se cuentan por la cantidad de las reservas `CONFIRMADA`, no por filas de `Boleta`.

### Máximo 4 boletas por evento (RN-04, RN-05)

Se suman las reservas vigentes y las boletas pagadas del mismo comprador.
- **Dónde vive:** `Reserva` exige entre 1 y 4, y `ReservarBoletas` suma lo que el comprador ya tiene en el evento.
- **Apoyo:** una restricción `CHECK` en la base y el bloqueo de la fila del comprador. También se revisa en la confirmación tardía (S-12).

### Reserva de 10 minutos (RN-05)

La reserva dura 10 minutos, aunque el pago esté pendiente.
- **Dónde vive:** `vence_en = creada_en + 10 min`, y `esta_vigente(ahora)` compara con la hora del puerto Reloj.
- **Apoyo:** la base nunca usa su propia hora ([ADR-006](../adr/ADR-006-persistencia.md), [ADR-007](../adr/ADR-007-reloj-como-puerto.md)).

### Descuento (RN-09)

50 % para estudiante y 30 % para egresado (el mayor si es ambos), en **una sola boleta por evento**, la del propio comprador. Las demás pagan completo.
- **Dónde vive:** `Reserva`, al crearse. Si le corresponde descuento y aún no tiene una boleta con descuento en el evento: `monto = precio × (1 − descuento) + precio × (cantidad − 1)`. Si no: `precio × cantidad`. Se redondea al peso (S-13).
- **Apoyo:** el puerto `ConsultaSIA` entrega el `TipoPublico`. Si el SIA no responde, tarifa general y aviso (S-05).

### Localidades fijas después de publicar (RN-02)

Solo en `BORRADOR` se agregan, quitan o cambian localidades. En otro estado se lanza una excepción de dominio. Vive en `Evento`.

### Cierre de la venta (RN-11, RN-07)

`Evento.venta_abierta(ahora)` es falso desde la hora de inicio, y reservar y pagar lo consultan. Una confirmación que llega después se reembolsa (CU-10).

### Evento ya iniciado (RN-11)

No se registra ni se publica un evento cuya fecha y hora de inicio ya pasaron (decisión del 03/12/2026). `Evento` lo comprueba al crearse y en `publicar(ahora)`, con la hora del puerto `Reloj`; si no se cumple, lanza una excepción de dominio. Un evento publicado que ya inició desaparece de la cartelera (CU-05 P-01).

### Cartelera (RN-02)

Solo un evento publicado y con la venta abierta aparece en la cartelera y admite reservas. Vive en `Evento`.

### Sin doble pago (RN-06)

No se paga una reserva que ya tiene un pago activo.
- **Dónde vive:** `Pago.esta_activo()`. `PagarReserva` rechaza un intento nuevo si hay uno activo.
- **Apoyo:** un índice único parcial por reserva en la base.

### Boletas (RN-08)

Al confirmarse la reserva se emite una boleta por cada cupo, con código único, aleatorio y no consecutivo. La base exige que el código sea `UNIQUE`.

### Cancelación (RN-10)

El evento sale de la cartelera, las reservas vigentes se anulan y las boletas pagadas se reembolsan.
- **Dónde vive:** `Evento.cancelar()`, `Reserva.anular()` y la boleta pasa a `REEMBOLSADA`.
- **Apoyo:** `PasarelaPago.reembolsar` y `ServicioMensajeria` ([ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md)).

## 5. Justificación

- **Solo las entidades que nombran las reglas del enunciado** (RN-01 a RN-11).
- **`Pago` separado de `Reserva`**, porque una reserva puede tener varios intentos (RN-06, RN-07, EAC-05, [ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-006](../adr/ADR-006-persistencia.md)).
- **Las reglas que dependen del tiempo reciben `ahora` como parámetro** (RT-04, EAC-04, OB-04, [ADR-007](../adr/ADR-007-reloj-como-puerto.md)).
- **El cupo se calcula, no se guarda en un contador** (RN-03, EAC-03, PA-02, [ADR-006](../adr/ADR-006-persistencia.md)).
- **El comprador se identifica por documento, sin credenciales** (RN-04, S-10, PA-05).
- **Las entidades son clases de Python que no heredan del ORM ni de Pydantic** (RT-02, [ADR-001](../adr/ADR-001-estilo-arquitectonico.md), [ADR-002](../adr/ADR-002-backend.md), [ADR-006](../adr/ADR-006-persistencia.md)).
- **El pago tiene `REEMBOLSADO` y la boleta `REEMBOLSADA`** (RN-07, RN-10, S-11, S-12).

## 6. Comportamiento

Faltan las secuencias de esta vista, previstas para la iteración 1:
- Reservar con cupo y descuento (CU-06).
- Pago aprobado, rechazado y pendiente (CU-07).
- Confirmación tardía con y sin cupo (CU-10).
- Vencimiento con el reloj controlable (CU-09).
- Cancelación con reembolso (CU-04).
