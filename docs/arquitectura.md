# Documento de arquitectura: sistema de boletería para los eventos culturales de la universidad

Versión 0.1, en construcción · Autor: Sergio Velásquez (gerente de desarrollo) · 27/11/2026

Seguimos la idea de arc42. Este documento **enlaza** a los demás en vez de copiarlos: si algo cambia, se cambia en su documento original. Solo aquí están la estrategia de solución (sección 4), los conceptos transversales (6), la deuda técnica (9) y el glosario (10).

## 1. Introducción y objetivos

Hoy la universidad vende las boletas de sus conciertos, obras y conferencias en efectivo, en taquilla y con listas impresas, y eso produce filas y sobreventa. El sistema vende en línea, cobra por medios electrónicos y controla el cupo. La pasarela de pago y la mensajería se pueden cambiar sin tocar el dominio ni los casos de uso.

- El problema, los objetivos (OB-01 a OB-05), el alcance y los interesados están en la [visión](vision.md).
- Los casos de uso y las reglas de negocio, en los [drivers](drivers.md#1-casos-de-uso).
- Los objetivos de calidad, en la sección 8.

## 2. Restricciones

Las restricciones RT-01 a RT-11 las pone el docente y no se negocian. Su texto está en la [visión](vision.md#5-restricciones) y lo que implica cada una en los [drivers](drivers.md#3-restricciones).

## 3. Contexto

Con quién habla el sistema (comprador, organizador, pasarela, SIA y mensajería) y qué intercambia con cada uno está en el [contexto](contexto.md).

## 4. Estrategia de solución

- **Arquitectura hexagonal.** Un núcleo (dominio, aplicación y puertos de entrada y de salida) rodeado de adaptadores de entrada y de salida, con una sola frontera que se puede verificar. Responde a OB-03, RT-01, RT-02 y PA-01 ([ADR-001](adr/ADR-001-estilo-arquitectonico.md)).
- **Backend en Python 3.12 con FastAPI**, como API REST con OpenAPI. FastAPI y Pydantic solo viven en el adaptador de entrada. Responde a RT-02, RT-06 y RT-07 ([ADR-002](adr/ADR-002-backend.md)).
- **Frontend en Angular** como aplicación aparte, con `admin/` y `comprador/` y sin reglas de negocio. Responde a RT-06 y RT-02 ([ADR-003](adr/ADR-003-frontend.md)).
- **PostgreSQL con docker-compose.** SQLAlchemy y Alembic solo en el adaptador de persistencia, detrás de repositorios. Responde a RT-03, OB-01 y EAC-03 ([ADR-004](adr/ADR-004-base-de-datos.md), [ADR-006](adr/ADR-006-persistencia.md)).
- **Un puerto por sistema externo** (`PasarelaPago`, `ServicioMensajeria`, `ConsultaSIA`) y un adaptador por proveedor, elegido en el `.env` y conectado en `arranque.py`. Responde a OB-03, RT-05, EAC-01, EAC-02, PA-03 y PA-04 ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **El tiempo es un puerto**, `Reloj`, con `RelojSistema` y `RelojControlable`, elegido por la variable `RELOJ`. Responde a RT-04, OB-04 y EAC-04 ([ADR-007](adr/ADR-007-reloj-como-puerto.md)).

## 5. Vistas

Usamos las vistas 4+1.

- **Lógica** (disponible): [modelo de dominio](vistas/01-logica.md), estados y reglas por entidad.
- **Desarrollo** (disponible): [carpetas, componentes, puertos, adaptadores](vistas/03-desarrollo.md) y regla de dependencia.
- **Procesos** (pendiente, iteración 1): irá en `vistas/02-procesos.md`.
- **Física** (pendiente, iteración 1): irá en `vistas/04-fisica.md`.
- **Escenarios**: los [casos de uso](drivers.md#1-casos-de-uso). Faltan las secuencias de los primarios, para la iteración 1.

## 6. Conceptos transversales

### Configuración de adaptadores

`arranque.py` lee `PASARELA_PAGO`, `MENSAJERIA`, `SIA`, `RELOJ` y `DATABASE_URL` del `.env` y conecta cada puerto con su adaptador. También lee `CORS_ORIGEN`, el origen del frontend que la API acepta, y `CLAVE_ADMINISTRACION`, que se entrega al adaptador de entrada para exigirla en las rutas de administración ([ADR-008](adr/ADR-008-acceso-organizador.md)). Si una de estas variables falta o está mal, el backend no arranca. `SIA_DATOS` es opcional. Cambiar de adaptador no requiere editar código.

Más detalle: [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-007](adr/ADR-007-reloj-como-puerto.md), [ejemplo del .env](../.env.example), [README](../README.md#configuración-de-adaptadores) y [vista de desarrollo](vistas/03-desarrollo.md#3-catálogo-de-elementos).

### Errores de integración

El resultado de un pago es aprobado, rechazado o pendiente. La confirmación que llega después entra por un endpoint de notificación y, si llega repetida, no hace nada dos veces. El reembolso se pide sobre la referencia del pago. Si el SIA no responde, se cobra tarifa general y se avisa (S-05). El núcleo lanza excepciones de dominio y la API las convierte a HTTP en un solo lugar.

Más detalle: [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md), [ADR-006](adr/ADR-006-persistencia.md) (doble pago) y [estándares](equipo/estandares.md#5-manejo-de-errores).

### Concurrencia del cupo

En una transacción corta se bloquea la fila de la localidad (`SELECT ... FOR UPDATE`) y después se calcula el cupo. Los bloqueos siempre se toman en el mismo orden: comprador → evento → localidad → reserva → pago. La base ayuda con `CHECK` e índices únicos.

Más detalle: [ADR-006](adr/ADR-006-persistencia.md), [vista lógica](vistas/01-logica.md#4-reglas-de-negocio-por-entidad) y EAC-03.

### Tiempo

Todo lo que depende de la hora (vencimiento, cierre de venta y confirmación tardía) la recibe del puerto `Reloj`, en America/Bogota. El núcleo nunca lee la hora del sistema y la base nunca decide si algo venció.

Más detalle: [ADR-007](adr/ADR-007-reloj-como-puerto.md), [regla de dependencia](vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) y EAC-04.

## 7. Decisiones

- [ADR-001](adr/ADR-001-estilo-arquitectonico.md): arquitectura hexagonal. **Aceptado** el 03/12/2026, después de la clase de hexagonal. Drivers: OB-03, RT-01, RT-02, RT-08, EAC-01, EAC-02.
- [ADR-002](adr/ADR-002-backend.md): Python 3.12 con FastAPI. Aceptado. Drivers: RT-02, RT-05, RT-06, RT-07, OB-01.
- [ADR-003](adr/ADR-003-frontend.md): Angular como aplicación de una sola página. Aceptado. Drivers: RT-02, RT-06, RT-11.
- [ADR-004](adr/ADR-004-base-de-datos.md): PostgreSQL con docker-compose. Aceptado. Drivers: RT-03, OB-01, RT-11.
- [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md): puertos con un adaptador por proveedor, elegido en el `.env`. Aceptado. Drivers: OB-03, RT-05, EAC-01, EAC-02, EAC-05, EAC-06.
- [ADR-006](adr/ADR-006-persistencia.md): SQLAlchemy 2 y Alembic detrás de repositorios, con bloqueo de la localidad para el cupo. Aceptado. Drivers: OB-01, RT-02, RT-03, EAC-03, EAC-05.
- [ADR-007](adr/ADR-007-reloj-como-puerto.md): puerto Reloj con reloj del sistema y controlable. Aceptado. Drivers: RT-04, OB-04, EAC-04.
- [ADR-008](adr/ADR-008-acceso-organizador.md): clave de administración única en el `.env`. Aceptado. Drivers: PA-08, S-03.
- [ADR-009](adr/ADR-009-libreria-qr.md): `qrcode[png]` para la imagen QR, solo en su adaptador. Aceptado. Drivers: RN-08, RT-02, PA-09.

Sergio registra su revisión de los ADR-002, 004, 006 y 007 en el pull request, como piden las [normas](equipo/normas.md).

## 8. Requisitos de calidad

Los escenarios completos con su medida están en los [drivers](drivers.md#2-escenarios-de-atributos-de-calidad). La prioridad sigue la [matriz de priorización](drivers.md#5-matriz-de-priorización).

- **EAC-01, cambiar la pasarela** (modificabilidad). Prioridad alta. ADR-001 y ADR-005. Se verifica en la validación de CU-07.
- **EAC-02, cambiar la mensajería** (modificabilidad). Prioridad alta. ADR-001 y ADR-005. Se verifica en la validación de CU-08.
- **EAC-03, integridad del cupo** (corrección funcional). Prioridad alta. ADR-004 y ADR-006. Se verifica en la validación de CU-06.
- **EAC-04, reloj controlable** (capacidad de ser probado). Prioridad alta. ADR-007. Se verifica en CU-09 y, para el cierre de venta, en CU-06.
- **EAC-05, pago pendiente y confirmación tardía** (tolerancia a fallos). Prioridad alta. ADR-005 y ADR-006. Se verifica en CU-07 y CU-10.
- **EAC-06, SIA no disponible** (interoperabilidad). Prioridad media. ADR-005. Se verifica en CU-06.
- **EAC-07, códigos de boleta** (integridad). Prioridad media. ADR-006. Se verifica en CU-08.

Los casos de uso construidos tienen su validación: [CU-01](../specs/001-registrar-evento/validacion.md), [CU-03](../specs/003-publicar-evento/validacion.md), [CU-04](../specs/004-cancelar-evento/), [CU-05](../specs/005-consultar-cartelera/validacion.md), [CU-06](../specs/006-reservar-boletas/validacion.md), [CU-07](../specs/007-pagar-reserva/validacion.md), [CU-08](../specs/008-emitir-boletas/validacion.md), [CU-09](../specs/009-vencer-reservas/validacion.md), [CU-10](../specs/010-procesar-confirmacion/validacion.md) y [CU-12](../specs/012-acceso-administracion/validacion.md). CU-02 y CU-11 no se construyeron (DT-05).

## 9. Riesgos y deuda técnica

Los riesgos del proyecto (R-01 a R-09) están en la [visión](vision.md#riesgos). Aquí van los riesgos técnicos que salen de los ADR y la deuda que aceptamos.

### Riesgos técnicos

- **R-10. Reglas de negocio que se cuelan en los adaptadores**, porque hexagonal tiene menos capas que Clean ([ADR-001](adr/ADR-001-estilo-arquitectonico.md)). Una regla fuera del núcleo no se puede probar con el reloj controlable. *Qué hacemos:* toda regla vive en el núcleo y se revisa en cada pull request con la [lista de verificación](equipo/checklist-revision.md).
- **R-11. Interbloqueos** si dos casos de uso bloquean filas en distinto orden ([ADR-006](adr/ADR-006-persistencia.md)). La base aborta una transacción y el usuario ve un error, pero nunca hay sobreventa. *Qué hacemos:* un orden fijo de bloqueos.
- **R-12. Reloj controlable activo por error** fuera de la demostración ([ADR-007](adr/ADR-007-reloj-como-puerto.md)). Cualquiera podría vencer reservas o cerrar la venta. *Qué hacemos:* solo existe con `RELOJ=controlable` y el README lo marca como exclusivo de la demostración.
- **R-13. El endpoint de notificaciones no valida quién llama** ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)). Una notificación falsa podría confirmar un pago. *Qué hacemos:* lo aceptamos con simulados (S-06); con una pasarela real se validaría en su adaptador.

### Deuda técnica

- **DT-01. Reembolso rechazado por la pasarela** ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)). *Regla (03/12/2026):* el sistema registra el fallo, no reintenta y notifica al comprador que se contacte directamente con la pasarela de pago. Es deuda porque el sistema no gestiona la devolución; los simulados siempre aprueban.
- **DT-02. Pago que queda `INICIADO`** si el proceso se cae entre las dos transacciones o la pasarela nunca responde ([ADR-006](adr/ADR-006-persistencia.md)). *Regla (03/12/2026):* no se consulta de nuevo a la pasarela. Cuando vence el plazo de 10 minutos, la reserva vence, el cupo se libera, el pago se marca `RECHAZADO` con el motivo "sin respuesta de la pasarela" y se notifica al comprador. *Ajuste (08/12/2026):* si la pasarela responde `APROBADO` después del vencimiento, se trata como confirmación tardía (RN-07): CU-10 confirma si hay cupo o reembolsa y avisa ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)). Sigue siendo deuda cuando la respuesta nunca llega: si la pasarela sí cobró, el comprador debe resolverlo con ella.
- **DT-03. Un proveedor nuevo obliga a editar una línea de `arranque.py`** ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)). No es solo configuración, aunque el núcleo no se toca. Lo aceptamos porque el enunciado permite agregar adaptadores.
- **DT-04. Las reservas de una misma localidad se atienden una por una** por el bloqueo, y no se ha probado con volumen real ([ADR-006](adr/ADR-006-persistencia.md), S-01, S-02). Lo aceptamos para la demostración.
- **DT-05. Casos de uso que no se construyeron** ([priorización](priorizacion.md), DP-05). *Al cierre de la iteración 2 (09/12/2026):*
  - **CU-02, editar un evento en borrador** (issue #35). El organizador no puede corregir un borrador desde el sistema (S-08).
  - **CU-11, consultar el estado de la reserva y del pago** (issue #34). El comprador ve el resultado al pagar y recibe los avisos, pero no puede volver a consultarlo.
- **DT-06. Cerrada (08/12/2026).** En la iteración 1 el pago aprobado confirmaba la reserva sin emitir boletas. Con CU-08, `EmitirBoletas` guarda las boletas en la misma transacción que confirma el pago, y el QR y el envío van después ([ADR-006](adr/ADR-006-persistencia.md), [plan de CU-08](../specs/008-emitir-boletas/plan.md)). Las reservas confirmadas antes de CU-08 quedan sin boletas (D-12 de su [spec](../specs/008-emitir-boletas/spec.md)). El cupo sigue contando las boletas pagadas por reservas `CONFIRMADA` ([vista lógica](vistas/01-logica.md)).
- **DT-07. Boletas que no llegan** ([spec de CU-08](../specs/008-emitir-boletas/spec.md), D-08 y D-09). *Regla (08/12/2026):* si falla el QR o el envío, el pago y las boletas quedan guardados, el fallo se registra y no se reintenta ni se reenvía. Es deuda porque el comprador no recibe sus boletas y la pantalla no se lo dice.
- **DT-08. Cancelación sin recuperación** ([spec de CU-04](../specs/004-cancelar-evento/spec.md)). Si el proceso se cae a mitad de la cancelación, los reembolsos y avisos que faltan no se completan; los pagos `APROBADO` de un evento `CANCELADO` se atienden a mano. Además, el reembolso se pide a la pasarela configurada en ese momento, aunque el cobro se haya hecho con otra. Es deuda porque RN-10 podría quedar incompleta.
- **DT-09. Publicaciones simultáneas del mismo evento** ([validación de CU-03](../specs/003-publicar-evento/validacion.md), O-02). Varias solicitudes simultáneas para publicar el mismo borrador responden como aceptadas (con 10, en 4 de 5 repeticiones respondieron 200 cinco de ellas); el estado final es correcto (`publicado`). *Causa:* al publicar se lee el evento sin bloquear su fila, así que varias transacciones lo ven en borrador. *Corrección propuesta:* bloquear la fila del evento al publicar (`SELECT ... FOR UPDATE`), como se bloquea la localidad al reservar ([ADR-006](adr/ADR-006-persistencia.md)). Es deuda porque la respuesta contradice la P-02 de la [spec de CU-03](../specs/003-publicar-evento/spec.md). *Estado (09/12/2026):* sigue abierta (issue #257). La cancelación (CU-04) ya agregó `RepositorioEventos.obtener_bloqueado`, que la corrección puede reutilizar.
- **DT-10. Margen de sobreventa en el límite del plazo** ([validación de CU-10](../specs/010-procesar-confirmacion/validacion.md), observación 1). La segunda transacción de CU-07 bloquea la reserva y el pago, pero no la localidad: si un "aprobado" llega justo antes de que venza la reserva y otra reserva cuenta el cupo antes de que CU-07 confirme, las dos podrían quedarse con el mismo cupo. No se ha reproducido; se deduce del código. *Corrección propuesta:* que CU-07 bloquee la localidad, en el orden del [ADR-006](adr/ADR-006-persistencia.md) (issue #265). Es deuda porque compromete OB-01.

## 10. Glosario

Cada concepto se llama igual en la documentación, el código, la base de datos, la API y las pantallas ([estándares](equipo/estandares.md#3-nombres)). Los nombres del código salen de la [vista lógica](vistas/01-logica.md) y la [vista de desarrollo](vistas/03-desarrollo.md).

### Negocio

- **Evento** (`Evento`): concierto, obra o conferencia, con nombre, fecha, hora de inicio, lugar y localidades.
- **Borrador, publicado, cancelado** (`EstadoEvento.BORRADOR`, `PUBLICADO`, `CANCELADO`): estados del evento. Solo el publicado sale en la cartelera.
- **Localidad** (`Localidad`): zona del escenario con su aforo y su precio en pesos.
- **Aforo** (`Localidad.aforo`): máximo de boletas de una localidad.
- **Cupo disponible** (`Localidad.cupo_disponible()`): aforo menos boletas pagadas y en reservas vigentes.
- **Cartelera** (`ConsultarCartelera`): lista de eventos publicados con su cupo.
- **Comprador** (`Comprador`): quien compra; se identifica con documento, correo y celular, sin contraseña.
- **Tipo de público** (`TipoPublico`): estudiante, egresado, ambos o ninguno, según el SIA.
- **Organizador** (rol de la parte `admin/`, con acceso por la clave de administración, [ADR-008](adr/ADR-008-acceso-organizador.md)): registra, publica y cancela eventos.
- **Reserva** (`Reserva`): apartado de 1 a 4 boletas de una localidad durante 10 minutos.
- **Reserva vigente** (`Reserva.esta_vigente(ahora)`): sin pago confirmado y todavía dentro del plazo según el Reloj.
- **Vencimiento** (`Reserva.vence_en`, `VencerReservas`): fin de los 10 minutos; libera el cupo.
- **Pago** (`Pago`, `ResultadoPago`): un intento de pago de una reserva, con su resultado.
- **Pago pendiente** (`EstadoPago.PENDIENTE`): la pasarela aún no responde; no deja intentar de nuevo.
- **Pago activo** (`Pago.esta_activo()`): iniciado, pendiente o aprobado; impide otro pago de la misma reserva.
- **Confirmación tardía** (`ProcesarConfirmacionPago`): llega cuando la reserva ya venció.
- **Reembolso** (`PasarelaPago.reembolsar()`, `EstadoPago.REEMBOLSADO`): devolución por el mismo medio de pago.
- **Boleta** (`Boleta`): comprobante de un cupo pagado, con código y QR.
- **Código de boleta** (`Boleta.codigo`): identificador único, aleatorio y no consecutivo.
- **Imagen QR** (`GeneradorQR`): imagen generada a partir del código.
- **Cierre de la venta** (`Evento.venta_abierta(ahora)`): desde la hora de inicio no hay reservas ni pagos.
- **Notificación** (`Notificacion`, `ServicioMensajeria`): mensaje al comprador con sus boletas o un aviso de reembolso o cancelación.

### Arquitectura

- **Núcleo** (`src/backend/nucleo/`): dominio, aplicación (los servicios de los casos de uso) y puertos.
- **Puerto** (`nucleo/puertos/entrada/` y `salida/`): interfaz del núcleo, con lo que ofrece o lo que necesita de afuera.
- **Servicio** (`nucleo/aplicacion/`, por ejemplo `ServicioReservarBoletas`): implementa un puerto de entrada.
- **Adaptador** (`src/backend/adaptadores/`): pieza fuera del núcleo que implementa o usa un puerto.
- **Simulado** (`PasarelaSimuladaA`, `PasarelaSimuladaB`, `MensajeriaConsola`, `MensajeriaArchivo`, `SIASimulado`): adaptador que imita un sistema externo sin conectarse a él.
- **Configuración** (`.env`, `arranque.py`): variables que eligen los adaptadores al arrancar.
- **Raíz de composición** (`src/backend/arranque.py`): donde se conecta cada puerto con su adaptador.
- **Reloj controlable** (`RelojControlable`): reloj que se puede adelantar en la demostración.
- **Unidad de trabajo** (`UnidadDeTrabajo`): lo que agrupa una transacción de la base de datos.
