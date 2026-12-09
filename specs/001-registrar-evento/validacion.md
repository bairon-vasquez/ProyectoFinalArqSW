# Validación CU-01: Registrar evento en borrador con sus localidades

Autora: Mariana García · Revisa: Sergio Velásquez · Estado: revisada por Sergio Velásquez, 08/12/2026 · Ejecutada el 2026-12-04 sobre `main` en `e69f8db` (T-01-05)

Spec: [spec.md](spec.md). Formato según la sección 7 de [estandares.md](../../docs/equipo/estandares.md): un escenario por fila, sin omitir ninguno. Un escenario sin evidencia cuenta como no validado.

**Resumen:** los 10 escenarios de la spec **cumplen** (E07 con la observación O-02) y la validación arquitectónica no encontró incumplimientos. Fuera de la spec se encontró un error 500 (O-01).

## Precondición no cumplida

La precondición del organizador (S-03 de la [spec de CU-01](spec.md)) **no se cumple**: TEC-07 (#24) sigue abierto y `cargar_datos.py` no carga ningún organizador. Ninguno de los 10 escenarios la necesita para ejecutarse.

## Entorno y arranque

- Windows 11, Python 3.12.5 en un entorno nuevo instalado desde `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, Pydantic 2.14.4, opentelemetry-api 1.46.1), Node 24.22.1 y npm 12.2.1.
- Clon nuevo del repositorio en una carpeta temporal.
- PostgreSQL 17.12 con el `docker-compose.yml` del repositorio, en un proyecto y un volumen nuevos (`t0105`), publicado en el **puerto 15432** porque el 5432 estaba ocupado.
- `.env` copiado de `.env.example`; solo se cambiaron las credenciales, el puerto de la base (15432) y `RELOJ=controlable`.

Comandos, en Git Bash, desde la raíz del clon (pasos del README):

```bash
git clone https://github.com/bairon-vasquez/ProyectoFinalArqSW.git
cd ProyectoFinalArqSW
cp .env.example .env            # y se editaron los valores indicados arriba
# ../puerto.yml (fuera del repositorio), como indica el README:
#   services:
#     postgres:
#       ports: !override
#         - "15432:5432"
docker compose -p t0105 -f docker-compose.yml -f ../puerto.yml up -d
docker compose -p t0105 -f docker-compose.yml -f ../puerto.yml exec -T postgres pg_isready -h localhost
python -m venv .venv            # con el ejecutable de Python 3.12
.venv/Scripts/python -m pip install -r requirements.txt
export DATABASE_URL="$(grep '^DATABASE_URL=' .env | cut -d= -f2-)"
.venv/Scripts/alembic upgrade head       # 0001, 0002, 0003
.venv/Scripts/uvicorn arranque:crear_app --factory --app-dir src/backend
PYTHONPATH=src/backend .venv/Scripts/python -m scripts.cargar_datos   # después de E01 a E10
cd src/frontend && npm ci && npm start
```

Diferencias con el README: `-p t0105` para no reutilizar el proyecto ni el volumen de desarrollo; los datos de demostración (paso 6) se cargaron **después** de los escenarios, porque E03 exige que no haya eventos publicados.

## Validación funcional

Cada escenario se ejecutó en la pantalla `http://localhost:4200/admin` (Edge sin ventana, manejado por el protocolo DevTools con un script temporal fuera del repositorio) y los rechazos, además, directamente contra la API. Antes y después de cada rechazo se contaron las filas de `evento` y `localidad`. Las horas son las del equipo (America/Bogota); el detalle está en el [anexo](#anexo-registro-de-la-corrida).

**Ningún escenario necesitó preparar estados con SQL.** El SQL que se ejecutó es de consulta, salvo el que activó y desactivó el registro de sentencias para E01; todo aparece en el anexo.

| Escenario | Resultado (cumple / no cumple, obtenido frente a esperado) | Evidencia (consola, base y pantalla, 2026-12-04) |
|---|---|---|
| CU01-E01 Registro con dos localidades | **Cumple.** Esperado: evento con identificador, en borrador, con las dos localidades y sus datos exactos. Obtenido: 201, id 1, `borrador`; "General" (100, 30000) y "Preferencial" (40, 60000), con fecha, hora y lugar iguales en la respuesta, la pantalla y la base | 20:21:46-50. Pantalla: "Evento 1 registrado."; filas en la base con estado `BORRADOR`; en PostgreSQL, `BEGIN`, los dos `INSERT` y `COMMIT` |
| CU01-E02 Registro con una sola localidad | **Cumple.** Esperado: evento en borrador con una única localidad. Obtenido: 201, id 2, `borrador`, solo "General" (50, 20000) | 20:21:53-54. Pantalla y base |
| CU01-E03 El borrador no aparece en la cartelera | **Cumple.** Esperado: cartelera vacía. Obtenido: con el evento 1 en borrador y 0 publicados, `GET /cartelera` responde `[]` y la pantalla dice "No hay eventos disponibles.". Después, con los datos de demostración, la cartelera muestra los 3 publicados y ninguno de los borradores | 20:21:50-52 y 20:22:19-23 |
| CU01-E04 Evento sin localidades | **Cumple.** Esperado: error que pide al menos una localidad, sin crear el evento. Obtenido: 422 `EventoInvalido`, "El evento necesita al menos una localidad."; filas antes y después: 2 y 3 | 20:21:54-56. API y pantalla (tras quitar la única localidad) |
| CU01-E05 Datos del evento incompletos | **Cumple.** Esperado: cada intento se rechaza y nombra el dato faltante. Obtenido sin lugar: 422 "Falta el dato obligatorio: lugar." (pantalla, y API con lugar en blanco) y "La solicitud no es válida. Revise: body.lugar." (API sin el campo). Sin hora: 422 "La solicitud no es válida. Revise: body.hora_inicio." (API y pantalla). No se crea nada | 20:21:56-20:22:00 |
| CU01-E06 Aforo inválido y registro atómico | **Cumple.** Esperado: rechazo con aforo 0 y −5; no queda el evento ni "General". Obtenido: 422 "Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0." en ambos; filas antes y después: 2 y 3. El dominio rechaza antes de escribir en la base | 20:22:00-04. API y pantalla |
| CU01-E07 Precio inválido | **Cumple**, ver O-02. Esperado: rechazo por precio inválido (entero positivo en COP) en ambos, sin crear nada. Obtenido con −1000: 422 "Precio inválido en la localidad General: debe ser un entero en COP mayor que 0.". Con 12500.5: 422 "La solicitud no es válida. Revise: body.localidades.0.precio.", que señala el precio pero no dice que deba ser un entero positivo. No se crea nada | 20:22:04-08. API y pantalla |
| CU01-E08 Nombres de localidad repetidos | **Cumple.** Esperado: rechazo por localidad repetida. Obtenido: 422 "Localidad repetida: General."; no se crea nada | 20:22:08-10. API y pantalla |
| CU01-E09 El evento se guarda | **Cumple.** Esperado: tras reiniciar el backend, el evento sigue con sus dos localidades, datos exactos y borrador. Obtenido: se terminó el proceso (la API dejó de responder), se arrancó otro y la consulta devuelve las mismas filas; `GET /eventos?estado=borrador` las devuelve | 20:22:17-19. "E09 filas iguales tras reiniciar: true" |
| CU01-E10 Fecha y hora de inicio ya pasadas (hora simulada: `2026-12-04T20:21:46.226328-05:00` y `2026-12-05T10:00:00.226328-05:00`) | **Cumple.** Esperado: con el reloj a las 10:00, se rechazan un evento del mismo día a las 09:00 y otro de dos días antes. El reloj controlable solo avanza, así que no se pudo poner en 03/12/2026 10:00. Obtenido: (a) con las fechas literales de la spec (03/12 y 01/12 a las 09:00), ya pasadas, y (b) con el reloj en 05/12/2026 10:00 y eventos del 05/12 y 03/12 a las 09:00: los cuatro dan 422 "La fecha y hora de inicio ya pasaron."; no se crea nada | 20:22:10-17. `POST /demo/reloj/adelantar`, API y pantalla |

## Validación arquitectónica

| Verificación | Resultado | Evidencia (2026-12-04, `e69f8db`) |
|---|---|---|
| Regla de dependencia | **Cumple** | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `git diff --name-only HEAD -- src/backend/nucleo` vacío; `lint-imports` (ejecutado desde el entorno de desarrollo sobre el clon): 4 contratos cumplidos, 0 rotos |
| ADR-001 (hexagonal) | **Cumple** | Puerto `RegistrarEvento` en `nucleo/puertos/entrada/registrar_evento.py:50`; `ServicioRegistrarEvento` en `nucleo/aplicacion/registrar_evento.py:14`; solo `arranque.py:230-237` lo crea (uno por petición) y `arranque.py:324` lo entrega a la API |
| ADR-002 (FastAPI) | **Cumple** | `POST /eventos` en `rutas_admin.py:43`; esquemas en `esquemas.py:94`, `:100` y `:123`; el error de dominio se traduce a 422 en `errores.py:36`; las invariantes están en `dominio/evento.py:70` y `:101` |
| ADR-003 (Angular) | **Cumple** | `admin/registrar-evento/` envía lo escrito sin validarlo (`registrar-evento.ts:12`) y muestra el mensaje de la API (`api/error-api.ts`); las peticiones capturadas llevan los datos inválidos tal como se escribieron |
| ADR-004 (PostgreSQL) | **Cumple** | `postgres:17` en `docker-compose.yml:7`; datos comprobados en PostgreSQL 17.12 |
| ADR-006 (persistencia) | **Cumple** | Mapeo explícito y `agregar` sin confirmar (`repositorios_sql.py:51`); el caso de uso confirma una vez (`aplicacion/registrar_evento.py:38`); en E01, una transacción con los `INSERT` y `COMMIT`, sin `FOR UPDATE`. La base tiene `CHECK` de aforo y precio y `UNIQUE (evento_id, nombre)` |
| ADR-007 (reloj) | **Cumple** | La hora llega del puerto (`aplicacion/registrar_evento.py:34`); `datetime.now` solo está en `reloj_sistema.py:13` y `reloj_controlable.py:16`; E10 |
| Convenciones de AGENTS.md | **Cumple** | `ruff check`, `ruff format --check` y `mypy src/backend` sin errores (53 archivos); ningún identificador de Python con caracteres no ASCII; sin `typing.Protocol`; `npm run lint` y `npm run build` sin errores; `prettier --check --end-of-line auto` sin errores (sin esa opción avisa en 22 archivos porque el clon en Windows usa `core.autocrlf=true`) |

Errores de la corrida: ningún error de JavaScript. El único 500 y la única traza del registro del servidor son los de O-01.

## Observaciones

Ninguna hace fallar un escenario. No se corrigió código en esta fase.

| ID | Observación |
|---|---|
| O-01 | Un aforo mayor que el entero de PostgreSQL (se probó 3000000000) responde **500** `ErrorInterno` en lugar de un error de validación (`NumericValueOutOfRange`). No se guarda nada ni se muestran detalles internos. Ningún escenario de la spec cubre este valor. **Atendida:** ver la [revalidación del 08/12/2026](#revalidación-de-o-01-08122026) |
| O-02 | Los errores de formato muestran la ruta técnica del campo (`body.localidades.0.precio`, `body.hora_inicio`) y no dicen la regla. Es el comportamiento del plan (formato → 422 en la API), pero en E07 con 12500.5 el organizador no lee que el precio debe ser un entero positivo |
| O-03 | TEC-07 (#24) sigue abierto: no se carga ningún organizador (ver la precondición) |
| O-04 | T-01-01 está integrada (`d864375`) pero sin marcar en `tasks.md` |

## Anexo: registro de la corrida

Salida del script de validación. `PANTALLA envía` es el cuerpo que mandó Angular; `SQL:` muestra cada sentencia ejecutada con `psql` en la base temporal y su resultado. El bloque de PostgreSQL de E01 usa la hora UTC.

Además, fuera del script se ejecutaron estas consultas:

```sql
-- antes de la corrida: PostgreSQL 17.12 y 0 eventos
select version();
select count(*) from evento;
-- después: restricciones citadas en ADR-006
select conrelid::regclass, conname, pg_get_constraintdef(oid) from pg_constraint
 where conrelid in ('evento'::regclass, 'localidad'::regclass) order by 1, 2;
-- resultado: ck_evento_estado, ck_localidad_aforo (aforo > 0), ck_localidad_precio (precio > 0),
-- uq_localidad_nombre_por_evento (evento_id, nombre), claves primarias y foránea
```

```text
[20:21:45] backend arriba, pid 35288
[20:21:45] == base vacía
[20:21:46] SQL: select (select count(*) from evento), (select count(*) from localidad) => 0|0
[20:21:46] SQL: alter system set log_statement = 'all' => ALTER SYSTEM
[20:21:46] SQL: select pg_reload_conf() => t
[20:21:46] == E01
[20:21:48] E01 PANTALLA envía {"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":40,"precio":60000}]} -> 201 {"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]}
[20:21:48] E01 PANTALLA muestra: Evento 1 registrado. | Nombre | Concierto de gala | Fecha y hora de inicio | 15/12/2026, 7:00 p. m. | Lugar | Auditorio Principal | Estado | borrador | Localidad Aforo Precio | General 100 $ 30.000 | Preferencial 40 $ 60.000
[20:21:49] SQL: select e.id, e.nombre, e.fecha, e.hora_inicio, e.lugar, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|2|Preferencial|40|60000
[20:21:50] == SQL de E01 en el registro de PostgreSQL
2026-12-05 01:21:48.505 UTC [123] LOG:  statement: BEGIN
2026-12-05 01:21:48.519 UTC [123] LOG:  statement: ROLLBACK
2026-12-05 01:21:48.525 UTC [123] LOG:  statement: BEGIN
2026-12-05 01:21:48.527 UTC [123] LOG:  execute <unnamed>: INSERT INTO evento (nombre, fecha, hora_inicio, lugar, estado) VALUES ($1::VARCHAR, $2::DATE, $3::TIME WITHOUT TIME ZONE, $4::VARCHAR, $5) RETURNING evento.id
2026-12-05 01:21:48.535 UTC [123] LOG:  execute <unnamed>: INSERT INTO localidad (evento_id, nombre, aforo, precio) SELECT p0::INTEGER, p1::VARCHAR, p2::INTEGER, p3::INTEGER FROM (VALUES ($1::INTEGER, $2::VARCHAR, $3::INTEGER, $4::INTEGER, 0), ($5::INTEGER, $6::VARCHAR, $7::INTEGER, $8::INTEGER, 1)) AS imp_sen(p0, p1, p2, p3, sen_counter) ORDER BY sen_counter RETURNING localidad.id, localidad.id AS id__1
2026-12-05 01:21:48.537 UTC [123] LOG:  statement: COMMIT
[20:21:50] SQL: alter system reset log_statement => ALTER SYSTEM
[20:21:50] SQL: select pg_reload_conf() => t
[20:21:50] == E03 (solo existe el borrador)
[20:21:51] SQL: select count(*) from evento where estado::text ilike 'publicado' => 0
[20:21:51] GET /cartelera  -> 200 []
[20:21:52] E03 PANTALLA: Cartelera | No hay eventos disponibles.
[20:21:53] == E02
[20:21:54] E02 PANTALLA envía {"nombre":"Charla de ciencia","fecha":"2026-12-16","hora_inicio":"10:00","lugar":"Sala 2","localidades":[{"nombre":"General","aforo":50,"precio":20000}]} -> 201 {"id":2,"nombre":"Charla de ciencia","fecha":"2026-12-16","hora_inicio":"10:00:00","lugar":"Sala 2","estado":"borrador","localidades":[{"nombre":"General","aforo":50,"precio":20000,"id":3}]}
[20:21:54] E02 PANTALLA muestra: Evento 2 registrado. | Nombre | Charla de ciencia | Fecha y hora de inicio | 16/12/2026, 10:00 a. m. | Lugar | Sala 2 | Estado | borrador | Localidad Aforo Precio | General 50 $ 20.000
[20:21:54] SQL: select e.id, e.nombre, e.fecha, e.hora_inicio, e.lugar, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|2|Preferencial|40|60000 ; 2|Charla de ciencia|2026-12-16|10:00:00|Sala 2|BORRADOR|3|General|50|20000
[20:21:54] == E04
[20:21:54] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:21:54] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[]} -> 422 {"codigo":"EventoInvalido","mensaje":"El evento necesita al menos una localidad."}
[20:21:56] E04 PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[]} -> 422 {"codigo":"EventoInvalido","mensaje":"El evento necesita al menos una localidad."}
[20:21:56] E04 PANTALLA muestra: El evento necesita al menos una localidad.
[20:21:56] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:21:56] E04 sin cambios en la base: true
[20:21:56] == E05 sin lugar
[20:21:56] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:21:56] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: body.lugar."}
[20:21:58] E05a PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Falta el dato obligatorio: lugar."}
[20:21:58] E05a PANTALLA muestra: Falta el dato obligatorio: lugar.
[20:21:58] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:21:58] E05a sin cambios en la base: true
[20:21:58] == E05 sin hora
[20:21:58] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:21:58] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: body.hora_inicio."}
[20:22:00] E05b PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: body.hora_inicio."}
[20:22:00] E05b PANTALLA muestra: La solicitud no es válida. Revise: body.hora_inicio.
[20:22:00] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:00] E05b sin cambios en la base: true
[20:22:00] == E05 lugar en blanco (API)
[20:22:00] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"   ","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Falta el dato obligatorio: lugar."}
[20:22:00] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:00] == E06 aforo 0
[20:22:00] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:00] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":0,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0."}
[20:22:02] E06a PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":0,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0."}
[20:22:02] E06a PANTALLA muestra: Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0.
[20:22:02] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:02] E06a sin cambios en la base: true
[20:22:02] == E06 aforo -5
[20:22:02] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:02] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":-5,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0."}
[20:22:04] E06b PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":-5,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0."}
[20:22:04] E06b PANTALLA muestra: Aforo inválido en la localidad Preferencial: debe ser un entero mayor que 0.
[20:22:04] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:04] E06b sin cambios en la base: true
[20:22:04] == E07 precio -1000
[20:22:04] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:04] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":-1000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Precio inválido en la localidad General: debe ser un entero en COP mayor que 0."}
[20:22:06] E07a PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":-1000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Precio inválido en la localidad General: debe ser un entero en COP mayor que 0."}
[20:22:06] E07a PANTALLA muestra: Precio inválido en la localidad General: debe ser un entero en COP mayor que 0.
[20:22:06] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:06] E07a sin cambios en la base: true
[20:22:06] == E07 precio 12500.5
[20:22:06] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:06] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":12500.5}]} -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: body.localidades.0.precio."}
[20:22:07] E07b PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":12500.5}]} -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: body.localidades.0.precio."}
[20:22:07] E07b PANTALLA muestra: La solicitud no es válida. Revise: body.localidades.0.precio.
[20:22:08] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:08] E07b sin cambios en la base: true
[20:22:08] == E08
[20:22:08] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:08] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"General","aforo":40,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Localidad repetida: General."}
[20:22:09] E08 PANTALLA envía {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"General","aforo":40,"precio":60000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"Localidad repetida: General."}
[20:22:09] E08 PANTALLA muestra: Localidad repetida: General.
[20:22:10] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:10] E08 sin cambios en la base: true
[20:22:10] == E10 con las fechas literales de la spec
[20:22:10] POST /demo/reloj/adelantar {"segundos":1} -> 200 {"ahora":"2026-12-04T20:21:46.226328-05:00"}
[20:22:10] hora simulada: 2026-12-04T20:21:46.226328-05:00
[20:22:10] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:10] POST /eventos {"nombre":"Evento pasado","fecha":"2026-12-03","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:11] E10a PANTALLA envía {"nombre":"Evento pasado","fecha":"2026-12-03","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:11] E10a PANTALLA muestra: La fecha y hora de inicio ya pasaron.
[20:22:12] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:12] E10a sin cambios en la base: true
[20:22:12] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:12] POST /eventos {"nombre":"Evento pasado","fecha":"2026-12-01","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:13] E10b PANTALLA envía {"nombre":"Evento pasado","fecha":"2026-12-01","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:13] E10b PANTALLA muestra: La fecha y hora de inicio ya pasaron.
[20:22:13] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:13] E10b sin cambios en la base: true
[20:22:13] == E10 reproducido: mismo día a las 10:00
[20:22:13] POST /demo/reloj/adelantar {"segundos":49094} -> 200 {"ahora":"2026-12-05T10:00:00.226328-05:00"}
[20:22:13] hora simulada: 2026-12-05T10:00:00.226328-05:00
[20:22:14] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:14] POST /eventos {"nombre":"Evento pasado","fecha":"2026-12-05","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:15] E10c PANTALLA envía {"nombre":"Evento pasado","fecha":"2026-12-05","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:15] E10c PANTALLA muestra: La fecha y hora de inicio ya pasaron.
[20:22:15] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:15] E10c sin cambios en la base: true
[20:22:15] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:16] POST /eventos {"nombre":"Evento pasado","fecha":"2026-12-03","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:17] E10d PANTALLA envía {"nombre":"Evento pasado","fecha":"2026-12-03","hora_inicio":"09:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":100,"precio":30000}]} -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:22:17] E10d PANTALLA muestra: La fecha y hora de inicio ya pasaron.
[20:22:17] SQL: select (select count(*) from evento), (select count(*) from localidad) => 2|3
[20:22:17] E10d sin cambios en la base: true
[20:22:17] == E09
[20:22:17] SQL: select e.id, e.nombre, e.fecha, e.hora_inicio, e.lugar, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|2|Preferencial|40|60000 ; 2|Charla de ciencia|2026-12-16|10:00:00|Sala 2|BORRADOR|3|General|50|20000
[20:22:18] backend detenido: la API no responde
[20:22:19] backend arriba, pid 17392
[20:22:19] SQL: select e.id, e.nombre, e.fecha, e.hora_inicio, e.lugar, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|2|Preferencial|40|60000 ; 2|Charla de ciencia|2026-12-16|10:00:00|Sala 2|BORRADOR|3|General|50|20000
[20:22:19] E09 filas iguales tras reiniciar: true
[20:22:19] GET /eventos?estado=borrador  -> 200 [{"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]},{"id":2,"nombre":"Charla de ciencia","fecha":"2026-12-16","hora_inicio":"10:00:00","lugar":"Sala 2","estado":"borrador","localidades":[{"nombre":"General","aforo":50,"precio":20000,"id":3}]}]
[20:22:19] GET /cartelera  -> 200 []
[20:22:19] == datos de demostración (README, paso 6)
[3] Concierto de la orquesta universitaria | PUBLICADO | 2027-01-03 | General (100, $30000), Preferencial (40, $60000)
[4] Obra del grupo de teatro | PUBLICADO | 2027-01-18 | Platea (80, $25000), Balcón (30, $15005)
[5] Conferencia de arte y ciudad | PUBLICADO | 2027-02-02 | General (120, $20000), Primera fila (20, $35000)
Comprador 1000000001 | pago.aprobado@example.com | 3000000001
Comprador 1000000002 | pago.rechazado@example.com | 3000000002
Comprador 1000000003 | pago.pendiente@example.com | 3000000003
Comprador 2000000001 | estudiante@example.com | 3000000011
Comprador 2000000002 | egresado@example.com | 3000000012
Comprador 2000000003 | estudiante.egresado@example.com | 3000000013
Comprador 2000000004 | publico.general@example.com | 3000000014
Comprador 2000000005 | sin.respuesta@example.com | 3000000015
[20:22:21] GET /cartelera  -> 200 [{"id":3,"nombre":"Concierto de la orquesta universitaria","fecha":"2027-01-03","hora_inicio":"19:00:00","lugar":"Auditorio principal","localidades":[{"id":4,"nombre":"General","precio":30000,"cupo_disponible":100},{"id":5,"nombre":"Preferencial","precio":60000,"cupo_disponible":40}]},{"id":4,"nombre":"Obra del grupo de teatro","fecha":"2027-01-18","hora_inicio":"18:30:00","lugar":"Teatro del campus","localidades":[{"id":6,"nombre":"Platea","precio":25000,"cupo_disponible":80},{"id":7,"nombre":"Balcón","precio":15005,"cupo_disponible":30}]},{"id":5,"nombre":"Conferencia de arte y ciudad","fecha":"2027-02-02","hora_inicio":"10:00:00","lugar":"Aula máxima","localidades":[{"id":8,"nombre":"General","precio":20000,"cupo_disponible":120},{"id":9,"nombre":"Primera fila","precio":35000,"cupo_disponible":20}]}]
[20:22:21] cartelera: 3 eventos: Concierto de la orquesta universitaria, Obra del grupo de teatro, Conferencia de arte y ciudad
[20:22:22] E03 con datos PANTALLA: Cartelera | Concierto de la orquesta universitaria | 03/01/2027, 7:00 p. m. · Auditorio principal | Localidad	Precio	Cupo disponible	Reserva | General	$ 30.000	100	Reservar | Preferencial	$ 60.000	40	Reservar | Obra del grupo de teatro | 18/01/2027, 6:30 p. m. · Teatro del campus | Localidad	Precio	Cupo disponible	Reserva | Platea	$ 25.000	80	Reservar | Balcón	$ 15.005	30	Reservar | Conferencia de arte y ciudad | 02/02/2027, 10:00 a. m. · Aula máxima | Localidad	Precio	Cupo disponible	Reserva | General	$ 20.000	120	Reservar | Primera fila	$ 35.000	20	Reservar
[20:22:23] SQL: select e.id, e.nombre, e.fecha, e.hora_inicio, e.lugar, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|2026-12-15|19:00:00|Auditorio Principal|BORRADOR|2|Preferencial|40|60000 ; 2|Charla de ciencia|2026-12-16|10:00:00|Sala 2|BORRADOR|3|General|50|20000 ; 3|Concierto de la orquesta universitaria|2027-01-03|19:00:00|Auditorio principal|PUBLICADO|4|General|100|30000 ; 3|Concierto de la orquesta universitaria|2027-01-03|19:00:00|Auditorio principal|PUBLICADO|5|Preferencial|40|60000 ; 4|Obra del grupo de teatro|2027-01-18|18:30:00|Teatro del campus|PUBLICADO|6|Platea|80|25000 ; 4|Obra del grupo de teatro|2027-01-18|18:30:00|Teatro del campus|PUBLICADO|7|Balcón|30|15005 ; 5|Conferencia de arte y ciudad|2027-02-02|10:00:00|Aula máxima|PUBLICADO|8|General|120|20000 ; 5|Conferencia de arte y ciudad|2027-02-02|10:00:00|Aula máxima|PUBLICADO|9|Primera fila|20|35000
[20:22:23] == fuera de la spec: aforo mayor que el entero de PostgreSQL
[20:22:23] SQL: select (select count(*) from evento), (select count(*) from localidad) => 5|9
[20:22:24] POST /eventos {"nombre":"Evento de prueba","fecha":"2026-12-20","hora_inicio":"19:00","lugar":"Sala 1","localidades":[{"nombre":"General","aforo":3000000000,"precio":30000}]} -> 500 {"codigo":"ErrorInterno","mensaje":"Ocurrió un error interno. Intente de nuevo."}
[20:22:24] SQL: select (select count(*) from evento), (select count(*) from localidad) => 5|9
[20:22:24] sin cambios: true
[20:22:24] errores de JavaScript: 0
```

## Revalidación de O-01 (08/12/2026)

Ejecutada el 2026-12-08 sobre `main` en `9ace695`, después de la corrección del PR #178. **O-01 queda atendida:** un número fuera del rango del entero de PostgreSQL responde 422 y no 500. Los escenarios E01 a E10 no se repitieron.

**Entorno:** clon temporal fuera del repositorio y PostgreSQL 17.12 con el `docker-compose.yml` del repositorio, en un proyecto y un volumen nuevos (`o01`, puerto 15432), borrados al terminar. Python 3.12.5 con el entorno virtual del proyecto (FastAPI 0.165.1, SQLAlchemy 2.1.9, Pydantic 2.14.4). Base migrada con `alembic upgrade head` y backend en el puerto 18000. Se probó contra la API, no en la pantalla.

Cada solicitud es un `POST /eventos` con "Evento de prueba" (20/06/2027, 19:00, "Sala 1") y una localidad "General". Las filas se contaron en `evento` y `localidad` antes y después.

| Caso | Aforo | Precio | Respuesta (2026-12-08, 19:31) | Filas antes → después |
|---|---|---|---|---|
| El valor de O-01 | 3000000000 | 30000 | **422** `SolicitudInvalida`, "La solicitud no es válida. Revise: body.localidades.0.aforo." | 0\|0 → 0\|0 |
| Uno más que el máximo | 2147483648 | 30000 | **422**, el mismo mensaje | 0\|0 → 0\|0 |
| Precio fuera de rango | 100 | 3000000000 | **422** `SolicitudInvalida`, "La solicitud no es válida. Revise: body.localidades.0.precio." | 0\|0 → 0\|0 |
| El máximo admitido | 2147483647 | 30000 | **201**, evento 1 en borrador | 0\|0 → 1\|1 |

En el registro del backend de la corrida: 0 trazas y 0 respuestas 500. El mensaje señala el campo, pero no dice cuál es el rango (misma limitación de O-02).

