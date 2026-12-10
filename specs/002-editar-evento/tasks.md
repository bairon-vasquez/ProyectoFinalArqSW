# Tareas CU-02: Editar evento en borrador

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Estado: aprobadas en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo (un componente de Angular cuenta como uno) y termina en un commit con su ID.

**Total:** 16 tareas, 4,5 h.

**Tareas que se integran en el mismo pull request**, porque por separado no pasan la verificación: `T-02-03` con `T-02-04` y `T-02-09` con `T-02-10`.

## Núcleo

- [x] T-02-01 `Evento.editar(...)`: solo en borrador, con las validaciones del registro
      Archivos: src/backend/nucleo/dominio/evento.py
      Escenarios: CU02-E01 a E05, E08
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-02-02 Puerto de entrada `EditarEvento` con su DTO
      Archivos: src/backend/nucleo/puertos/entrada/editar_evento.py
      Escenarios: CU02-E01, E02
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-02-03 `RepositorioEventos.reemplazar(evento)`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU02-E01, E02
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,1 h

## Adaptadores: persistencia

- [x] T-02-04 Implementar `reemplazar`, borrando las localidades anteriores antes de insertar
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py (`RepositorioEventosSQL`)
      Escenarios: CU02-E01, E02
      Depende de: T-02-03
      Responsable: Bairon Vásquez · Estimación: 0,5 h

## Núcleo: servicios

- [x] T-02-05 `ServicioEditarEvento`
      Archivos: src/backend/nucleo/aplicacion/editar_evento.py
      Escenarios: CU02-E01 a E06, E08
      Depende de: T-02-01, T-02-02, T-02-03
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-02-06 Publicar bloquea el evento (DT-09, issue #257)
      Archivos: src/backend/nucleo/aplicacion/publicar_evento.py
      Escenarios: CU02-E09
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Adaptadores: API

- [x] T-02-07 Traducción del esquema del evento al DTO de edición
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU02-E01, E03
      Depende de: T-02-02
      Responsable: Bairon Vásquez · Estimación: 0,1 h
- [x] T-02-08 Ruta `PUT /eventos/{evento_id}`, protegida
      Archivos: src/backend/adaptadores/entrada/api/rutas_admin.py
      Escenarios: CU02-E01, E04, E06, E07
      Depende de: T-02-07
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-02-09 Parámetro `editar_evento` en `crear_aplicacion`
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU02-E07
      Depende de: T-02-08
      Responsable: Bairon Vásquez · Estimación: 0,1 h

## Composición

- [x] T-02-10 `crear_editar_evento` y su entrega a la aplicación
      Archivos: src/backend/arranque.py
      Escenarios: CU02-E01
      Depende de: T-02-04, T-02-05, T-02-09
      Responsable: Bairon Vásquez · Estimación: 0,15 h

## Frontend

- [x] T-02-11 Cliente de la API: editar, con la clave
      Archivos: src/frontend/src/app/api/eventos-api.ts
      Escenarios: CU02-E10
      Depende de: T-02-08
      Responsable: Bairon Vásquez · Estimación: 0,1 h
- [x] T-02-12 Pantalla `editar-evento`: formulario con los datos actuales
      Archivos: src/frontend/src/app/admin/editar-evento/
      Escenarios: CU02-E10
      Depende de: T-02-11
      Responsable: Bairon Vásquez · Estimación: 0,75 h
- [x] T-02-13 Ruta de la pantalla
      Archivos: src/frontend/src/app/admin/admin.routes.ts
      Escenarios: CU02-E10
      Depende de: T-02-12
      Responsable: Bairon Vásquez · Estimación: 0,1 h
- [x] T-02-14 Enlace "Editar" en la lista de borradores
      Archivos: src/frontend/src/app/admin/publicar-evento/
      Escenarios: CU02-E10
      Depende de: T-02-13
      Responsable: Bairon Vásquez · Estimación: 0,1 h

## Validación y documentación

- [x] T-02-15 Validar los escenarios y llenar `validacion.md`, incluida la concurrencia y CU03-E04
      Archivos: specs/002-editar-evento/validacion.md
      Escenarios: CU02-E01 a E10
      Depende de: T-02-06, T-02-10, T-02-14
      Responsable: Bairon Vásquez · Estimación: 0,75 h
- [x] T-02-16 Actualizar la arquitectura (DT-05, DT-09 y sección 8) y la vista de desarrollo
      Archivos: docs/arquitectura.md, docs/vistas/03-desarrollo.md
      Escenarios: ninguno (documentación)
      Depende de: T-02-15, T-11-14
      Responsable: Bairon Vásquez · Estimación: 0,25 h
