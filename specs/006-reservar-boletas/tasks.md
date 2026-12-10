# Tareas CU-06: Reservar boletas

Autor: Sergio Velásquez · Revisa: Mariana García ([roles.md](../../docs/equipo/roles.md)) · Estado: aprobadas en [#167](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/167) por Bairon Vásquez, 04/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md) desde el 04/12/2026

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo, es un sub-issue de máximo 4 h y termina en un commit con su ID (`T-06-NN`; `CC` es el número del caso de uso). Orden: de adentro hacia afuera. Estimaciones: propuesta del autor, que Mariana ajusta en la capacidad.

## Núcleo: dominio

- [x] T-06-01 Dominio `Comprador` y `TipoPublico`
      Archivos: src/backend/nucleo/dominio/comprador.py
      Escenarios: CU06-E02, E03, E04, E06, E07
      Depende de: TEC-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-06-02 `Localidad.cupo_disponible`, `Evento.venta_abierta(ahora)` y estado `PUBLICADO`
      Archivos: src/backend/nucleo/dominio/evento.py
      Escenarios: CU06-E12, E15, E16
      Depende de: TEC-01, T-01-01 (crea `Evento` y `Localidad`)
      Responsable: Sergio Velásquez · Estimación: 0,75 h
- [x] T-06-03 Dominio `Reserva`: cantidad de 1 a 4, `vence_en`, `esta_vigente(ahora)`, `con_descuento` y monto con redondeo al peso
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU06-E01, E02, E03, E04, E05, E08, E17, E18
      Depende de: T-06-01, T-06-02
      Responsable: Sergio Velásquez · Estimación: 1 h
- [x] T-06-04 Excepciones de dominio de CU-06 (`LocalidadNoEncontrada`, `EventoNoDisponible`, `VentaCerrada`, `CantidadInvalida`, `LimiteBoletasExcedido`, `CupoAgotado`, SIA no disponible y documento no encontrado)
      Archivos: src/backend/nucleo/dominio/excepciones.py
      Escenarios: CU06-E06, E07, E08, E09, E10, E12, E13, E14, E15, E16, E20
      Depende de: TEC-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Núcleo: puertos y aplicación

- [x] T-06-05 Puerto de salida `ConsultaSIA`
      Archivos: src/backend/nucleo/puertos/salida/consulta_sia.py
      Escenarios: CU06-E02 a E07
      Depende de: T-06-01, T-06-04
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-06-06 Métodos de repositorio de la reserva (`obtener_o_crear_bloqueado`, `obtener_localidad_bloqueada`, `contar_boletas_ocupadas`, `contar_boletas_del_comprador`, `tiene_descuento_en_evento`, `agregar`)
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU06-E09 a E14, E17
      Depende de: T-06-03, TEC-04
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-06-07 Puerto de entrada `ReservarBoletas` con sus DTO (`SolicitudReserva`, `ReservaCreada`)
      Archivos: src/backend/nucleo/puertos/entrada/reservar_boletas.py
      Escenarios: CU06-E01, E06
      Depende de: T-06-03
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-06-08 Servicio `ServicioReservarBoletas`: SIA fuera de la transacción, bloqueos en orden, máximo de 4, cupo y aviso de tarifa general
      Archivos: src/backend/nucleo/aplicacion/reservar_boletas.py
      Escenarios: CU06-E01 a E17
      Depende de: T-06-04, T-06-05, T-06-06, T-06-07, TEC-03
      Responsable: Sergio Velásquez · Estimación: 1,5 h

## Adaptadores de salida

- [x] T-06-09 Modelos de comprador y reserva
      Archivos: src/backend/adaptadores/salida/persistencia/modelos.py
      Escenarios: CU06-E01
      Depende de: TEC-04, T-06-03
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-06-10 Migración de comprador y reserva con el `CHECK` de 1 a 4 boletas
      Archivos: src/backend/adaptadores/salida/persistencia/migraciones/
      Escenarios: CU06-E08
      Depende de: T-06-09
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-06-11 Mapeo dominio ↔ modelos de comprador y reserva
      Archivos: src/backend/adaptadores/salida/persistencia/mapeadores.py
      Escenarios: CU06-E01
      Depende de: T-06-09
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-06-12 Repositorios con bloqueo (`with_for_update`) y conteos con `ahora`
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU06-E09 a E14, E17
      Depende de: T-06-06, T-06-11
      Responsable: Mariana García · Estimación: 1 h
- [x] T-06-13 Adaptador `SIASimulado`: lee `SIA_DATOS`, documento no encontrado, documento "sin respuesta" y línea de registro
      Archivos: src/backend/adaptadores/salida/sia/sia_simulado.py
      Escenarios: CU06-E02 a E07
      Depende de: T-06-05, TEC-02
      Responsable: Bairon Vásquez · Estimación: 0,75 h
- [x] T-06-14 Datos del SIA simulado: estudiante, egresado, ambos y un documento "sin respuesta"
      Archivos: src/backend/adaptadores/salida/sia/datos/sia.json
      Escenarios: CU06-E02, E03, E04, E06
      Depende de: T-06-13
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Composición

- [x] T-06-15 Conectar `ConsultaSIA` según `SIA` y entregar `ServicioReservarBoletas` a la API
      Archivos: src/backend/arranque.py
      Escenarios: CU06-E01, E06
      Depende de: T-06-08, T-06-12, T-06-13, TEC-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Adaptador de entrada

- [x] T-06-16 Esquemas de la solicitud y la respuesta de reserva
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU06-E01, E19
      Depende de: T-06-07, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-06-17 Traducción de las excepciones de CU-06 a HTTP
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU06-E08, E09, E10, E12, E15, E16, E20
      Depende de: T-06-04, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-06-18 Endpoint de reserva
      Archivos: src/backend/adaptadores/entrada/api/rutas_comprador.py
      Escenarios: CU06-E01 a E20
      Depende de: T-06-15, T-06-16, T-06-17
      Responsable: Mariana García · Estimación: 0,5 h

## Frontend y datos de demostración

- [x] T-06-19 Componente del formulario de reserva con el cliente de la API
      Archivos: src/frontend/src/app/comprador/ (componente de reservar boletas)
      Escenarios: CU06-E01, E06, E08, E12, E19
      Depende de: T-06-18, TEC-06
      Responsable: Bairon Vásquez · Estimación: 1,5 h
- [x] T-06-20 Compradores de prueba con los documentos del SIA simulado y uno de público general
      Archivos: src/backend/scripts/ (script de datos de demostración)
      Escenarios: CU06-E01 a E07
      Depende de: T-06-14, TEC-07
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Validación

- [x] T-06-21 Validar los escenarios, incluida la concurrencia, y llenar `validacion.md`
      Archivos: specs/006-reservar-boletas/validacion.md
      Escenarios: CU06-E01 a E20
      Depende de: T-06-01 a T-06-20
      Responsable: Sergio Velásquez · Estimación: 1,5 h

**Total: 12 h** con las estimaciones ajustadas del tablero (actualizado el 04/12/2026, E-06); la propuesta inicial era de 24 h, frente a 10 h en `drivers.md` 5.3. Por persona: Sergio 6 h, Mariana 3 h, Bairon 3 h.

## Equivalencias con las tareas anteriores (para actualizar el tablero)

| Tarea anterior | Horas iniciales | Tareas nuevas, con horas ajustadas |
|---|---|---|
| T-06-01 Dominio `Comprador`, `TipoPublico`, `Localidad.cupo_disponible`, `Evento.venta_abierta` | 2 h | T-06-01 (0,25 h), T-06-02 (0,75 h): 1 h |
| T-06-02 Dominio `Reserva` y excepciones | 3 h | T-06-03 (1 h), T-06-04 (0,25 h): 1,25 h |
| T-06-03 Puerto `ConsultaSIA` y métodos de repositorio | 1 h | T-06-05 (0,25 h), T-06-06 (0,25 h), T-06-07 (0,25 h): 0,75 h |
| T-06-04 Caso de uso `ReservarBoletas` | 3 h | T-06-08 (1,5 h) |
| T-06-05 Persistencia de comprador y reserva | 4 h | T-06-09 (0,5 h), T-06-10 (0,25 h), T-06-11 (0,25 h), T-06-12 (1 h): 2 h |
| T-06-06 Adaptador `SIASimulado` | 2 h | T-06-13 (0,75 h), T-06-15 (0,25 h): 1 h |
| T-06-07 Endpoint, esquemas y errores | 2 h | T-06-16 (0,25 h), T-06-17 (0,25 h), T-06-18 (0,5 h): 1 h |
| T-06-08 Formulario de reserva | 3 h | T-06-19 (1,5 h) |
| T-06-09 Archivo del SIA y compradores de prueba | 1 h | T-06-14 (0,25 h), T-06-20 (0,25 h): 0,5 h |
| T-06-10 Validación | 3 h | T-06-21 (1,5 h) |

Los IDs `T-06-01` a `T-06-10` cambian de significado. Los sub-issues del tablero se renombran o se crean con esta tabla (tarea de Mariana).
