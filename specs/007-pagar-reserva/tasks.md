# Tareas CU-07: Pagar reserva

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Estado: aprobadas en [#169](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/169) por Sergio Velásquez, 04/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md) desde el 04/12/2026

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo, es un sub-issue de máximo 4 h y termina en un commit con su ID (`T-07-NN`; `CC` es el número del caso de uso). Orden: de adentro hacia afuera. Estimaciones: propuesta del autor, que Mariana ajusta en la capacidad.

## Núcleo: dominio

- [x] T-07-01 Dominio `Pago` con sus estados, `esta_activo()`, `SolicitudPago` y `ResultadoPago`
      Archivos: src/backend/nucleo/dominio/pago.py
      Escenarios: CU07-E01 a E05, E09
      Depende de: TEC-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-07-02 `Reserva.confirmar()`
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU07-E01, E10
      Depende de: T-06-03 (crea `Reserva`)
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-07-03 Excepciones de dominio del pago (`ReservaNoEncontrada`, `ReservaVencida`, `PagoPendiente`, `ReservaYaPagada`; `VentaCerrada` viene de T-06-04)
      Archivos: src/backend/nucleo/dominio/excepciones.py
      Escenarios: CU07-E05 a E11
      Depende de: TEC-01, T-06-04
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Núcleo: puertos y aplicación

- [x] T-07-04 Puerto de salida `PasarelaPago` con `iniciar_pago`
      Archivos: src/backend/nucleo/puertos/salida/pasarela_pago.py
      Escenarios: CU07-E01, E02, E04, E12
      Depende de: T-07-01, TEC-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-07-05 Métodos de repositorio del pago y bloqueo de la reserva
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU07-E05, E09, E10, E11
      Depende de: T-07-01, TEC-04
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-07-06 Puerto de entrada `PagarReserva` con sus DTO
      Archivos: src/backend/nucleo/puertos/entrada/pagar_reserva.py
      Escenarios: CU07-E01
      Depende de: T-07-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-07-07 Servicio `ServicioPagarReserva`: validaciones, dos transacciones y resultado
      Archivos: src/backend/nucleo/aplicacion/pagar_reserva.py
      Escenarios: CU07-E01 a E11
      Depende de: T-07-02 a T-07-06, TEC-03, CU-06
      Responsable: Sergio Velásquez · Estimación: 1,25 h

## Adaptadores de salida: persistencia

- [x] T-07-08 Modelo del pago
      Archivos: src/backend/adaptadores/salida/persistencia/modelos.py
      Escenarios: CU07-E01
      Depende de: T-07-01, TEC-04
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-07-09 Migración del pago con el índice único parcial
      Archivos: src/backend/adaptadores/salida/persistencia/migraciones/
      Escenarios: CU07-E05, E09
      Depende de: T-07-08
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-07-10 Mapeo dominio ↔ modelo del pago
      Archivos: src/backend/adaptadores/salida/persistencia/mapeadores.py
      Escenarios: CU07-E01
      Depende de: T-07-08
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-07-11 Repositorio de pagos y bloqueos; traduce el índice único a la excepción de pago activo
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU07-E05, E09, E10, E11
      Depende de: T-07-03, T-07-05, T-07-10
      Responsable: Mariana García · Estimación: 0,5 h

## Adaptadores de salida: pasarelas

- [x] T-07-12 Adaptador `PasarelaSimuladaA`: respuestas por documento, referencia `A-` y línea de registro
      Archivos: src/backend/adaptadores/salida/pasarelas/pasarela_simulada_a.py (*propuesta*)
      Escenarios: CU07-E01, E02, E04, E12
      Depende de: T-07-04, TEC-02
      Responsable: Bairon Vásquez · Estimación: 0,75 h
- [x] T-07-13 Archivo de respuestas de la pasarela A
      Archivos: src/backend/adaptadores/salida/pasarelas/ (archivo de respuestas de A)
      Escenarios: CU07-E01, E02, E04
      Depende de: T-07-12
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-07-14 Adaptador `PasarelaSimuladaB`: igual que A, con referencia `B-`
      Archivos: src/backend/adaptadores/salida/pasarelas/pasarela_simulada_b.py (*propuesta*)
      Escenarios: CU07-E12
      Depende de: T-07-12
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-07-15 Archivo de respuestas de la pasarela B, con los mismos documentos que A
      Archivos: src/backend/adaptadores/salida/pasarelas/ (archivo de respuestas de B)
      Escenarios: CU07-E12
      Depende de: T-07-13, T-07-14
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Adaptador de entrada

- [x] T-07-16 Esquemas de la solicitud y la respuesta del pago
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU07-E01, E02, E04
      Depende de: T-07-06, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-07-17 Traducción de las excepciones del pago a HTTP
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU07-E05 a E11
      Depende de: T-07-03, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-07-18 Endpoint de pago
      Archivos: src/backend/adaptadores/entrada/api/rutas_comprador.py
      Escenarios: CU07-E01 a E11
      Depende de: T-07-06, T-07-16, T-07-17
      Responsable: Mariana García · Estimación: 0,5 h

## Composición

- [x] T-07-19 Conectar `PasarelaPago` según `PASARELA_PAGO` y entregar `ServicioPagarReserva` a la API
      Archivos: src/backend/arranque.py
      Escenarios: CU07-E01, E12
      Depende de: T-07-07, T-07-11, T-07-12, T-07-14, TEC-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Frontend y datos de demostración

- [x] T-07-20 Cliente de la API para pagar
      Archivos: src/frontend/src/app/api/
      Escenarios: CU07-E01
      Depende de: T-07-18, TEC-06
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-07-21 Componente de pago: resumen, resultado y errores
      Archivos: src/frontend/src/app/comprador/ (componente de pagar reserva)
      Escenarios: CU07-E01, E02, E04, E05
      Depende de: T-07-20
      Responsable: Bairon Vásquez · Estimación: 1,25 h
- [x] T-07-22 Compradores de prueba con los documentos de los archivos de respuestas
      Archivos: src/backend/scripts/ (script de datos de demostración)
      Escenarios: CU07-E01, E02, E04
      Depende de: T-07-13, T-07-15, TEC-07
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Validación

- [x] T-07-23 Validar los escenarios y llenar `validacion.md`
      Archivos: specs/007-pagar-reserva/validacion.md
      Escenarios: CU07-E01 a E12
      Depende de: T-07-01 a T-07-22
      Responsable: Bairon Vásquez · Estimación: 1 h

**Total: 9,75 h** con las estimaciones ajustadas del tablero (actualizado el 04/12/2026, E-06); la propuesta inicial era de 19 h, frente a 8 h en `drivers.md` 5.3. Por persona: Sergio 2,75 h, Mariana 2,25 h, Bairon 4,75 h.

## Equivalencias con las tareas anteriores (para actualizar el tablero)

| Tarea anterior | Horas iniciales | Tareas nuevas, con horas ajustadas |
|---|---|---|
| T-07-01 Dominio `Pago` y excepciones | 1,5 h | T-07-01 (0,25 h), T-07-02 (0,25 h), T-07-03 (0,25 h): 0,75 h |
| T-07-02 Caso de uso `PagarReserva` | 3 h | T-07-06 (0,25 h), T-07-07 (1,25 h): 1,5 h |
| T-07-03 Persistencia del pago | 3 h | T-07-05 (0,25 h), T-07-08 (0,25 h), T-07-09 (0,25 h), T-07-10 (0,25 h), T-07-11 (0,5 h): 1,5 h |
| T-07-04 Adaptador `PasarelaSimuladaA` | 2 h | T-07-04 (0,25 h), T-07-12 (0,75 h): 1 h |
| T-07-05 Adaptador `PasarelaSimuladaB` | 1,5 h | T-07-14 (0,5 h), T-07-19 (0,25 h): 0,75 h |
| T-07-06 Endpoint, esquemas y errores | 2 h | T-07-16 (0,25 h), T-07-17 (0,25 h), T-07-18 (0,5 h): 1 h |
| T-07-07 Pantalla de pago | 3 h | T-07-20 (0,25 h), T-07-21 (1,25 h): 1,5 h |
| T-07-08 Compradores de prueba y respuestas | 1 h | T-07-13 (0,25 h), T-07-15 (0,25 h), T-07-22 (0,25 h): 0,75 h |
| T-07-09 Validación | 2 h | T-07-23 (1 h) |

Los ID `T-07-NN` anteriores cambian de significado. Los sub-issues del tablero se renombran o se crean con esta tabla (tarea de Mariana).
