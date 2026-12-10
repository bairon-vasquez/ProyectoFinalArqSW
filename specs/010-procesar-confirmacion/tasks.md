# Tareas CU-10: Procesar la confirmación de la pasarela

Autor: Sergio Velásquez · Revisa: Mariana García · Estado: aprobadas en [#253](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/253) por Bairon Vásquez y Mariana García, 09/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo (T-10-13 incluye la spec que cambia con ella), es de máximo 4 h y termina en un commit con su ID. Orden: de adentro hacia afuera.

**Total:** 16 tareas, 11,75 h.

**Tareas que se integran en el mismo pull request**, porque por separado no pasan la verificación o el backend no arranca:

- `T-10-03` y `T-10-07`: los métodos abstractos nuevos de la pasarela exigen su implementación.
- `T-10-04` y `T-10-08`: lo mismo con los repositorios.
- `T-10-13` y `T-10-14`: `ServicioPagarReserva` pide un argumento que entrega `arranque.py`.

**Esperan a CU-08** (tareas de Bairon, que aquí no se implementan): `T-10-12` a `T-08-18`; `T-10-13` a `T-08-07`; `T-10-14` a `T-08-19`. `T-10-15` y `T-10-16` van detrás.

## Núcleo: dominio

- [x] T-10-01 `ResultadoReembolso` y `Pago.reembolsar()`
      Archivos: src/backend/nucleo/dominio/pago.py
      Escenarios: CU10-E05, E14
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-02 Excepciones `PagoNoEncontrado` y `NotificacionInvalida`
      Archivos: src/backend/nucleo/dominio/excepciones.py
      Escenarios: CU10-E13
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Núcleo: puertos y aplicación

- [x] T-10-03 `PasarelaPago`: `interpretar_notificacion` y `reembolsar`
      Archivos: src/backend/nucleo/puertos/salida/pasarela_pago.py
      Escenarios: CU10-E01, E05, E13, E14, E16
      Depende de: T-10-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-04 Lecturas sin bloqueo de pago (por id y por referencia) y de reserva
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU10-E01, E09, E13
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-05 Puerto de entrada `ProcesarConfirmacionPago` y su DTO
      Archivos: src/backend/nucleo/puertos/entrada/procesar_confirmacion_pago.py
      Escenarios: CU10-E01, E19, E20, E22
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-06 `ServicioProcesarConfirmacionPago`: notificación, regla de aprobación, reembolso y avisos
      Archivos: src/backend/nucleo/aplicacion/procesar_confirmacion_pago.py
      Escenarios: CU10-E01 a E14, E17 a E22
      Depende de: T-10-01 a T-10-05
      Responsable: Sergio Velásquez · Estimación: 3 h

## Adaptadores de salida

- [x] T-10-07 Pasarelas simuladas: interpretar la notificación y reembolsar (la clase base atiende a las dos)
      Archivos: src/backend/adaptadores/salida/pasarelas/pasarela_simulada_a.py
      Escenarios: CU10-E05, E13, E16
      Depende de: T-10-02, T-10-03
      Responsable: Sergio Velásquez · Estimación: 0,5 h
- [x] T-10-08 Repositorios: las lecturas nuevas
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU10-E01, E09, E13
      Depende de: T-10-04
      Responsable: Sergio Velásquez · Estimación: 0,5 h

## Adaptador de entrada

- [x] T-10-09 Ruta `POST /notificaciones/pagos`
      Archivos: src/backend/adaptadores/entrada/api/rutas_notificaciones_pago.py, src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU10-E01, E12, E13
      Depende de: T-10-03, T-10-05
      Responsable: Sergio Velásquez · Estimación: 0,5 h
- [x] T-10-10 `PagoNoEncontrado` 404 y `NotificacionInvalida` 422
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU10-E13
      Depende de: T-10-02
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-11 Registrar la ruta en `crear_aplicacion`
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU10-E01
      Depende de: T-10-09
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Composición y CU-07

- [x] T-10-12 `crear_procesar_confirmacion`: un servicio por solicitud, con la misma unidad de trabajo que `EmitirBoletas`
      Archivos: src/backend/arranque.py
      Escenarios: CU10-E01, E04, E16, E18
      Depende de: T-10-06 a T-10-11, **T-08-18**
      Responsable: Sergio Velásquez · Estimación: 0,75 h
- [x] T-10-13 `ServicioPagarReserva` entrega a CU-10 el aprobado de una reserva vencida o anulada, o desde la hora de inicio; actualiza la spec de CU-07
      Archivos: src/backend/nucleo/aplicacion/pagar_reserva.py, specs/007-pagar-reserva/spec.md
      Escenarios: CU10-E19, E20, E22
      Depende de: T-10-05, **T-08-07**
      Responsable: Sergio Velásquez · Estimación: 1 h
- [x] T-10-14 `crear_pagar_reserva` entrega CU-10 a CU-07
      Archivos: src/backend/arranque.py
      Escenarios: CU10-E19, E20, E22
      Depende de: T-10-12, T-10-13, **T-08-19**
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-10-15 Pantalla de pago: textos de reembolso y de reembolso fallido
      Archivos: src/frontend/src/app/comprador/pagar-reserva/pagar-reserva.html
      Escenarios: CU10-E14, E19, E20, E22
      Depende de: T-10-13
      Responsable: Sergio Velásquez · Estimación: 0,5 h

## Validación

- [x] T-10-16 Validación de CU-10, incluidos CU09-E09, E15, E16 y la D-13 de CU-04
      Archivos: specs/010-procesar-confirmacion/validacion.md
      Escenarios: CU10-E01 a E22
      Depende de: T-10-01 a T-10-15
      Responsable: Sergio Velásquez · Estimación: 3 h
