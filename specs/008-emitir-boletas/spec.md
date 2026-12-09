# Spec CU-08: Emitir y enviar boletas con QR

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobada (PR #189, 08/12/2026) · Iteración 2

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md). Los escenarios tienen ID propio `CU08-Enn` y son los criterios de aceptación del issue de CU-08 (#29).

Fuentes: [drivers.md](../../docs/drivers.md) (CU-08, RN-08, EAC-02, EAC-07, PA-09), [vista lógica](../../docs/vistas/01-logica.md), [vista de desarrollo](../../docs/vistas/03-desarrollo.md), [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-006](../../docs/adr/ADR-006-persistencia.md) (sección "Emisión de boletas en la misma transacción"), [arquitectura.md](../../docs/arquitectura.md) (DT-06) y la [spec de CU-07](../007-pagar-reserva/spec.md) (P-01).

**Numeración de tareas:** las de CU-08 empiezan en `T-08-02`, porque `T-08-01` ya es de TEC-08 (issue #79).

```gherkin
# language: es
# Traza: CU-08, RN-06, RN-08, EAC-02, EAC-07, PA-04, PA-09, OB-02, OB-03, RT-02, RT-05, ADR-001, ADR-005, ADR-006
# Supuestos: S-07
Característica: CU-08 Emitir y enviar boletas con QR
  Como sistema, cuando se confirma un pago
  quiero emitir una boleta por cada cupo pagado y enviarlas por la mensajería
  para que el comprador reciba sus boletas con código y QR

  # Trazas: RN-08, ADR-006
  Escenario: CU08-E01 Emisión al aprobarse el pago (flujo básico)
    Dado una reserva vigente de 2 boletas de un comprador de prueba cuya respuesta es "aprobado"
    Cuando paga la reserva
    Entonces el pago queda aprobado, la reserva queda confirmada y existen 2 boletas emitidas de esa reserva
    Y las 2 boletas tienen códigos distintos
    Y cada código tiene 16 caracteres del alfabeto "ABCDEFGHJKLMNPQRSTUVWXYZ23456789" (D-01)

  # Trazas: RN-08
  Escenario: CU08-E02 Una boleta por cada cupo
    Dado una reserva vigente de 4 boletas de un comprador cuya respuesta es "aprobado"
    Cuando paga la reserva
    Entonces existen exactamente 4 boletas emitidas de esa reserva

  # Trazas: RN-08, OB-02, S-07
  Escenario: CU08-E03 Envío de las boletas al comprador
    Dado una reserva vigente de 2 boletas de un comprador cuya respuesta es "aprobado"
    Cuando paga la reserva
    Entonces después de confirmarse el pago el comprador recibe por la mensajería los códigos de sus 2 boletas y la imagen QR de cada una
    Y llega una sola notificación con las 2 boletas, con el asunto "Tus boletas: <nombre del evento>" (D-03)
    Y su texto incluye el evento, la fecha, la hora de inicio, el lugar, la localidad, la cantidad y los 2 códigos (D-04)
    Y la pantalla de pago no muestra las boletas ni los QR (D-05)

  # Trazas: RN-08, PA-09
  Escenario: CU08-E04 El QR corresponde al código
    Dado una boleta emitida
    Cuando se lee la imagen QR que se envió al comprador, tomada de los PNG que guarda la mensajería "archivo"
    Entonces el texto leído es exactamente el código de esa boleta

  # Trazas: RN-06, RN-08
  Escenario: CU08-E05 Pago rechazado
    Dado una reserva vigente de un comprador cuya respuesta es "rechazado"
    Cuando paga la reserva
    Entonces no existe ninguna boleta de esa reserva y no se envía ninguna notificación de boletas

  # Trazas: RN-06, RN-08
  Escenario: CU08-E06 Pago pendiente
    Dado una reserva vigente de un comprador cuya respuesta es "pendiente"
    Cuando paga la reserva
    Entonces no existe ninguna boleta de esa reserva y no se envía ninguna notificación de boletas

  # Trazas: RN-06, RN-08
  Escenario: CU08-E07 No se emiten dos veces
    Dado una reserva confirmada con sus 2 boletas emitidas y enviadas
    Cuando el comprador intenta pagar de nuevo
    Entonces se rechaza porque la reserva ya está pagada, siguen existiendo 2 boletas y no se envía otra notificación

  # Trazas: RN-08, EAC-07, ADR-006 (decisión 2)
  Escenario: CU08-E08 Código repetido
    Dado que el código generado para una boleta nueva ya existe en otra boleta
    Cuando se emiten las boletas de un pago aprobado
    Entonces se reintenta con otro código, el pago queda aprobado y todas las boletas tienen códigos distintos

  # Trazas: RN-08, ADR-006 (decisión 2), DT-02
  Escenario: CU08-E09 La emisión sigue fallando
    Dado un pago que la pasarela aprobó y una boleta para la que fallan 3 intentos de guardarla (D-06)
    Cuando se intenta confirmar el pago
    Entonces no queda el pago aprobado, ni la reserva confirmada, ni ninguna boleta, y no se envía ninguna notificación
    Y el pago se trata como el de la DT-02: al vencer la reserva queda rechazado (lo aplica CU-09)
    Y el comprador ve un error que le dice que el pago no se pudo confirmar, que no pague de nuevo y que, si le cobraron, se comunique con la pasarela (D-07)

  # Trazas: RN-08, ADR-006 (decisión 1)
  Escenario: CU08-E10 Falla la mensajería después de confirmar
    Dado una reserva vigente de un comprador cuya respuesta es "aprobado" y una mensajería que falla al enviar
    Cuando paga la reserva
    Entonces el pago queda aprobado, la reserva queda confirmada y las boletas siguen emitidas
    Y el fallo queda en el registro del backend, sin reintento ni reenvío (D-08)
    Y el comprador ve "pago aprobado", como en un pago sin fallos (D-09)

  # Trazas: RN-08, PA-09, ADR-006 (decisión 1)
  Escenario: CU08-E14 Falla la generación del QR después de confirmar
    Dado una reserva vigente de un comprador cuya respuesta es "aprobado" y un generador de QR que falla
    Cuando paga la reserva
    Entonces el pago, la reserva y las boletas quedan como en CU08-E01, no se envía la notificación y el fallo queda en el registro del backend (D-08)

  # Trazas: EAC-07, RN-08
  Escenario: CU08-E11 Códigos únicos, aleatorios y no consecutivos
    Dado 100 boletas emitidas
    Cuando se consultan sus códigos en el orden en que se emitieron
    Entonces hay 0 códigos repetidos y 0 pares seguidos con códigos consecutivos
    # Dos códigos son consecutivos si, leídos como números en base 32 con ese alfabeto, difieren en 1 (D-02)

  # Trazas: EAC-02, OB-03, RT-05, ADR-005
  Escenario: CU08-E12 Cambio de mensajería por configuración
    Dado el sistema con `MENSAJERIA=consola`
    Cuando se ejecuta CU08-E03, se cambia el `.env` a `archivo`, se reinicia y se repite
    Entonces con "consola" la notificación aparece en la consola del backend y con "archivo" queda escrita en un archivo de registro
    Y las boletas se emiten igual en los dos casos y `git diff --name-only HEAD` queda vacío
    Y el archivo es `notificaciones/notificaciones.log`, en la raíz del repositorio (D-10)
    Y "consola" muestra el texto y el número de imágenes adjuntas; "archivo" además guarda cada QR como PNG en `notificaciones/adjuntos/` (D-11)

  # Trazas: PA-04, RT-05, ADR-005
  Escenario: CU08-E13 Mensajería mal configurada
    Dado un `.env` sin `MENSAJERIA` o con un valor distinto de "consola" y "archivo"
    Cuando se arranca el backend
    Entonces no arranca y muestra los valores válidos
```

## Actores y precondiciones

- **Actor:** el sistema, cuando un pago se confirma como aprobado.
- **Sistema externo:** el servicio de mensajería (consola o archivo, elegido por `MENSAJERIA`).
- **Precondición:** existe una reserva con un pago que la pasarela aprobó (CU-07).
- **Dependencias:** CU-07, integrado en `main`.

## Reglas de negocio que aplica

- **RN-08:** una boleta por cada cupo, con código único, aleatorio y no consecutivo, y su QR. El comprador la recibe por notificación.
- **RN-06:** solo un pago aprobado emite boletas; rechazado y pendiente no.
- **S-07:** el adaptador de mensajería decide si usa el correo o el celular.

## Cuándo se emite y cuándo se envía

Lo fija el [ADR-006](../../docs/adr/ADR-006-persistencia.md) (DT-06), y esta spec solo describe lo que se observa:

- El pago aprobado, la reserva confirmada y las boletas se guardan juntos o no se guarda nada. Con CU-08 se cierra la DT-06 y la P-01 de la [spec de CU-07](../007-pagar-reserva/spec.md).
- El QR y el envío ocurren después de confirmar. Un fallo de la mensajería no deshace un pago aprobado.

## Adaptadores que faltan hoy (TEC-02, #19)

Revisado en `main` (`33de52b`).

**Ya existe:**

- Los puertos `ServicioMensajeria` y `GeneradorQR`, y la clase `Notificacion`.
- `arranque.py` valida `MENSAJERIA` (consola o archivo) y no arranca si falta o está mal.

**Falta:**

- **Mensajería:** no existe la carpeta `adaptadores/salida/mensajeria/`, ni `MensajeriaConsola` ni `MensajeriaArchivo`. La función `crear_servicio_mensajeria` de `arranque.py` lanza `NotImplementedError` y nada la usa, así que `MENSAJERIA` todavía no conecta ningún adaptador.
- **QR:** no existe la carpeta `adaptadores/salida/qr/` ni `GeneradorQRImagen`, y la librería `qrcode` no está en `requirements.txt`. No tiene variable en el `.env` (un solo adaptador, [vista de desarrollo](../../docs/vistas/03-desarrollo.md)).

TEC-02 se puede cerrar cuando CU-08 implemente los dos adaptadores de mensajería y `arranque.py` los conecte según el `.env`. Esta especificación define ese trabajo; no lo implementa. El adaptador de QR no es parte de TEC-02, pero CU-08 lo necesita.

## Fuera de alcance

- La confirmación tardía que llega por notificación de la pasarela: CU-10, que llamará a la misma emisión.
- Los avisos de reembolso y de cancelación: CU-10 y CU-04.
- Reembolsar boletas (estado `REEMBOLSADA`): CU-04.
- Consultar el estado de la reserva y del pago: CU-11.
- Leer el QR en la entrada del evento ([visión](../../docs/vision.md)).
- Proveedores reales de mensajería (S-06).

## Pendiente para el `plan.md`

No son preguntas sobre el comportamiento; el [ADR-006](../../docs/adr/ADR-006-persistencia.md) las deja para el plan:

- De dónde sale la aleatoriedad del código y cómo se evita repetirlo (PA-09).
- Cómo comparte `EmitirBoletas` la transacción de `PagarReserva` (decisión 3, por decidir).

## Decisiones sobre las preguntas abiertas

Propuestas el 08/12/2026 a pedido de Bairon Vásquez, redactadas con el agente de IA. Sergio Velásquez las aprobó con la spec en el PR #189.

- **D-01. Formato del código:** 16 caracteres de `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, sin `I`, `O`, `0` ni `1` para no confundirlos al leerlos. Son 32 caracteres, así que hay 80 bits posibles.
- **D-02. "Consecutivos":** dos códigos que, leídos como números en base 32 con ese alfabeto y en ese orden, difieren en 1.
- **D-03. Una notificación por reserva confirmada**, con todas sus boletas y los QR en el mismo orden que los códigos.
- **D-04. Contenido:** el asunto y los datos de CU08-E03. No lleva el monto.
- **D-05. Pantalla de pago:** no cambia. RN-08 dice que el comprador recibe las boletas por notificación, y mostrarlas pediría trabajo en la API y en Angular que ningún requisito exige.
- **D-06. Reintentos:** hasta 3 intentos por boleta, cada uno con un código nuevo.
- **D-07. La emisión falla del todo:** se informa lo de CU08-E09. No se piden reembolsos ni se agregan estados (ADR-006, decisión 2).
- **D-08. Falla el QR o el envío:** se registra en el backend y no se reintenta ni se reenvía.
- **D-09. Lo que ve el comprador en ese caso:** "pago aprobado", porque el pago y las boletas sí quedaron guardados.
- **D-10. Archivo de la mensajería:** ruta fija, sin variable nueva en el `.env`. La carpeta `notificaciones/` no se versiona.
- **D-11. QR en los simulados:** como en CU08-E12.
- **D-12. Reservas confirmadas antes de CU-08:** no se les emiten boletas. La demostración parte de una base nueva.

**Consecuencia que se acepta (D-08 y D-09):** si falla el envío, el comprador no recibe sus boletas, la pantalla no se lo dice y el sistema no las reenvía. Queda registrada como DT-07 en [arquitectura.md](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica).
