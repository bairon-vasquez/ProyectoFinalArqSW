# Tareas CU-09: Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Estado: aprobadas en [#267](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/267) por Mariana García, 09/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Una tarea por commit, de adentro hacia afuera. `T-09-03` y `T-09-04` se integran en el mismo pull request, porque los métodos abstractos nuevos exigen su implementación.

**Total:** 13 tareas, 5,25 h.

## Núcleo

- [x] T-09-01 `Reserva.vencer(ahora)` y `Reserva.cumplio_su_plazo(ahora)`
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU09-E01, E02, E06, E11, E17
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-09-02 `Pago.rechazar_sin_respuesta()`
      Archivos: src/backend/nucleo/dominio/pago.py
      Escenarios: CU09-E07, E08, E10, E17
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-09-03 Métodos `listar_por_vencer` y `obtener_iniciado_bloqueado`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU09-E01, E10, E17
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Adaptadores: persistencia

- [x] T-09-04 Implementar los dos métodos nuevos
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU09-E01, E10, E11, E17
      Depende de: T-09-03
      Responsable: Sergio Velásquez · Estimación: 0,5 h

## Núcleo: puerto y servicio

- [x] T-09-05 Puerto de entrada `VencerReservas` con su DTO
      Archivos: src/backend/nucleo/puertos/entrada/vencer_reservas.py
      Escenarios: CU09-E01
      Depende de: ninguna
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-09-06 `ServicioVencerReservas`: vence cada reserva en su transacción y rechaza el pago iniciado (sin aviso)
      Archivos: src/backend/nucleo/aplicacion/vencer_reservas.py
      Escenarios: CU09-E01 a E11, E17
      Depende de: T-09-01, T-09-02, T-09-03, T-09-05
      Responsable: Sergio Velásquez · Estimación: 1 h

## Adaptadores de entrada y composición

- [x] T-09-07 Tarea periódica cada 30 segundos
      Archivos: src/backend/adaptadores/entrada/tarea_vencimiento.py
      Escenarios: CU09-E01, E12
      Depende de: T-09-05
      Responsable: Sergio Velásquez · Estimación: 0,5 h
- [x] T-09-08 Parámetro `vencer_reservas` en `crear_aplicacion`
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU09-E01, E12, E13
      Depende de: T-09-07
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-09-09 `crear_vencer_reservas`, con un servicio nuevo en cada ciclo
      Archivos: src/backend/arranque.py
      Escenarios: CU09-E01, E12, E13
      Depende de: T-09-04, T-09-06, T-09-08
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-09-10 Agregar la tarea periódica al árbol de la vista de desarrollo
      Archivos: docs/vistas/03-desarrollo.md
      Escenarios: CU09-E01
      Depende de: T-09-07
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Aviso al comprador (espera a CU-08)

- [x] T-09-11 Enviar el aviso después de confirmar; su fallo se registra
      Archivos: src/backend/nucleo/aplicacion/vencer_reservas.py
      Escenarios: CU09-E10, E14, E17
      Depende de: T-09-06, T-08-04
      Responsable: Sergio Velásquez · Estimación: 0,5 h
- [x] T-09-12 Entregar compradores y mensajería al servicio
      Archivos: src/backend/arranque.py
      Escenarios: CU09-E10, E14, E17
      Depende de: T-09-11, T-08-11, T-08-18
      Responsable: Sergio Velásquez · Estimación: 0,25 h

## Validación

- [x] T-09-13 Validar los escenarios y llenar `validacion.md`
      Archivos: specs/009-vencer-reservas/validacion.md
      Escenarios: CU09-E01 a E17
      Depende de: T-09-09, T-09-12
      Responsable: Sergio Velásquez · Estimación: 0,75 h

**CU09-E15 y E16** se implementan y validan en CU-10; aquí no tienen tareas de código.
