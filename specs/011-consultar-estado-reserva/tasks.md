# Tareas CU-11: Consultar el estado de la reserva y del pago

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Estado: aprobadas en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo (un componente de Angular cuenta como uno) y termina en un commit con su ID.

**Total:** 14 tareas, 3,75 h.

**Tareas que se integran en el mismo pull request**, porque por separado no pasan la verificación: `T-11-02` con `T-11-04`, `T-11-03` con `T-11-05` y `T-11-09` con `T-11-10`.

## Núcleo

- [x] T-11-01 Puerto de entrada `ConsultarEstadoReserva` con sus DTO
      Archivos: src/backend/nucleo/puertos/entrada/consultar_estado_reserva.py
      Escenarios: CU11-E01, E02, E10
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-11-02 `RepositorioEventos.obtener_por_localidad(localidad_id)`, sin bloqueo
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU11-E01
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-11-03 `RepositorioPagos.obtener_ultimo(reserva_id)`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU11-E02, E04, E05, E08
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Adaptadores: persistencia

- [x] T-11-04 Implementar `obtener_por_localidad`
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioEventosSQL`)
      Escenarios: CU11-E01
      Depende de: T-11-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-11-05 Implementar `obtener_ultimo`
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioPagosSQL`)
      Escenarios: CU11-E02, E04, E05, E08
      Depende de: T-11-03
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Núcleo: servicio

- [x] T-11-06 `ServicioConsultarEstadoReserva`: comprueba el documento, decide el vencimiento con el Reloj y no guarda nada
      Archivos: src/backend/nucleo/aplicacion/consultar_estado_reserva.py
      Escenarios: CU11-E01 a E09, E11
      Depende de: T-11-01, T-11-02, T-11-03
      Responsable: Bairon Vásquez · Estimación: 0,5 h

## Adaptadores: API

- [x] T-11-07 Esquemas de la solicitud y la respuesta
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU11-E01, E10
      Depende de: T-11-01
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-11-08 Ruta `POST /reservas/consulta`
      Archivos: src/backend/adaptadores/entrada/api/rutas_comprador.py
      Escenarios: CU11-E01, E09, E10
      Depende de: T-11-07
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-11-09 Parámetro `consultar_estado` en `crear_aplicacion`
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU11-E01
      Depende de: T-11-08
      Responsable: Bairon Vásquez · Estimación: 0,1 h

## Composición

- [x] T-11-10 `crear_consultar_estado_reserva` y su entrega a la aplicación
      Archivos: src/backend/arranque.py
      Escenarios: CU11-E01
      Depende de: T-11-04, T-11-05, T-11-06, T-11-09
      Responsable: Bairon Vásquez · Estimación: 0,15 h

## Frontend

- [x] T-11-11 Cliente de la API: consultar el estado
      Archivos: src/frontend/src/app/api/reservas-api.ts
      Escenarios: CU11-E12
      Depende de: T-11-08
      Responsable: Bairon Vásquez · Estimación: 0,15 h
- [x] T-11-12 Pantalla `consultar-estado-reserva`: formulario, resultado y error
      Archivos: src/frontend/src/app/comprador/consultar-estado-reserva/
      Escenarios: CU11-E12
      Depende de: T-11-11
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-11-13 Ruta `/comprador/estado`
      Archivos: src/frontend/src/app/comprador/comprador.routes.ts
      Escenarios: CU11-E12
      Depende de: T-11-12
      Responsable: Bairon Vásquez · Estimación: 0,1 h

## Validación

- [x] T-11-14 Validar los escenarios y llenar `validacion.md`, con una base temporal fuera del repositorio
      Archivos: specs/011-consultar-estado-reserva/validacion.md
      Escenarios: CU11-E01 a E12
      Depende de: T-11-10, T-11-13
      Responsable: Bairon Vásquez · Estimación: 0,5 h
