# Validación CU-06: Reservar boletas

Autor: Sergio Velásquez · Revisa: Mariana García (gerente de calidad y proceso) · Estado: revisada por Mariana García, 08/12/2026 · Ejecutada el 2026-12-04 sobre `main` en `f516f0e` (T-06-21)

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md) y de la sección 7 de [estandares.md](../../docs/equipo/estandares.md): un escenario por fila, sin omitir ninguno. Un escenario sin evidencia cuenta como no validado.

**Resumen:** los **20 escenarios** de la spec **cumplen** contra la API real, incluida la concurrencia (EAC-03: 10 solicitudes simultáneas × 5 repeticiones) y los cinco casos del SIA (EAC-06). La validación arquitectónica **cumple**. Hay tres observaciones que no afectan a CU-06 en [Hallazgos](#hallazgos).

## Entorno y arranque

- Linux; el equipo no tiene Python 3.12 ni `pip`, así que los comandos de Python se ejecutaron dentro de un contenedor `python:3.12-slim` (Python 3.12.16) con el repositorio montado, con un entorno instalado desde `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, Pydantic 2.14.4).
- PostgreSQL 17.12 con el `docker-compose.yml` del repositorio, en un proyecto de Compose aparte (`-p validacion-cu06`) con un volumen nuevo, para no tocar el volumen que ya existía en el equipo.
- `.env` copiado de `.env.example`; solo se cambiaron las credenciales y `RELOJ=controlable`. `PASARELA_PAGO=simulada_a`, `SIA=simulado` y `SIA_DATOS` sin cambios.
- Comandos (los mismos de la validación de CU-07, tomados del código, porque el README aún no trae los pasos 4 a 7): `docker compose up -d`, `alembic upgrade head` (0001 → 0002 → 0003), `python -m scripts.cargar_datos` con `PYTHONPATH=src/backend` (3 eventos publicados y 8 compradores) y `uvicorn arranque:crear_app --factory --app-dir src/backend --port 8000`.
- Las llamadas se hicieron a la API real (`POST /reservas`, `POST /eventos`, `POST /pagos`, `POST /demo/reloj/adelantar`) con un script de validación que registra cada solicitud y respuesta con su hora; las comprobaciones en la base se hicieron con `psql` en el contenedor de PostgreSQL.
- **Preparación de datos:** los eventos de cada escenario se crearon con `POST /eventos` (CU-01) y se dejaron `PUBLICADO` o `CANCELADO` con un `UPDATE evento SET estado=…` en la base, porque el endpoint de publicación (T-03-03) todavía no existe. Para CU06-E18 se usó la localidad Balcón (15.005 COP) del script de datos.
- **Reloj:** con `RELOJ=controlable` la hora está congelada y solo avanza con `POST /demo/reloj/adelantar`. Todas las reservas de la primera parte se crearon a la hora simulada t0 = `2026-12-04T19:19:01.555504-05:00`. Las horas entre corchetes de los registros son las del equipo (America/Bogota).

## Validación funcional

| Escenario | Resultado (Cumple o No cumple, obtenido frente a esperado) | Evidencia (API y base, 2026-12-04) |
|---|---|---|
| CU06-E01 Reserva de público general (flujo básico) | **Cumple.** Esperado: reserva vigente de 2 boletas por 20.000, vence a los 10 minutos, cupo de 10 a 8. Obtenido: 201, `monto 20000`, sin descuento, sin aviso; en la base `VIGENTE`, `vence_en - creada_en = 00:10:00` y 2 boletas ocupadas en una localidad de aforo 10 (cupo 8) | [19:20:16] `POST /reservas` localidad 7, 2 boletas, documento `2000000004` (SIA: ninguno) → 201 `reserva_id 1`. SQL: `1|2|20000|VIGENTE|…00:19:01…|…00:29:01…|00:10:00`; ocupadas `2` |
| CU06-E02 Descuento de estudiante | **Cumple.** Esperado: 25.000. Obtenido: 201, `monto 25000`, `con_descuento true` | [19:20:16] localidad 7, 3 boletas, `2000000001` → 201 `reserva_id 2` |
| CU06-E03 Descuento de egresado | **Cumple.** Esperado: 7.000. Obtenido: 201, `monto 7000`, `con_descuento true` | [19:20:16] localidad 7, 1 boleta, `2000000002` → 201 `reserva_id 3` |
| CU06-E04 Estudiante y egresado | **Cumple.** Esperado: 15.000 (mayor descuento, 50 %). Obtenido: 201, `monto 15000`, `con_descuento true` | [19:20:16] localidad 7, 2 boletas, `2000000003` → 201 `reserva_id 4` |
| CU06-E05 Un solo descuento por evento | **Cumple.** Esperado: precio completo. Obtenido: el estudiante de E02 reserva 1 boleta en la localidad 8 del mismo evento → 201, `monto 10000`, `con_descuento false` | [19:20:16] localidad 8, 1 boleta, `2000000001` → 201 `reserva_id 5` |
| CU06-E06 SIA sin respuesta (EAC-06) | **Cumple.** Esperado: reserva a precio completo y aviso; el 100 % sin error. Obtenido: 201, `monto 10000`, `aviso_tarifa_general true`. La pantalla muestra el aviso cuando la API lo envía (archivo y línea; la pantalla no se ejecutó en el navegador en esta validación) | [19:20:16] localidad 8, 1 boleta, `2000000005` ("sin respuesta" en `sia.json`) → 201 `reserva_id 6`. `src/frontend/src/app/comprador/reservar-boletas/reservar-boletas.html:7-8`: «No se pudo verificar su tipo de público: se aplicó la tarifa general.» |
| CU06-E07 Documento no encontrado en el SIA | **Cumple.** Esperado: precio completo con el mismo aviso. Obtenido: 201, `monto 10000`, `aviso_tarifa_general true` | [19:20:16] localidad 8, 1 boleta, `7000000001` (no está en `sia.json`) → 201 `reserva_id 7` |
| CU06-E08 Cantidad fuera de rango | **Cumple.** Esperado: rechazo por cantidad inválida y sin reserva. Obtenido: 0 y 5 boletas → 422 `CantidadInvalida`; 0 reservas del documento | [19:20:16] → 422 «Una reserva tiene de 1 a 4 boletas; se pidieron 0.» y «… se pidieron 5.». SQL: `count = 0` |
| CU06-E09 Máximo de 4 boletas por evento | **Cumple.** Esperado: con 3 boletas (2 vigentes y 1 pagada), 2 más se rechazan y 1 se acepta. Obtenido: 409 `LimiteBoletasExcedido` y luego 201 | [19:20:16] reserva 1 boleta (`1000000001`) y `POST /pagos` → 200 `aprobado` (`A-cb9c77d8…`); reserva 2 boletas más. SQL: `CONFIRMADA|1 ; VIGENTE|2`. Pide 2 → 409 «Máximo 4 boletas por evento: ya tienes 3 y pides 2.»; pide 1 → 201 `reserva_id 10` |
| CU06-E10 El máximo suma todas las localidades | **Cumple.** Esperado: con 4 en la localidad A, 1 en la B del mismo evento se rechaza. Obtenido: 409 `LimiteBoletasExcedido` | [19:20:16] localidad 10, 4 boletas, `7000000010` → 201; localidad 11, 1 boleta → 409 «… ya tienes 4 y pides 1.» |
| CU06-E11 Una reserva vencida no cuenta (hora simulada: reserva a las `19:29:01.555504-05:00`, nueva solicitud a las `19:39:01.555504-05:00`, t0 + 10:00) | **Cumple.** Esperado: tras 10 minutos, 4 boletas más se aceptan. Obtenido: 201 con otras 4 boletas | [19:20:20] localidad 31, 4 boletas, `7000000111` → 201 `reserva_id 25`; `POST /demo/reloj/adelantar` 600 → `19:39:01.555504`; 4 boletas → 201 `reserva_id 26` |
| CU06-E12 Cupo insuficiente | **Cumple.** Esperado: cupo 2, pedir 3 → cupo agotado y el cupo sigue en 2. Obtenido: 409 `CupoAgotado` y 0 boletas ocupadas | [19:20:17] localidad 12 (aforo 2), 3 boletas → 409 «Cupo agotado: quedan 2 boletas en Única.». SQL: ocupadas `0` |
| CU06-E13 Último cupo con compras simultáneas (EAC-03) | **Cumple.** Esperado: en cada una de las 5 repeticiones, 1 reserva y 9 cupo agotado; el cupo nunca es negativo. Obtenido: en las 5, 1 × 201 y 9 × 409 `CupoAgotado`; 1 boleta reservada sobre aforo 1 (0 sobreventas) | [19:20:17-18] 5 eventos (localidades 13 a 17, aforo 1), 10 hilos simultáneos (barrera) con documentos distintos por repetición: `[201, 409 × 9]` en las 5. SQL por localidad: `1` |
| CU06-E14 Mismo comprador, dos localidades a la vez | **Cumple.** Esperado: se acepta una y la otra se rechaza por superar 4. Obtenido: en 5 repeticiones, `[201, 409]` con `LimiteBoletasExcedido`; el comprador queda con 3 boletas | [19:20:18-19] 5 eventos con localidades X e Y, 2 solicitudes simultáneas de 3 boletas del mismo documento. SQL por documento: `3` en las 5 |
| CU06-E15 Evento no disponible | **Cumple.** Esperado: borrador y cancelado se rechazan. Obtenido: 409 `EventoNoDisponible` en los dos | [19:20:20] localidad 28 (evento en borrador) y 29 (cancelado) → 409 «El evento no está disponible para reservas.» |
| CU06-E16 Cierre de la venta (hora simulada: `2026-12-29T19:00:00.555504-05:00`, hora de inicio del evento 19:00) | **Cumple.** Esperado: a la hora de inicio se rechaza. Obtenido: 409 `VentaCerrada` | [19:20:20] reloj de `19:39:02.555504` del 04/12 a `2026-12-29T19:00:00.555504`; localidad 32 → 409 «La venta del evento está cerrada.» |
| CU06-E17 Vencimiento a los 10 minutos (hora simulada: t0 = `19:19:01.555504`, 9:59 = `19:29:00.555504`, 10:00 = `19:29:01.555504`) | **Cumple.** Esperado: a los 9:59 la reserva cuenta en el cupo; a los 10:00 ya no. Obtenido: en una localidad de aforo 2 con 2 boletas reservadas en t0, a los 9:59 `CupoAgotado` (cuenta) y a los 10:00 201 (ya no cuenta) | [19:20:20] localidad 30, 2 boletas → 201 `reserva_id 23`; adelantar 599 → 1 boleta → 409 «quedan 0»; adelantar 1 → 1 boleta → 201 `reserva_id 24` |
| CU06-E18 Redondeo al peso | **Cumple.** Esperado: 10.504 (15.005 × 0,7 = 10.503,5). Obtenido: 201, `precio_unitario 15005`, `monto 10504` | [19:20:20] localidad 4 (Balcón), 1 boleta, `2000000002` (egresado) → 201 `reserva_id 22` |
| CU06-E19 Datos incompletos | **Cumple.** Esperado: error de validación que indica el dato faltante. Obtenido: 422 `SolicitudInvalida` que nombra `body.correo` y `body.celular` | [19:20:20] sin correo → 422 «Revise: body.correo.»; celular vacío → 422 «Revise: body.celular.» |
| CU06-E20 Localidad inexistente | **Cumple.** Esperado: error de localidad no encontrada. Obtenido: 404 `LocalidadNoEncontrada` | [19:20:20] localidad 999999 → 404 «No existe la localidad 999999.» |

## Validación arquitectónica

| Verificación | Resultado | Evidencia (2026-12-04, `f516f0e`) |
|---|---|---|
| Regla de dependencia: ningún import de adaptadores, fastapi, sqlalchemy o pydantic dentro de `nucleo/` | **Cumple** | `grep -rnE "import (fastapi\|sqlalchemy\|pydantic)\|from (fastapi\|sqlalchemy\|pydantic\|adaptadores)\|datetime.now" src/backend/nucleo` → sin salida. `lint-imports` → D1, D3, D4 y D5 `KEPT` (4 kept, 0 broken) |
| ADR-001: el adaptador de entrada solo conoce el puerto; el servicio implementa el puerto | **Cumple** | `rutas_comprador.py:19` importa `nucleo.puertos.entrada.reservar_boletas.ReservarBoletas`; `reservar_boletas.py:34` `class ServicioReservarBoletas(ReservarBoletas)`; `arranque.py:200` crea el servicio |
| ADR-005: el SIA entra por el puerto `ConsultaSIA` y el adaptador se elige con `SIA` | **Cumple** | `consulta_sia.py:8` `class ConsultaSIA(ABC)`; `arranque.py:154-157` `crear_consulta_sia` devuelve `SIASimulado`; `reservar_boletas.py:97` captura `SIANoDisponible` y `DocumentoNoEncontrado` (S-05) |
| ADR-006: SIA fuera de la transacción; bloqueos comprador → localidad; cupo después del bloqueo; `CHECK` de 1 a 4 | **Cumple** | `reservar_boletas.py:57` consulta el SIA y `:58` abre la transacción; `:59` bloquea el comprador y `:62` la localidad; `repositorios_sql.py:62, 107, 167, 228` `with_for_update()`; migración `0002…:63` `CHECK (cantidad BETWEEN 1 AND 4)`. Comportamiento: CU06-E13 y E14 con solicitudes simultáneas |
| ADR-007: la hora llega una vez por el puerto `Reloj` | **Cumple** | `reservar_boletas.py:55` `ahora = self._reloj.ahora()`; ningún `datetime.now` en `nucleo/`; CU06-E11, E16 y E17 con el reloj controlable |
| Convenciones de AGENTS.md: puertos `abc.ABC`, DTO `dataclass`, errores traducidos solo en `errores.py`, nombres en español | **Cumple** | `reservar_boletas.py` (puerto) `:37` `class ReservarBoletas(ABC)`, `:11` y `:22` `@dataclass(frozen=True)`; `errores.py:16-22` y `:36` traducen las excepciones de CU-06 |
| Ruff y mypy | **Cumple** | `ruff check src/backend` → `All checks passed!`; `ruff format --check src/backend` → `53 files already formatted`; `mypy src/backend/nucleo` → `Success: no issues found in 26 source files` (Python 3.14 con las ruedas oficiales de PyPI) |

## Hallazgos

No afectan el cumplimiento de CU-06; se registran para sus tareas.

| ID | Hallazgo | Evidencia | A quién le toca |
|---|---|---|---|
| H-01 | `GET /cartelera` existe en `rutas_comprador.py` y `aplicacion.py:45-46` la registra si recibe el servicio, pero `arranque.crear_app` todavía no le entrega `ConsultarCartelera`: la ruta no aparece en la API. Por eso CU06-E01, E12 y E17 midieron el cupo con la base y con la propia reserva (`CupoAgotado`), no con la cartelera | `GET /openapi.json` → rutas `/demo/reloj/adelantar`, `/eventos`, `/pagos`, `/reservas` | CU-05: T-05-07 (composición) |
| H-02 | Las reservas vencidas siguen con estado `VIGENTE` en la base (ej. reserva 25 tras 10 minutos). El cupo y el máximo son correctos porque la vigencia se evalúa con la hora (V1); marcarlas `VENCIDA` es la tarea periódica de CU-09 (V3) | SQL CU06-E11: `25|4|VIGENTE|…00:39:01…` | CU-09 (iteración 2) |
| H-03 | El README aún no trae los pasos 4 a 7 (dependencias, migraciones, datos y arranque); se usaron los comandos de la sección Entorno | `README.md`, sección "Instalación desde cero" | E-04 |

## Registro (extracto)

El registro completo lo produjo el script de validación (fuera del repositorio); estas son las líneas de la ejecución que sostienen la tabla.

```text
[2026-12-05 00:18:58 UTC] alembic upgrade head → 0001, 0002, 0003
[2026-12-05 00:18:59 UTC] python -m scripts.cargar_datos → 3 eventos PUBLICADO, 8 compradores
INFO:     Uvicorn running on http://127.0.0.1:8000
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 7, "cantidad": 2, "documento": "2000000004", …} -> 201 {"reserva_id": 1, …, "con_descuento": false, "monto": 20000, "vence_en": "2026-12-04T19:29:01.555504-05:00", "aviso_tarifa_general": false}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 7, "cantidad": 3, "documento": "2000000001", …} -> 201 {…, "con_descuento": true, "monto": 25000, …}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 7, "cantidad": 1, "documento": "2000000002", …} -> 201 {…, "monto": 7000, …}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 7, "cantidad": 2, "documento": "2000000003", …} -> 201 {…, "monto": 15000, …}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 8, "cantidad": 1, "documento": "2000000001", …} -> 201 {…, "con_descuento": false, "monto": 10000, …}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 8, "cantidad": 1, "documento": "2000000005", …} -> 201 {…, "monto": 10000, …, "aviso_tarifa_general": true}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 8, "cantidad": 1, "documento": "7000000001", …} -> 201 {…, "aviso_tarifa_general": true}
[2026-12-04 19:20:16] POST /reservas {… "cantidad": 0 …} -> 422 {"codigo": "CantidadInvalida", "mensaje": "Una reserva tiene de 1 a 4 boletas; se pidieron 0."}
[2026-12-04 19:20:16] POST /pagos {"reserva_id": 8} -> 200 {"estado": "aprobado", "referencia": "A-cb9c77d84d9248c38fbb5724992587fd"}
[2026-12-04 19:20:16] POST /reservas {"localidad_id": 9, "cantidad": 2, "documento": "1000000001", …} -> 409 {"codigo": "LimiteBoletasExcedido", "mensaje": "Máximo 4 boletas por evento: ya tienes 3 y pides 2."}
[2026-12-04 19:20:17] repetición 1: códigos [201, 409, 409, 409, 409, 409, 409, 409, 409, 409] -> 1 x 201, 9 x 409 ['CupoAgotado']
[2026-12-04 19:20:17] repetición 2: códigos [201, 409 × 9] … ['CupoAgotado']
[2026-12-04 19:20:18] repetición 3: códigos [201, 409 × 9] … ['CupoAgotado']
[2026-12-04 19:20:18] repetición 4: códigos [201, 409 × 9] … ['CupoAgotado']
[2026-12-04 19:20:18] repetición 5: códigos [201, 409 × 9] … ['CupoAgotado'] ; boletas reservadas en la localidad = 1 (aforo 1)
[2026-12-04 19:20:18-19] E14, repeticiones 1 a 5: códigos [201, 409] ['LimiteBoletasExcedido'] ; sum(cantidad) del documento = 3
[2026-12-04 19:20:20] POST /reservas {"localidad_id": 4, "cantidad": 1, "documento": "2000000002", …} -> 201 {"precio_unitario": 15005, "con_descuento": true, "monto": 10504, …}
[2026-12-04 19:20:20] POST /demo/reloj/adelantar {"segundos": 599} -> 200 {"ahora": "2026-12-04T19:29:00.555504-05:00"}
[2026-12-04 19:20:20] POST /reservas {"localidad_id": 30, "cantidad": 1, …} -> 409 {"codigo": "CupoAgotado", "mensaje": "Cupo agotado: quedan 0 boletas en Única."}
[2026-12-04 19:20:20] POST /demo/reloj/adelantar {"segundos": 1} -> 200 {"ahora": "2026-12-04T19:29:01.555504-05:00"}
[2026-12-04 19:20:20] POST /reservas {"localidad_id": 30, "cantidad": 1, …} -> 201 {"reserva_id": 24, …}
[2026-12-04 19:20:20] POST /demo/reloj/adelantar {"segundos": 2157658} -> 200 {"ahora": "2026-12-29T19:00:00.555504-05:00"}
[2026-12-04 19:20:20] POST /reservas {"localidad_id": 32, "cantidad": 1, …} -> 409 {"codigo": "VentaCerrada", "mensaje": "La venta del evento está cerrada."}
```
