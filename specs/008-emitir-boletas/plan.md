# Plan: 008 Emitir y enviar boletas con QR

Autor: Bairon Vásquez · Aprueba frente a la arquitectura: Sergio Velásquez · Estado: aprobado (PR #189, 08/12/2026) · Iteración 2

Spec: [spec.md](spec.md). Formato de [prompts/2-planear.md](../../prompts/2-planear.md).

La librería de QR es `qrcode[png]` ([ADR-009](../../docs/adr/ADR-009-libreria-qr.md), aceptado). Lo marcado *propuesta* quedó aprobado con el PR #189.

## Decisiones que aplican

- **[ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md):** `EmitirBoletas` es un puerto de entrada que implementa `ServicioEmitirBoletas`; el QR va en un adaptador de salida.
- **[ADR-002](../../docs/adr/ADR-002-backend.md):** las excepciones de dominio se traducen a HTTP solo en `errores.py`.
- **[ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md):** `ServicioMensajeria` con `MensajeriaConsola` y `MensajeriaArchivo`, elegidos por `MENSAJERIA`; cada adaptador escribe al arrancar cuál está activo.
- **[ADR-006](../../docs/adr/ADR-006-persistencia.md):** las boletas se insertan en la transacción 2 del pago; el QR y el envío van después; código `UNIQUE`; reintento y, si no basta, DT-02.
- **[ADR-009](../../docs/adr/ADR-009-libreria-qr.md):** `qrcode[png]`.
- **[Vista de desarrollo](../../docs/vistas/03-desarrollo.md):** nombres de carpetas, puertos y adaptadores. **[Vista lógica](../../docs/vistas/01-logica.md):** `Boleta` y `EstadoBoleta`.

## Componentes

No se crean puertos de salida ni carpetas que no estén en la vista de desarrollo. Las rutas parten de `src/backend/`.

**Núcleo**

- `nucleo/dominio/reserva.py`: `Boleta` (reserva, código, estado, id), `EstadoBoleta` (`EMITIDA`, `REEMBOLSADA`) y `generar_codigo()`.
- `nucleo/dominio/excepciones.py`: `CodigoRepetido` y `EmisionFallida` (*propuesta*).
- `nucleo/puertos/salida/repositorios.py`: métodos nuevos en puertos que ya existen.
  - `RepositorioReservas.agregar_boleta(boleta)`: lanza `CodigoRepetido` sin dañar la transacción abierta.
  - `RepositorioReservas.listar_boletas(reserva_id)`: en orden de emisión.
  - `RepositorioCompradores.obtener(documento)`: lectura sin bloqueo para tener correo y celular.
- `nucleo/puertos/entrada/emitir_boletas.py`: `EmitirBoletas`, con dos métodos (*propuesta*):
  - `emitir(reserva)`: se llama dentro de la transacción ya abierta; no abre ni confirma.
  - `enviar(reserva_id)`: se llama después de confirmar; genera los QR, envía y nunca lanza.
- `nucleo/aplicacion/emitir_boletas.py`: `ServicioEmitirBoletas`. Recibe `UnidadDeTrabajo`, los repositorios de reservas y compradores, `GeneradorQR` y `ServicioMensajeria`.
- `nucleo/aplicacion/pagar_reserva.py`: recibe además `EmitirBoletas`.

**Adaptadores de salida**

- `persistencia/modelos.py`, `mapeadores.py` y `repositorios_sql.py`: tabla de boletas y los métodos nuevos.
- `persistencia/migraciones/versiones/0004_boleta.py`: tabla `boleta` con clave a la reserva, `codigo` de 16 caracteres `UNIQUE` y estado.
- `mensajeria/mensajeria_consola.py`: escribe en el registro los datos de la notificación y cuántos adjuntos lleva.
- `mensajeria/mensajeria_archivo.py`: escribe en `notificaciones/notificaciones.log` y guarda cada adjunto como PNG en `notificaciones/adjuntos/`, con un nombre único que queda anotado en el registro (D-10, D-11).
- `qr/generador_qr_imagen.py`: `GeneradorQRImagen`, con `qrcode` y escritura de PNG en memoria.

**Composición y API**

- `arranque.py`: reemplaza el `NotImplementedError` de `crear_servicio_mensajeria` por un registro `MENSAJERIAS`, como `PASARELAS` (TEC-02), y arma `ServicioEmitirBoletas` dentro de `crear_pagar_reserva`.
- `adaptadores/entrada/api/errores.py`: `EmisionFallida` responde 500 con su mensaje (*propuesta*).

**Resto**

- `requirements.txt`: `qrcode[png]` y `pypng` con versión fija.
- `pyproject.toml`: `png` entra en las importaciones prohibidas en el núcleo.
- `.gitignore`: la carpeta `notificaciones/`.
- Frontend: sin cambios. La pantalla de pago ya muestra el mensaje de error de la API (D-05, D-07).

### Cómo se comparte la transacción (ADR-006, decisión 3)

*Propuesta:* `arranque.py` crea **una** `UnidadDeTrabajo` por solicitud y entrega la misma, con sus repositorios, a `ServicioPagarReserva` y a `ServicioEmitirBoletas`. `emitir` usa la sesión que `PagarReserva` ya abrió, sin `with` ni `confirmar`. No hace falta ningún puerto nuevo.

La alternativa era pasar los repositorios como parámetros de `emitir`. Se descarta porque pone puertos de salida en la firma de un puerto de entrada.

### Código de la boleta (PA-09)

- `generar_codigo()` toma 16 caracteres del alfabeto de D-01 con `secrets.choice`, de la biblioteca estándar. No es una librería nueva ni lee la hora.
- `ServicioEmitirBoletas` recibe la función por constructor, con `generar_codigo` por defecto, para poder forzar repetidos en CU08-E08 y E09. No es un puerto.
- La unicidad la garantiza el `UNIQUE` de la base. `agregar_boleta` inserta dentro de un punto de guardado, así que un código repetido no aborta la transacción y se reintenta con otro, hasta 3 intentos por boleta (D-06).

## Flujo

También en [docs/vistas/secuencias/CU-08-emitir-boletas.md](../../docs/vistas/secuencias/CU-08-emitir-boletas.md).

1. `PagarReserva` hace la transacción 1 y llama a la pasarela, como en CU-07.
2. **Transacción 2**, si el resultado es `APROBADO`: bloquea reserva y pago, guarda el resultado, confirma la reserva y llama a `emitir(reserva)`, que inserta una boleta por cupo. Después confirma. El orden de bloqueos no cambia.
3. Si una boleta falla 3 veces, `emitir` lanza `EmisionFallida` y la transacción se revierte: el pago queda `INICIADO` (DT-02, lo resuelve CU-09).
4. **Después de confirmar**, `PagarReserva` llama a `enviar(reserva_id)`.
5. `enviar` lee en una transacción corta la reserva, el evento, la localidad, el comprador y las boletas. La cierra y entonces genera los QR y envía una sola notificación (D-03, D-04).
6. Si falla algo de `enviar`, lo registra y no lanza (D-08, D-09).

El envío es síncrono: la respuesta del pago espera a que termine. Con los simulados es inmediato.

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

## Verificación

- **CU08-E01 a E07 y E11:** contra la API y la base reales.
- **CU08-E08, E09, E10 y E14:** con dobles que fuerzan el fallo (función de código, mensajería y QR).
- **CU08-E04:** leer los PNG con un lector de QR (un teléfono, o una herramienta instalada en un entorno temporal que no entra a `requirements.txt`).
- **CU08-E12 y E13:** cambiando el `.env` y reiniciando; `git diff --name-only HEAD` vacío.
- Regla de dependencia: los comandos de la vista de desarrollo, Ruff, mypy e import-linter.

Al implementar se actualizan la DT-06 en `arquitectura.md` y la P-01 de CU-07. Las tareas empiezan en `T-08-02`.

## Pendiente que puede cambiar este plan

La decisión P-05 de la [spec de CU-09](../009-vencer-reservas/spec.md) dice que un "aprobado" que llega después del vencimiento se trata como confirmación tardía (RN-07). Hoy CU-07, y por tanto este plan, confirma la reserva y emite las boletas en ese caso. P-05 exige cambiar CU-07, CU-10, la vista lógica, la DT-02 y el ADR-006, y ninguno ha cambiado todavía. Cuando se haga, `emitir` se sigue llamando solo en la transacción que confirma la reserva.

## Fuera de alcance

- La emisión en la confirmación tardía (CU-10), que llamará a `emitir` y `enviar` de la misma forma.
- Resolver el pago que queda `INICIADO` (CU-09).
- Reembolso de boletas y avisos de cancelación (CU-04).
- Reintentar o reenviar notificaciones, y mostrar las boletas en pantalla (D-05, D-08).
- Emitir boletas a reservas confirmadas antes de CU-08 (D-12).
- Proveedores reales de mensajería (S-06).
