# Tareas CU-12: Acceder a la parte de administración

Autora: Mariana García · Revisa: Sergio Velásquez · Estado: aprobadas en [#235](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/235) por Bairon Vásquez, 08/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo (un componente de Angular cuenta como uno) y termina en un commit con su ID. Orden: de adentro hacia afuera. El núcleo no cambia, así que no tiene tareas.

**Total:** 13 tareas, 4,75 h. La [priorización](../../docs/priorizacion.md) propuso 4 h para CU-12.

**Tareas que se integran en el mismo pull request:**

- `T-12-03` y `T-12-04`: sin la clave que entrega `arranque.py`, la aplicación no se crea.
- `T-12-02` a `T-12-09`: si el backend exige la clave y las pantallas no la envían, la administración deja de funcionar.

## Adaptador de entrada

- [x] T-12-01 Respuesta 401 `AccesoNoAutorizado`
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU12-E02, E03
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-02 Router de administración que exige la clave, con comparación en tiempo constante
      Archivos: src/backend/adaptadores/entrada/api/rutas_admin.py
      Escenarios: CU12-E02, E03, E04, E05
      Depende de: T-12-01
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-12-03 `crear_aplicacion` recibe la clave e incluye las rutas de administración en el router protegido
      Archivos: src/backend/adaptadores/entrada/api/aplicacion.py
      Escenarios: CU12-E01, E02, E05, E06
      Depende de: T-12-02
      Responsable: Mariana García · Estimación: 0,25 h

## Composición

- [x] T-12-04 Leer, validar y entregar `CLAVE_ADMINISTRACION`, sin mostrar su valor
      Archivos: src/backend/arranque.py
      Escenarios: CU12-E01, E07, E11
      Depende de: T-12-03
      Responsable: Mariana García · Estimación: 0,5 h

## Frontend

- [x] T-12-05 Servicio que guarda y olvida la clave mientras dure la pestaña
      Archivos: src/frontend/src/app/api/clave-administracion.ts
      Escenarios: CU12-E08, E09
      Depende de: ninguna
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-06 `EventosApi` envía la cabecera y olvida la clave ante un 401
      Archivos: src/frontend/src/app/api/eventos-api.ts
      Escenarios: CU12-E08, E09
      Depende de: T-12-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-07 Componente `AccesoAdministracion`: pide la clave y ofrece "Olvidar clave" sin desmontar la pantalla activa
      Archivos: src/frontend/src/app/admin/acceso-administracion/
      Escenarios: CU12-E08, E09
      Depende de: T-12-05
      Responsable: Mariana García · Estimación: 0,5 h
- [x] T-12-08 Las rutas de administración pasan a ser hijas del contenedor
      Archivos: src/frontend/src/app/admin/admin.routes.ts
      Escenarios: CU12-E08
      Depende de: T-12-07
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-09 `PublicarEvento` carga los borradores solo cuando hay clave
      Archivos: src/frontend/src/app/admin/publicar-evento/
      Escenarios: CU12-E08
      Depende de: T-12-06
      Responsable: Mariana García · Estimación: 0,25 h

## Configuración y documentos

- [x] T-12-10 Agregar `CLAVE_ADMINISTRACION` con el marcador `<clave>`
      Archivos: .env.example
      Escenarios: CU12-E10, E11
      Depende de: T-12-04
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-11 Explicar cómo definir la clave y entrar a la administración
      Archivos: README.md
      Escenarios: CU12-E10
      Depende de: T-12-08, T-12-10
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-12-12 Agregar la variable a la sección 6
      Archivos: docs/arquitectura.md
      Escenarios: CU12-E11
      Depende de: T-12-04
      Responsable: Mariana García · Estimación: 0,25 h

## Validación

- [x] T-12-13 Validación de CU-12
      Archivos: specs/012-acceso-administracion/validacion.md
      Escenarios: CU12-E01 a E11
      Depende de: T-12-01 a T-12-12
      Responsable: Mariana García · Estimación: 1 h
