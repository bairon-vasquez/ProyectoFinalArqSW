# Plan: 006 Reservar boletas

Autor: Sergio Velásquez · Revisa y aprueba frente a la arquitectura: Mariana García (nadie aprueba su propio `plan.md`, [roles.md](../../docs/equipo/roles.md)) · Estado: aprobado por Mariana García en el PR #16 (2026-12-03); formato de la plantilla el 04/12/2026, sin cambios de diseño

Spec: [spec.md](spec.md). Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Solo usa los ADR, puertos, adaptadores y archivos de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Lo marcado *propuesta* se confirma al aprobar el plan.

## Decisiones que aplican

| Decisión | Qué aplica a este caso de uso |
|---|---|
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | `ReservarBoletas` es un puerto de entrada que implementa `ServicioReservarBoletas`; los adaptadores solo conocen el puerto y `arranque.py` entrega el servicio; el núcleo no importa adaptadores |
| [ADR-002](../../docs/adr/ADR-002-backend.md) | FastAPI y Pydantic solo en `rutas_comprador` y `esquemas`; la validación de formato la hace Pydantic; las excepciones de dominio se traducen a HTTP en `errores.py` |
| [ADR-003](../../docs/adr/ADR-003-frontend.md) | La pantalla en `comprador/` muestra el monto y los errores que devuelve la API; no calcula descuentos ni valida el cupo |
| [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) | Puerto `ConsultaSIA` con `consultar_tipo_publico(documento)`; adaptador `SIASimulado` elegido por `SIA`; si el SIA no responde, el adaptador lanza una excepción de dominio y el servicio aplica S-05 |
| [ADR-006](../../docs/adr/ADR-006-persistencia.md) | Consulta al SIA antes de la transacción; transacción corta con bloqueo del comprador y luego de la localidad; cupo calculado después del bloqueo con `ahora` como parámetro; `CHECK` de 1 a 4 boletas |
| [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md) | La hora sale del puerto `Reloj`, una vez por operación; la vigencia de las reservas se evalúa al consultar (V1) |
| [Vista lógica](../../docs/vistas/01-logica.md) | Reglas de cupo, máximo de 4, reserva de 10 minutos y descuento; las boletas pagadas se cuentan por reservas `CONFIRMADA` |
| [Vista de desarrollo](../../docs/vistas/03-desarrollo.md) | Rutas de los archivos de la sección siguiente |

## Componentes

| Componente | Archivo | Papel |
|---|---|---|
| Dominio `Comprador`, `TipoPublico` | `src/backend/nucleo/dominio/comprador.py` | Datos del comprador y tipo de público |
| Dominio `Evento`, `Localidad` | `src/backend/nucleo/dominio/evento.py` | `Evento.venta_abierta(ahora)`, estado `PUBLICADO`, `Localidad.cupo_disponible(...)` |
| Dominio `Reserva` | `src/backend/nucleo/dominio/reserva.py` | Cantidad de 1 a 4, `vence_en`, `esta_vigente(ahora)`, `con_descuento` y cálculo del `monto` con redondeo al peso |
| Excepciones de dominio | `src/backend/nucleo/dominio/excepciones.py` | Errores de la tabla de abajo, y SIA no disponible / documento no encontrado |
| Puerto de salida `ConsultaSIA` | `src/backend/nucleo/puertos/salida/consulta_sia.py` | `consultar_tipo_publico(documento) -> TipoPublico` |
| Puertos de salida de persistencia | `src/backend/nucleo/puertos/salida/repositorios.py` | Métodos de la tabla de abajo y `UnidadDeTrabajo` |
| Puerto de salida `Reloj` | `src/backend/nucleo/puertos/salida/reloj.py` | Hora actual (ya existe por TEC-03) |
| Puerto de entrada `ReservarBoletas` y sus DTO | `src/backend/nucleo/puertos/entrada/reservar_boletas.py` | `reservar(SolicitudReserva) -> ReservaCreada`; DTO como `dataclass` |
| Servicio `ServicioReservarBoletas` | `src/backend/nucleo/aplicacion/reservar_boletas.py` | Orquesta la reserva (ver Flujo) |
| Persistencia: modelos | `src/backend/adaptadores/salida/persistencia/modelos.py` | Modelos de comprador y reserva |
| Persistencia: migración | `src/backend/adaptadores/salida/persistencia/migraciones/` | Tablas de comprador y reserva, `CHECK` de 1 a 4 |
| Persistencia: mapeo | `src/backend/adaptadores/salida/persistencia/mapeadores.py` | Dominio ↔ modelos de comprador y reserva |
| Persistencia: repositorios | `src/backend/adaptadores/salida/persistencia/repositorios_sql.py` | Bloqueos (`with_for_update`) y conteos con `ahora` |
| Adaptador del SIA | `src/backend/adaptadores/salida/sia/sia_simulado.py` | `SIASimulado`: lee `SIA_DATOS`; documento no encontrado y "sin respuesta" lanzan la excepción de dominio; escribe `SIA activo: simulado` al arrancar |
| Datos del SIA simulado | `src/backend/adaptadores/salida/sia/datos/sia.json` | Estudiante, egresado, ambos y un documento "sin respuesta" |
| Raíz de composición | `src/backend/arranque.py` | Conecta `ConsultaSIA` con el adaptador de `SIA` y entrega `ServicioReservarBoletas` a la API |
| API: esquemas | `src/backend/adaptadores/entrada/api/esquemas.py` | Esquemas Pydantic de la solicitud y la respuesta de reserva |
| API: errores | `src/backend/adaptadores/entrada/api/errores.py` | Traducción de las excepciones de CU-06 a HTTP |
| API: ruta | `src/backend/adaptadores/entrada/api/rutas_comprador.py` | Endpoint de reserva |
| Frontend | `src/frontend/src/app/comprador/` | Componente del formulario de reserva (un componente por caso de uso) |
| Script de datos | `src/backend/scripts/` | Compradores de prueba con los mismos documentos del SIA simulado y uno de público general |

No se crean puertos ni adaptadores nuevos. `PasarelaPago`, `ServicioMensajeria` y `GeneradorQR` no se usan.

**Métodos de repositorio** (*propuesta*; el ADR-006 deja los nombres de los métodos para los planes):

| Puerto | Método | Qué hace |
|---|---|---|
| `RepositorioCompradores` | `obtener_o_crear_bloqueado(documento, correo, celular)` | Crea el comprador o actualiza su correo y celular (P-01 de la spec) y bloquea su fila |
| `RepositorioEventos` | `obtener_localidad_bloqueada(localidad_id)` | Devuelve la localidad con su evento y bloquea la fila de la localidad |
| `RepositorioReservas` | `contar_boletas_ocupadas(localidad_ids, ahora)` | Por localidad: boletas pagadas (cantidad de las reservas `CONFIRMADA`) y en reservas vigentes. Mismo método que CU-05 |
| `RepositorioReservas` | `contar_boletas_del_comprador(documento, evento_id, ahora)` | Boletas del comprador en el evento, en reservas vigentes y pagadas |
| `RepositorioReservas` | `tiene_descuento_en_evento(documento, evento_id, ahora)` | Si el comprador ya tiene una reserva vigente o pagada con descuento en el evento |
| `RepositorioReservas` | `agregar(reserva)` | Guarda la reserva |

**Errores de negocio y respuesta HTTP** (*propuesta*; deben coincidir con el plan de CU-07 cuando se repiten):

| Situación | Excepción de dominio | HTTP | Escenario |
|---|---|---|---|
| La localidad no existe | `LocalidadNoEncontrada` | 404 | CU06-E20 |
| El evento está en borrador o cancelado | `EventoNoDisponible` | 409 | CU06-E15 |
| La venta del evento está cerrada | `VentaCerrada` | 409 | CU06-E16 |
| La cantidad no está entre 1 y 4 | `CantidadInvalida` | 422 | CU06-E08 |
| El comprador pasaría de 4 boletas en el evento | `LimiteBoletasExcedido` | 409 | CU06-E09, E10, E14 |
| No hay cupo suficiente | `CupoAgotado` | 409 | CU06-E12, E13 |
| Falta el documento, el correo o el celular | Validación de Pydantic en el adaptador | 422 | CU06-E19 |

Que el SIA no responda **no es un error**: la reserva se crea con tarifa general y la respuesta incluye el aviso (CU06-E06, E07). El `CHECK` de 1 a 4 boletas en la base rechaza una reserva inválida aunque el código fallara.

## Flujo

Diagrama de secuencia: [docs/vistas/secuencias/CU-06-reservar-boletas.md](../../docs/vistas/secuencias/CU-06-reservar-boletas.md).

Pasos de `ServicioReservarBoletas`:

1. **Hora:** `ahora` del `Reloj`, una sola vez.
2. **Sin transacción:** `ConsultaSIA.consultar_tipo_publico(documento)`. Si lanza la excepción de SIA no disponible o de documento no encontrado, se usa `NINGUNO` y se marca el aviso de tarifa general (S-05). No se sostiene ningún bloqueo mientras se espera al SIA.
3. **Transacción** (orden de bloqueos del ADR-006: comprador → localidad):
   1. Obtener o crear el comprador y bloquear su fila.
   2. Obtener la localidad con su evento y bloquear su fila.
   3. Comprobar que el evento está `PUBLICADO` y que `venta_abierta(ahora)`.
   4. Contar las boletas del comprador en el evento con `ahora`; si con `cantidad` pasa de 4, lanzar `LimiteBoletasExcedido`.
   5. Contar las boletas ocupadas de la localidad con `ahora` y calcular `cupo_disponible`; si `cantidad` no cabe, lanzar `CupoAgotado`.
   6. Consultar si el comprador ya tiene descuento en el evento.
   7. Crear la `Reserva` con `vence_en = ahora + 10 minutos`; el dominio calcula `con_descuento` y `monto`.
   8. Guardar y confirmar.
4. Devolver `ReservaCreada` con el monto, `vence_en` y el aviso, si lo hay.

Los pasos 3.4 y 3.5 van **después** de los bloqueos: así la segunda solicitud simultánea ve la reserva de la primera (READ COMMITTED, ADR-006). El bloqueo del comprador resuelve CU06-E14 y el de la localidad, CU06-E13.

**Frontend:** formulario en `comprador/`, al que se llega desde una localidad de la cartelera (cantidad de 1 a 4, documento, correo y celular). Muestra localidad, cantidad, precio unitario, boleta con descuento, monto total, vencimiento y el aviso de tarifa general, con el acceso al pago (CU-07), y los errores que devuelve la API. No calcula el monto ni valida el cupo.

## Fuera de alcance

- `PasarelaPago`, `ServicioMensajeria` y `GeneradorQR`: no se usan en este caso de uso.
- Marcar reservas como vencidas con la tarea periódica (CU-09): aquí la vigencia se evalúa al consultar.
- Pago (CU-07), estado de la reserva (CU-11) y modificar o anular una reserva (no lo pide el enunciado).

---

## Anexo: dependencias y verificación

**Dependencias:** CU-05 (el comprador elige la localidad en la cartelera; comparten el conteo del cupo), TEC-01 (estructura y puertos), TEC-02 (selección del SIA por `.env`), TEC-03 (`Reloj` y reloj controlable para CU06-E11, E16 y E17), TEC-04 (persistencia, transacciones y bloqueos), TEC-05 y TEC-06 (esqueletos de la API y de Angular), TEC-07 (compradores de prueba y SIA simulado). CU-07 depende de este caso de uso.

**Verificación:**
- Regla de dependencia: los comandos de la sección 4 de la vista de desarrollo, o el check de TEC-08 cuando exista, devuelven vacío.
- EAC-03: CU06-E13 se ejecuta con 10 solicitudes en paralelo contra la API, repetido 5 veces, con el comando de [validacion.md](validacion.md).
- Los escenarios de [spec.md](spec.md) se validan en [validacion.md](validacion.md). CU06-E11, E16 y E17 usan el reloj controlable.
