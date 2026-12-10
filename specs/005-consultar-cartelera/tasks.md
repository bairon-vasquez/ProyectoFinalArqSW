# Tareas CU-05: Consultar cartelera

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Estado: aprobadas en [#169](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/169) por Sergio Velásquez, 04/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md) desde el 04/12/2026

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo, es un sub-issue de máximo 4 h y termina en un commit con su ID (`T-05-NN`; `CC` es el número del caso de uso). Orden: de adentro hacia afuera. Estimaciones: propuesta del autor, que Mariana ajusta en la capacidad.

## Núcleo: puertos y aplicación

- [x] T-05-01 Puerto de entrada `ConsultarCartelera` con sus DTO
      Archivos: src/backend/nucleo/puertos/entrada/consultar_cartelera.py
      Escenarios: CU05-E01, E07, E09
      Depende de: TEC-01
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-05-02 Métodos de repositorio: leer los eventos publicados y `contar_boletas_ocupadas(localidad_ids, ahora)` (compartido con T-06-06: lo crea la tarea que se haga primero)
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU05-E01 a E06
      Depende de: TEC-01, TEC-04
      Responsable: Sergio Velásquez · Estimación: 0,25 h
- [x] T-05-03 Servicio `ServicioConsultarCartelera`: hora del Reloj, eventos con venta abierta, cupo y orden
      Archivos: src/backend/nucleo/aplicacion/consultar_cartelera.py
      Escenarios: CU05-E01 a E09
      Depende de: T-05-01, T-05-02, T-06-02 (`venta_abierta` y `cupo_disponible`), TEC-03, CU-03
      Responsable: Sergio Velásquez · Estimación: 0,5 h

## Adaptador de salida

- [x] T-05-04 Repositorios: eventos publicados y conteos de cupo con la hora recibida, sin bloqueos
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU05-E01 a E06
      Depende de: T-05-02, TEC-04
      Responsable: Mariana García · Estimación: 0,75 h

## Adaptador de entrada

- [x] T-05-05 Esquemas de respuesta de la cartelera
      Archivos: src/backend/adaptadores/entrada/api/esquemas.py
      Escenarios: CU05-E01, E06, E07
      Depende de: T-05-01, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h
- [x] T-05-06 Endpoint de cartelera
      Archivos: src/backend/adaptadores/entrada/api/rutas_comprador.py
      Escenarios: CU05-E01, E07, E09
      Depende de: T-05-01, T-05-05, TEC-05
      Responsable: Mariana García · Estimación: 0,25 h

## Composición

- [x] T-05-07 Entregar `ServicioConsultarCartelera` a la API
      Archivos: src/backend/arranque.py
      Escenarios: CU05-E01, E05, E08
      Depende de: T-05-03, T-05-04, T-05-06, TEC-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Frontend

- [x] T-05-08 Cliente de la API para la cartelera
      Archivos: src/frontend/src/app/api/
      Escenarios: CU05-E01, E07
      Depende de: T-05-06, TEC-06
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-05-09 Componente de cartelera, con el mensaje de lista vacía
      Archivos: src/frontend/src/app/comprador/ (componente de consultar cartelera)
      Escenarios: CU05-E01, E06, E07, E09
      Depende de: T-05-08
      Responsable: Bairon Vásquez · Estimación: 0,5 h

## Validación

- [x] T-05-10 Validar los escenarios y llenar `validacion.md`
      Archivos: specs/005-consultar-cartelera/validacion.md
      Escenarios: CU05-E01 a E09
      Depende de: T-05-01 a T-05-09, TEC-07
      Responsable: Bairon Vásquez · Estimación: 0,5 h

**Total: 3,75 h** con las estimaciones ajustadas del tablero (actualizado el 04/12/2026, E-06); la propuesta inicial era de 7,5 h, frente a 3 h en `drivers.md` 5.3. Por persona: Sergio 1 h, Mariana 1,25 h, Bairon 1,5 h.

## Equivalencias con las tareas anteriores (para actualizar el tablero)

| Tarea anterior | Horas iniciales | Tareas nuevas, con horas ajustadas |
|---|---|---|
| T-05-01 Caso de uso `ConsultarCartelera` | 1,5 h | T-05-01 (0,25 h), T-05-03 (0,5 h): 0,75 h |
| T-05-02 Repositorios de la cartelera | 2 h | T-05-02 (0,25 h), T-05-04 (0,75 h): 1 h |
| T-05-03 Endpoint y esquemas | 1 h | T-05-05 (0,25 h), T-05-06 (0,25 h): 0,5 h |
| T-05-04 Pantalla de cartelera | 2 h | T-05-07 (0,25 h), T-05-08 (0,25 h), T-05-09 (0,5 h): 1 h |
| T-05-05 Validación | 1 h | T-05-10 (0,5 h) |

Los ID `T-05-NN` anteriores cambian de significado. Los sub-issues del tablero se renombran o se crean con esta tabla (tarea de Mariana).
