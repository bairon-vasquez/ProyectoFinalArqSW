# Tareas CU-04: Cancelar evento

Autora: Mariana García · Revisa: Sergio Velásquez · Estado: aprobadas en [#272](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/272) por Bairon Vásquez, 09/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo (un componente de Angular cuenta como uno; T-04-15 incluye la spec de CU-07 que cambia con ella) y termina en un commit con su ID. Orden: de adentro hacia afuera.

**Total:** 24 tareas, 12,25 h. La [priorización](../../docs/priorizacion.md) propuso 8 h para CU-04: el plan agrega la lista de publicados, el bloqueo del evento y los reembolsos por pago, así que se pasa por 4,25 h.

**Lo que no se hace aquí porque lo trae CU-10** (PR #253, aprobado): `ResultadoReembolso` y `Pago.reembolsar()` (T-10-01), `PasarelaPago.reembolsar` (T-10-03) y su implementación en las pasarelas simuladas (T-10-07). Estas tareas los reutilizan y no los crean de nuevo.

**Tareas que se integran en el mismo pull request**, porque por separado no pasan la verificación o el backend no arranca:

- `T-04-05` con `T-04-08`, `T-04-06` con `T-04-09` y `T-04-07` con `T-04-10`: los métodos abstractos nuevos exigen su implementación.
- `T-04-19` con `T-04-20`: sin el servicio que entrega `arranque.py`, la aplicación no se crea.

**Antes de empezar** deben estar en `main`: CU-10 (#253) y T-09-11 y T-09-12 de CU-09. CU-08 ya está integrado (T-08-18 incluida).

## Núcleo: dominio

- [x] T-04-01 Excepción `EventoNoPublicado`
      Archivos: src/backend/nucleo/dominio/excepciones.py
      Escenarios: CU04-E06, E07
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-02 `Evento.cancelar()`, solo desde `PUBLICADO`
      Archivos: src/backend/nucleo/dominio/evento.py
      Escenarios: CU04-E01, E02, E05, E06, E07, E19
      Depende de: T-04-01
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-03 `Reserva.anular()`, solo desde `VIGENTE`
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU04-E01, E15
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-04 `Boleta.reembolsar()`
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU04-E01, E14
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h

## Núcleo: puertos de salida

- [x] T-04-05 `RepositorioEventos.obtener_bloqueado(evento_id)`: bloquea el evento y sus localidades
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU04-E06, E07, E08, E15
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-06 `RepositorioReservas.listar_del_evento_bloqueadas(evento_id)` y `reembolsar_boletas(reserva_id)`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU04-E01, E10, E11, E14, E15, E20, E21
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-07 `RepositorioPagos.obtener_activo_bloqueado(reserva_id)`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU04-E01, E10, E11, E12, E14
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h

## Adaptadores: persistencia

- [x] T-04-08 Implementar `obtener_bloqueado` con `FOR UPDATE` en el evento y sus localidades
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioEventosSQL`)
      Escenarios: CU04-E06, E07, E08, E15
      Depende de: T-04-05
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-04-09 Implementar `listar_del_evento_bloqueadas` (por identificador) y `reembolsar_boletas`
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioReservasSQL`)
      Escenarios: CU04-E01, E10, E11, E14, E15, E20, E21
      Depende de: T-04-04, T-04-06
      Responsable: Mariana García · Estimación: 0,75 h
- [x] T-04-10 Implementar `obtener_activo_bloqueado`
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioPagosSQL`)
      Escenarios: CU04-E01, E10, E11, E12, E14
      Depende de: T-04-07
      Responsable: Mariana García · Estimación: 0,5 h

## Núcleo: puerto de entrada y servicio

- [x] T-04-11 Puerto de entrada `CancelarEvento` (`cancelar` y `listar_publicados`) con sus DTO y el resumen de D-12
      Archivos: src/backend/nucleo/puertos/entrada/cancelar_evento.py
      Escenarios: CU04-E01, E05, E16
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-04-12 `ServicioCancelarEvento`: primera transacción, sin llamadas externas (bloquea, cancela el evento, anula las reservas vigentes y anota reembolsos y avisos)
      Archivos: src/backend/nucleo/aplicacion/cancelar_evento.py
      Escenarios: CU04-E01, E02, E05, E06, E07, E08, E10, E11, E15, E19, E20, E21
      Depende de: T-04-02, T-04-03, T-04-08, T-04-09, T-04-10, T-04-11
      Responsable: Mariana García · Estimación: 1 h
- [x] T-04-13 `ServicioCancelarEvento`: un reembolso por pago aprobado de una reserva confirmada, fuera de la transacción; el rechazo o la falta de respuesta se registran
      Archivos: src/backend/nucleo/aplicacion/cancelar_evento.py
      Escenarios: CU04-E01, E12, E14, E17, E19
      Depende de: T-04-12, T-10-01, T-10-03
      Responsable: Mariana García · Estimación: 1 h
- [x] T-04-14 `ServicioCancelarEvento`: un aviso por comprador después de los reembolsos; el fallo se registra y no se reintenta
      Archivos: src/backend/nucleo/aplicacion/cancelar_evento.py
      Escenarios: CU04-E01, E10, E11, E12, E13, E18, E21
      Depende de: T-04-13, T-08-04
      Responsable: Mariana García · Estimación: 0,75 h
- [x] T-04-15 Pagar una reserva anulada lanza `EventoNoDisponible("El evento fue cancelado.")`, antes de evaluar el plazo; actualiza la spec de CU-07
      Archivos: src/backend/nucleo/aplicacion/pagar_reserva.py, specs/007-pagar-reserva/spec.md
      Escenarios: CU04-E03
      Depende de: T-04-03, T-10-13
      Responsable: Mariana García · Estimación: 0,25 h

## Adaptadores: API

- [x] T-04-16 Esquema del resumen de la cancelación y de la lista de publicados
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU04-E01, E16
      Depende de: T-04-11
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-17 `EventoNoPublicado` responde 409, con el estado en el mensaje
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU04-E06, E07, E08
      Depende de: T-04-01
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-18 Rutas `GET /eventos/publicados` y `POST /eventos/{evento_id}/cancelacion`, dentro del router protegido de CU-12
      Archivos: src/backend/adaptadores/entrada/api/rutas_admin.py
      Escenarios: CU04-E01, E09, E16
      Depende de: T-04-11, T-04-16, T-04-17
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-04-19 Parámetro `cancelar_evento` en `crear_aplicacion`, entre las rutas protegidas
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU04-E09
      Depende de: T-04-18
      Responsable: Mariana García · Estimación: 0,25 h

## Composición

- [x] T-04-20 `crear_cancelar_evento`: unidad de trabajo, pasarela y mensajería, y su entrega a la aplicación
      Archivos: src/backend/arranque.py
      Escenarios: CU04-E01, E17, E18
      Depende de: T-04-14, T-04-19, T-08-18
      Responsable: Mariana García · Estimación: 0,5 h

## Frontend

- [x] T-04-21 Cliente de la API: listar publicados y cancelar, con la clave
      Archivos: src/frontend/src/app/api/eventos-api.ts
      Escenarios: CU04-E16
      Depende de: T-04-18
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-04-22 Pantalla `cancelar-evento`: lista de publicados, confirmación y resumen
      Archivos: src/frontend/src/app/admin/cancelar-evento/ (componente, plantilla y estilos)
      Escenarios: CU04-E16
      Depende de: T-04-21
      Responsable: Mariana García · Estimación: 1,5 h
- [x] T-04-23 Ruta de la pantalla dentro de la administración
      Archivos: src/frontend/src/app/admin/admin.routes.ts
      Escenarios: CU04-E16
      Depende de: T-04-22
      Responsable: Mariana García · Estimación: 0,25 h

## Validación

- [x] T-04-24 Validar los escenarios y llenar `validacion.md`, con una base temporal fuera del repositorio
      Archivos: specs/004-cancelar-evento/validacion.md
      Escenarios: CU04-E01 a E21
      Depende de: T-04-20, T-04-23, T-09-12
      Responsable: Mariana García · Estimación: 1,5 h

**Escenarios sin tarea de código propia:**

- **CU04-E02** (sale de la cartelera) y **CU04-E04** (un cancelado no se publica, que valida también CU03-E06) los cumple lo que ya existe, porque la cartelera y la publicación solo aceptan eventos `PUBLICADO` y `BORRADOR`; T-04-02 pone el estado `CANCELADO` y T-04-24 los comprueba.
- **CU04-E10, E11 y E20** dependen de CU-10 (#253); T-10-16 ya validó la D-13 de este caso de uso.
- **CU04-E12** usa una pasarela de prueba que rechaza el reembolso y **E13** una mensajería que falla, ambas solo en la validación y fuera del repositorio.
- **CU04-E21** necesita T-09-11 y T-09-12 de CU-09 (el aviso del pago iniciado que nunca responde).
