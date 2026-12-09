# Validación CU-05: Consultar cartelera

Revisa: Mariana García (gerente de calidad y proceso) · Estado: revisada por Mariana García, 08/12/2026 · Ejecutada el 2026-12-04 sobre `main` en `3b807cc` (T-05-10)

Spec: [spec.md](spec.md). Formato según la sección 7 de [estandares.md](../../docs/equipo/estandares.md): un escenario por fila, sin omitir ninguno. Un escenario sin evidencia cuenta como no validado.

**Resumen:** los 9 escenarios de la spec **cumplen** y la validación arquitectónica no encontró incumplimientos. Hay [observaciones](#observaciones) sobre el arranque y los datos de prueba.

## Entorno y arranque

- Windows 11, Python 3.12 en un entorno nuevo instalado desde `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, opentelemetry-api 1.46.1), Node 22.14.0 y npm 11.12.1.
- PostgreSQL 17.12 con el `docker-compose.yml` del repositorio, publicado en el puerto 15432 (el 5432 estaba ocupado) con un archivo adicional fuera del repositorio, en un proyecto y un volumen nuevos.
- `.env` copiado de `.env.example`; solo se cambiaron las credenciales, el puerto de la base y `RELOJ=controlable`.
- Comandos, desde la raíz: `docker compose up -d`, `alembic upgrade head`, `uvicorn arranque:crear_app --factory --app-dir src/backend` y, para los datos, `python -m scripts.cargar_datos` (con `PYTHONPATH=src/backend`). En `src/frontend`: `npm install` y `npm start`. El README todavía no trae los comandos de los pasos 4 a 7; se usaron estos, tomados del código.
- **Datos:** la corrida empezó con la base vacía (para E07, E02 y E01) y después se cargaron los datos de demostración. El script no carga organizador ni reservas de prueba (TEC-07, #24, abierto): las reservas y los pagos se hicieron por la API.
- **Estados preparados con SQL:** la API registra eventos en borrador (`POST /eventos`), pero no los publica ni los cancela. En la base temporal se publicaron y se canceló uno con `UPDATE`; en E06 además se cambió un aforo para forzar el caso. Cada sentencia aparece en el [anexo](#anexo-registro-de-la-corrida).

## Validación funcional

Las horas entre corchetes del [anexo](#anexo-registro-de-la-corrida) son las del equipo (America/Bogota). Con `RELOJ=controlable` la hora de la aplicación queda congelada al arrancar (`2026-12-04T19:29:04.841660-05:00`, deducida del primer avance) y solo cambia con `POST /demo/reloj/adelantar`; la **hora simulada** es la que devuelve esa ruta. La pantalla se probó con Edge sin ventana en `http://localhost:4200/comprador`.

| Escenario | Resultado (cumple / no cumple, obtenido frente a esperado) | Evidencia (consola, base y pantalla, 2026-12-04) |
|---|---|---|
| CU05-E01 Eventos publicados en la cartelera | **Cumple.** Esperado: los dos eventos con nombre, fecha, hora y lugar, y de cada localidad nombre, precio y cupo. Obtenido: 200 con los 2 eventos y sus 3 localidades, iguales a lo guardado en la base y visibles en pantalla. Con los datos de demostración, 5 eventos y 9 localidades también coinciden, ordenados por fecha y hora (spec P-02) | 19:29:21-32. `GET /cartelera` devuelve "Coro universitario" (14/12, 17:30; Unica $ 8.000, cupo 45) y "Danza de fin de mes" (29/12, 20:00; General $ 12.000, cupo 60; Palco $ 40.000, cupo 8) |
| CU05-E02 Un borrador no aparece | **Cumple.** Esperado: no aparece. Obtenido: evento 1 en `BORRADOR` en la base; la API responde lista vacía y la pantalla no lo muestra. Sigue sin aparecer con otros 5 eventos publicados | 19:29:16-18 y 19:29:31: "el borrador aparece: False" |
| CU05-E03 Un evento cancelado no aparece | **Cumple.** Esperado: un publicado que se cancela no aparece. Obtenido: "Festival cancelado" se veía estando `PUBLICADO` (6 eventos) y, tras pasarlo a `CANCELADO`, ya no está en la API (5 eventos) ni en pantalla | 19:29:36-41, con `UPDATE evento SET estado='CANCELADO' WHERE id=7` |
| CU05-E04 El cupo descuenta pagadas y reservas vigentes (hora simulada: `2026-12-04T19:29:05.841660-05:00`) | **Cumple.** Esperado: aforo 10, 3 pagadas y 2 vigentes dan cupo 5. Obtenido: cupo 5 en la API y en pantalla; en la base, reserva 1 de 3 `CONFIRMADA` (pago aprobado) y reserva 2 de 2 `VIGENTE`, ambas en la localidad 12 | 19:29:43-56. Después de vencer la reserva 2 (ver E05), el cupo es 7: la pagada se sigue descontando (19:30:16) |
| CU05-E05 El vencimiento libera el cupo (hora simulada: t0 = `2026-12-04T19:29:06.841660-05:00`; 9:59 = `19:39:05.841660`; 10:00 = `19:39:06.841660`) | **Cumple.** Esperado: cupo 8 con la reserva vigente y 10 al adelantar 10 minutos. Obtenido: 8 en t0, 8 a los 9:59 y 10 a los 10:00, en la API y en pantalla | 19:29:58-19:30:13. Reserva 3, `vence_en` 19:39:06.841660; `POST /demo/reloj/adelantar` de 599 s y de 1 s |
| CU05-E06 Localidad agotada (hora simulada: `2026-12-04T19:39:06.841660-05:00`) | **Cumple.** Esperado: cupo 0, nunca negativo. Obtenido: con aforo 4 y 4 boletas reservadas, cupo 0. Forzando el aforo a 2 con las mismas 4 boletas, sigue en 0 y no −2 | 19:30:18-25. API y pantalla: "Sala E06 \| $ 10.000 \| 0" |
| CU05-E07 Cartelera vacía | **Cumple.** Esperado: mensaje de que no hay eventos. Obtenido: base sin eventos, 200 con lista vacía y pantalla "No hay eventos disponibles." | 19:29:12-14 |
| CU05-E08 Evento ya iniciado (hora simulada: inicio `2026-12-06T10:00:00-05:00`; antes `2026-12-06T09:59:59.841660`; después `10:00:00.841660`) | **Cumple.** Esperado: desde su hora de inicio no aparece. Obtenido: "Matinal E08" se ve 0,16 s antes del inicio (9 eventos) y 0,84 s después ya no está (8 eventos), en la API y en pantalla. El reloj avanza en segundos enteros, así que no se probó el instante exacto del inicio | 19:30:33-44 |
| CU05-E09 Consulta sin identificarse | **Cumple.** Esperado: se ve completa sin documento, correo ni celular. Obtenido: la petición sin `Authorization` ni cookies responde 200 con los 5 eventos; en un navegador nuevo la pantalla muestra los 5, sin campos de formulario, cookies ni almacenamiento local | 19:29:32-34. La única petición a la API fue `GET /cartelera auth=None` |

## Validación arquitectónica

| Verificación | Resultado | Evidencia (2026-12-04, `3b807cc`) |
|---|---|---|
| Regla de dependencia | **Cumple** | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `git diff --name-only main -- src/backend/nucleo` vacío; `lint-imports`: 4 contratos cumplidos, 0 rotos |
| ADR-001 (hexagonal) | **Cumple** | Puerto `ConsultarCartelera` en `nucleo/puertos/entrada/consultar_cartelera.py:32`; `ServicioConsultarCartelera` en `nucleo/aplicacion/consultar_cartelera.py:18`; solo `arranque.py:271-281` lo crea y `arranque.py:295` lo entrega a la API |
| ADR-002 (FastAPI) | **Cumple** | `GET /cartelera` en `rutas_comprador.py:76`; esquemas en `esquemas.py:139` y `:148`, publicados en el OpenAPI; ni `pydantic` ni `fastapi` en el núcleo |
| ADR-003 (Angular) | **Cumple** | `api/cartelera-api.ts` solo hace `GET /cartelera`; en `comprador/consultar-cartelera/` no hay filtros, orden ni cálculo de cupo: la plantilla muestra `cupo_disponible` tal como llega |
| ADR-006 (persistencia) | **Cumple** | Una consulta GET ejecuta 3 `SELECT` entre `BEGIN` y `ROLLBACK`, sin `FOR UPDATE`, `INSERT`, `UPDATE` ni `now()`; la vigencia compara con la hora recibida como parámetro; los datos quedan iguales ([consultas](#consultas-sql-de-una-petición)). No hay columna de cupo en `modelos.py` |
| ADR-007 (reloj) | **Cumple** | La hora se pide una vez por consulta (`aplicacion/consultar_cartelera.py:35`); `datetime.now` solo está en `reloj_sistema.py:13` y `reloj_controlable.py:16`; E05 y E08 |
| Plan: un solo método de conteo para CU-05 y CU-06 (O-01) | **Cumple** | `contar_boletas_ocupadas` se llama en `aplicacion/consultar_cartelera.py:39` (una vez para todas las localidades) y en `aplicacion/reservar_boletas.py:125`; el cupo se calcula en `Localidad.cupo_disponible` (`dominio/evento.py:25`) |
| Plan: pantalla de cartelera | **Cumple** | Lista de eventos con localidades, precio y cupo, y mensaje con la lista vacía (E01 y E07) |
| Convenciones de AGENTS.md | **Cumple** | `ruff check` sin errores; `ruff format --check` y `mypy src/backend` sin errores (53 archivos); ningún identificador con tildes ni `ñ`; sin `typing.Protocol`; `npm run lint`, `npm run build` y `prettier --check` sin errores |

Errores de la corrida: 0 respuestas 500 y 0 trazas en el registro del servidor; ningún error de JavaScript.

## Observaciones

Ninguna hace fallar un escenario. No se corrigió código en esta fase.

| ID | Observación |
|---|---|
| O-01 | El README no permite instalar ni arrancar desde cero: los pasos 4 a 7 siguen sin completar |
| O-02 | TEC-07 (#24) sigue abierto: `cargar_datos.py` no carga organizador ni reservas de prueba. Además repite los eventos si se ejecuta dos veces (#94) |
| O-03 | El plan depende de CU-03, pero la API no expone la publicación de eventos y no hay forma de cancelarlos: E02 a E06 y E08 no se pueden demostrar solo desde el sistema |
| O-04 | `requirements.txt` no fija `opentelemetry-api`. En una validación anterior, con la 1.46.0 la API respondía 500; aquí se instaló la 1.46.1, que no falla |

## Anexo: registro de la corrida

Salida de un script de apoyo que llama a la API, avanza el reloj, consulta la base con `psql` y abre la pantalla. El script no forma parte del repositorio. En las capturas de texto largas solo se dejan los nombres de los eventos.

```text
[2026-12-04 19:29:00] HEAD=3b807cc
[2026-12-04 19:29:03] base nueva: docker compose down -v / up -d, alembic upgrade head. PostgreSQL 17.12
[2026-12-04 19:29:03] .env: RELOJ=controlable, PASARELA_PAGO=simulada_a, SIA=simulado
[2026-12-04 19:29:05] API arriba: uvicorn arranque:crear_app --factory --app-dir src/backend

--- CU05-E07 Cartelera vacía
[2026-12-04 19:29:12] BD eventos: 0
[2026-12-04 19:29:14] GET /cartelera -> 200, 0 evento(s)
[2026-12-04 19:29:14] pantalla E07 (http://localhost:4200/comprador): Cartelera / No hay eventos disponibles.

--- CU05-E02 Un borrador no aparece
[2026-12-04 19:29:16] POST /eventos 'Recital en borrador' 2026-12-24 18:00:00 -> 201 id=1
[2026-12-04 19:29:16] BD evento (id | nombre | estado | fecha | hora):
    1 | Recital en borrador | BORRADOR | 2026-12-24 | 18:00:00
[2026-12-04 19:29:18] GET /cartelera -> 200, 0 evento(s)
[2026-12-04 19:29:18] pantalla E02 (http://localhost:4200/comprador): Cartelera / No hay eventos disponibles.

--- CU05-E01 Dos eventos publicados
[2026-12-04 19:29:21] POST /eventos 'Danza de fin de mes' 2026-12-29 20:00:00 -> 201 id=2
[2026-12-04 19:29:23] POST /eventos 'Coro universitario' 2026-12-14 17:30:00 -> 201 id=3
[2026-12-04 19:29:23] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=2  -> UPDATE 1
[2026-12-04 19:29:23] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=3  -> UPDATE 1
[2026-12-04 19:29:23] BD evento (id | nombre | estado | fecha | hora):
    1 | Recital en borrador | BORRADOR | 2026-12-24 | 18:00:00
    2 | Danza de fin de mes | PUBLICADO | 2026-12-29 | 20:00:00
    3 | Coro universitario | PUBLICADO | 2026-12-14 | 17:30:00
[2026-12-04 19:29:25] GET /cartelera -> 200, 2 evento(s)
    {"id": 3, "nombre": "Coro universitario", "fecha": "2026-12-14", "hora_inicio": "17:30:00", "lugar": "Sala de pruebas", "localidades": [{"id": 4, "nombre": "Unica", "precio": 8000, "cupo_disponible": 45}]}
    {"id": 2, "nombre": "Danza de fin de mes", "fecha": "2026-12-29", "hora_inicio": "20:00:00", "lugar": "Sala de pruebas", "localidades": [{"id": 2, "nombre": "General", "precio": 12000, "cupo_disponible": 60}, {"id": 3, "nombre": "Palco", "precio": 40000, "cupo_disponible": 8}]}
[2026-12-04 19:29:26] Comparación con la base: 2 eventos y 3 localidades coinciden en nombre, fecha, hora, lugar, precio y cupo (= aforo, sin reservas)
[2026-12-04 19:29:26] pantalla E01 (http://localhost:4200/comprador): eventos: Coro universitario; Danza de fin de mes (recortado)

--- Datos de demostración (script)
[2026-12-04 19:29:27] python -m scripts.cargar_datos:
    [4] Concierto de la orquesta universitaria | PUBLICADO | 2027-01-03 | General (100, $30000), Preferencial (40, $60000)
    [5] Obra del grupo de teatro | PUBLICADO | 2027-01-18 | Platea (80, $25000), Balcón (30, $15005)
    [6] Conferencia de arte y ciudad | PUBLICADO | 2027-02-02 | General (120, $20000), Primera fila (20, $35000)
    Comprador 1000000001 | pago.aprobado@example.com | 3000000001
    Comprador 1000000002 | pago.rechazado@example.com | 3000000002
    Comprador 1000000003 | pago.pendiente@example.com | 3000000003
    Comprador 2000000001 | estudiante@example.com | 3000000011
    Comprador 2000000002 | egresado@example.com | 3000000012
    Comprador 2000000003 | estudiante.egresado@example.com | 3000000013
    Comprador 2000000004 | publico.general@example.com | 3000000014
    Comprador 2000000005 | sin.respuesta@example.com | 3000000015
[2026-12-04 19:29:29] GET /cartelera -> 200, 5 evento(s)
    {"id": 3, "nombre": "Coro universitario", "fecha": "2026-12-14", "hora_inicio": "17:30:00", "lugar": "Sala de pruebas", "localidades": [{"id": 4, "nombre": "Unica", "precio": 8000, "cupo_disponible": 45}]}
    {"id": 2, "nombre": "Danza de fin de mes", "fecha": "2026-12-29", "hora_inicio": "20:00:00", "lugar": "Sala de pruebas", "localidades": [{"id": 2, "nombre": "General", "precio": 12000, "cupo_disponible": 60}, {"id": 3, "nombre": "Palco", "precio": 40000, "cupo_disponible": 8}]}
    {"id": 4, "nombre": "Concierto de la orquesta universitaria", "fecha": "2027-01-03", "hora_inicio": "19:00:00", "lugar": "Auditorio principal", "localidades": [{"id": 5, "nombre": "General", "precio": 30000, "cupo_disponible": 100}, {"id": 6, "nombre": "Preferencial", "precio": 60000, "cupo_disponible": 40}]}
    {"id": 5, "nombre": "Obra del grupo de teatro", "fecha": "2027-01-18", "hora_inicio": "18:30:00", "lugar": "Teatro del campus", "localidades": [{"id": 7, "nombre": "Platea", "precio": 25000, "cupo_disponible": 80}, {"id": 8, "nombre": "Balcón", "precio": 15005, "cupo_disponible": 30}]}
    {"id": 6, "nombre": "Conferencia de arte y ciudad", "fecha": "2027-02-02", "hora_inicio": "10:00:00", "lugar": "Aula máxima", "localidades": [{"id": 9, "nombre": "General", "precio": 20000, "cupo_disponible": 120}, {"id": 10, "nombre": "Primera fila", "precio": 35000, "cupo_disponible": 20}]}
[2026-12-04 19:29:31] Comparación con la base: 5 eventos y 9 localidades coinciden en nombre, fecha, hora, lugar, precio y cupo (= aforo, sin reservas)
[2026-12-04 19:29:31] orden por fecha y hora (spec P-02): True; el borrador aparece: False
[2026-12-04 19:29:32] pantalla E01-demo (http://localhost:4200/comprador): eventos: Coro universitario; Danza de fin de mes; Concierto de la orquesta universitaria; Obra del grupo de teatro; Conferencia de arte y ciudad (recortado)

--- CU05-E09 Consulta sin identificarse
[2026-12-04 19:29:32] cabeceras añadidas a la petición: ninguna (sin Authorization ni cookies)
[2026-12-04 19:29:34] GET /cartelera -> 200, 5 eventos, Set-Cookie=None
[2026-12-04 19:29:34] navegador nuevo: secciones=5, campos de formulario=0, cookies=[], almacenamiento=0
[2026-12-04 19:29:34] peticiones a la API: ['GET http://localhost:8000/cartelera auth=None']

--- CU05-E03 Un evento cancelado no aparece
[2026-12-04 19:29:36] POST /eventos 'Festival cancelado' 2026-12-19 19:00:00 -> 201 id=7
[2026-12-04 19:29:36] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=7  -> UPDATE 1
[2026-12-04 19:29:38] GET /cartelera -> 200, 6 evento(s)
[2026-12-04 19:29:38] pantalla E03-antes (http://localhost:4200/comprador): eventos: Coro universitario; Festival cancelado; Danza de fin de mes; Concierto de la orquesta universitaria; Obra del grupo de teatro; Conferencia de arte y ciudad (recortado)
[2026-12-04 19:29:38] SQL: UPDATE evento SET estado='CANCELADO' WHERE id=7  -> UPDATE 1
[2026-12-04 19:29:38] BD evento (id | nombre | estado | fecha | hora):
    1 | Recital en borrador | BORRADOR | 2026-12-24 | 18:00:00
    2 | Danza de fin de mes | PUBLICADO | 2026-12-29 | 20:00:00
    3 | Coro universitario | PUBLICADO | 2026-12-14 | 17:30:00
    4 | Concierto de la orquesta universitaria | PUBLICADO | 2027-01-03 | 19:00:00
    5 | Obra del grupo de teatro | PUBLICADO | 2027-01-18 | 18:30:00
    6 | Conferencia de arte y ciudad | PUBLICADO | 2027-02-02 | 10:00:00
    7 | Festival cancelado | CANCELADO | 2026-12-19 | 19:00:00
[2026-12-04 19:29:41] GET /cartelera -> 200, 5 evento(s)
    eventos: ['Coro universitario', 'Danza de fin de mes', 'Concierto de la orquesta universitaria', 'Obra del grupo de teatro', 'Conferencia de arte y ciudad']
[2026-12-04 19:29:41] pantalla E03 (http://localhost:4200/comprador): eventos: Coro universitario; Danza de fin de mes; Concierto de la orquesta universitaria; Obra del grupo de teatro; Conferencia de arte y ciudad (recortado)

--- CU05-E04 Cupo = aforo - pagadas - reservas vigentes
[2026-12-04 19:29:43] POST /eventos 'Cine foro E04' 2026-12-16 16:00:00 -> 201 id=8
[2026-12-04 19:29:43] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=8  -> UPDATE 1
[2026-12-04 19:29:45] GET /cartelera -> 200, 6 evento(s)
    Cine foro E04 / Sala E04: cupo_disponible=10
[2026-12-04 19:29:47] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:29:05.841660-05:00
[2026-12-04 19:29:49] POST /reservas localidad=12 cantidad=3 doc=1000000001 -> 201 reserva_id=1 vence_en=2026-12-04T19:39:05.841660-05:00
[2026-12-04 19:29:52] POST /pagos reserva_id=1 -> 200 aprobado
[2026-12-04 19:29:54] POST /reservas localidad=12 cantidad=2 doc=4000000001 -> 201 reserva_id=2 vence_en=2026-12-04T19:39:05.841660-05:00
[2026-12-04 19:29:54] BD reserva de la localidad 12 (id | cantidad | estado | vence_en):
    1 | 3 | CONFIRMADA | 2026-12-05 00:39:05.84166+00
    2 | 2 | VIGENTE | 2026-12-05 00:39:05.84166+00
[2026-12-04 19:29:56] GET /cartelera -> 200, 6 evento(s)
    Cine foro E04 / Sala E04: cupo_disponible=5
[2026-12-04 19:29:56] pantalla E04 (http://localhost:4200/comprador): Sala E04 | $ 10.000 | 5 | Reservar

--- CU05-E05 El vencimiento libera el cupo
[2026-12-04 19:29:58] POST /eventos 'Poesia E05' 2026-12-17 16:00:00 -> 201 id=9
[2026-12-04 19:29:58] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=9  -> UPDATE 1
[2026-12-04 19:30:01] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:29:06.841660-05:00
[2026-12-04 19:30:01] t0 simulada=2026-12-04T19:29:06.841660-05:00
[2026-12-04 19:30:03] POST /reservas localidad=13 cantidad=2 doc=4000000002 -> 201 reserva_id=3 vence_en=2026-12-04T19:39:06.841660-05:00
[2026-12-04 19:30:05] GET /cartelera -> 200, 7 evento(s)
    Poesia E05 / Sala E05: cupo_disponible=8
[2026-12-04 19:30:05] pantalla E05-antes (http://localhost:4200/comprador): Sala E05 | $ 10.000 | 8 | Reservar
[2026-12-04 19:30:07] POST /demo/reloj/adelantar segundos=599 -> 200 ahora simulada=2026-12-04T19:39:05.841660-05:00
[2026-12-04 19:30:07] transcurrido desde t0: 0:09:59
[2026-12-04 19:30:09] GET /cartelera -> 200, 7 evento(s)
    Poesia E05 / Sala E05: cupo_disponible=8
[2026-12-04 19:30:11] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:39:06.841660-05:00
[2026-12-04 19:30:11] transcurrido desde t0: 0:10:00
[2026-12-04 19:30:13] GET /cartelera -> 200, 7 evento(s)
    Poesia E05 / Sala E05: cupo_disponible=10
[2026-12-04 19:30:13] pantalla E05 (http://localhost:4200/comprador): Sala E05 | $ 10.000 | 10 | Reservar
[2026-12-04 19:30:13] BD reserva de la localidad 13 (id | cantidad | estado | vence_en):
    3 | 2 | VIGENTE | 2026-12-05 00:39:06.84166+00
[2026-12-04 19:30:13] Reservas de E04 tras vencer la vigente (la pagada se sigue descontando):
[2026-12-04 19:30:13] BD reserva de la localidad 12 (id | cantidad | estado | vence_en):
    1 | 3 | CONFIRMADA | 2026-12-05 00:39:05.84166+00
    2 | 2 | VIGENTE | 2026-12-05 00:39:05.84166+00
[2026-12-04 19:30:16] GET /cartelera -> 200, 7 evento(s)
    Cine foro E04 / Sala E04: cupo_disponible=7

--- CU05-E06 Localidad agotada
[2026-12-04 19:30:18] POST /eventos 'Monologo E06' 2026-12-18 16:00:00 -> 201 id=10
[2026-12-04 19:30:18] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=10  -> UPDATE 1
[2026-12-04 19:30:20] POST /reservas localidad=14 cantidad=4 doc=4000000003 -> 201 reserva_id=4 vence_en=2026-12-04T19:49:06.841660-05:00
[2026-12-04 19:30:22] GET /cartelera -> 200, 8 evento(s)
    Monologo E06 / Sala E06: cupo_disponible=0
[2026-12-04 19:30:22] pantalla E06 (http://localhost:4200/comprador): Sala E06 | $ 10.000 | 0 | Reservar
[2026-12-04 19:30:22] Caso forzado: más boletas ocupadas que aforo
[2026-12-04 19:30:23] SQL: UPDATE localidad SET aforo=2 WHERE id=14  -> UPDATE 1
[2026-12-04 19:30:23] BD reserva de la localidad 14 (id | cantidad | estado | vence_en):
    4 | 4 | VIGENTE | 2026-12-05 00:49:06.84166+00
[2026-12-04 19:30:25] GET /cartelera -> 200, 8 evento(s)
    Monologo E06 / Sala E06: cupo_disponible=0
[2026-12-04 19:30:25] pantalla E06-forzado (http://localhost:4200/comprador): Sala E06 | $ 10.000 | 0 | Reservar
[2026-12-04 19:30:25] SQL: UPDATE localidad SET aforo=4 WHERE id=14  -> UPDATE 1

--- CU05-E08 Evento ya iniciado
[2026-12-04 19:30:33] POST /eventos 'Matinal E08' 2026-12-06 10:00:00 -> 201 id=11
[2026-12-04 19:30:33] SQL: UPDATE evento SET estado='PUBLICADO' WHERE id=11  -> UPDATE 1
[2026-12-04 19:30:35] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:39:07.841660-05:00
[2026-12-04 19:30:35] el evento inicia 2026-12-06T10:00:00-05:00
[2026-12-04 19:30:37] POST /demo/reloj/adelantar segundos=138052 -> 200 ahora simulada=2026-12-06T09:59:59.841660-05:00
[2026-12-04 19:30:37] falta para el inicio: 0.158340 s
[2026-12-04 19:30:39] GET /cartelera -> 200, 9 evento(s)
[2026-12-04 19:30:39] pantalla E08-antes (http://localhost:4200/comprador): eventos: Matinal E08; Coro universitario; Cine foro E04; Poesia E05; Monologo E06; Danza de fin de mes; Concierto de la orquesta universitaria; Obra del grupo de teatro; Conferencia de arte y ciudad (recortado)
[2026-12-04 19:30:41] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-06T10:00:00.841660-05:00
[2026-12-04 19:30:41] pasado desde el inicio: 0.841660 s
[2026-12-04 19:30:43] GET /cartelera -> 200, 8 evento(s)
    eventos: ['Coro universitario', 'Cine foro E04', 'Poesia E05', 'Monologo E06', 'Danza de fin de mes', 'Concierto de la orquesta universitaria', 'Obra del grupo de teatro', 'Conferencia de arte y ciudad']
[2026-12-04 19:30:44] pantalla E08 (http://localhost:4200/comprador): eventos: Coro universitario; Cine foro E04; Poesia E05; Monologo E06; Danza de fin de mes; Concierto de la orquesta universitaria; Obra del grupo de teatro; Conferencia de arte y ciudad (recortado)
[2026-12-04 19:30:44] BD evento (id | nombre | estado | fecha | hora):
    1 | Recital en borrador | BORRADOR | 2026-12-24 | 18:00:00
    2 | Danza de fin de mes | PUBLICADO | 2026-12-29 | 20:00:00
    3 | Coro universitario | PUBLICADO | 2026-12-14 | 17:30:00
    4 | Concierto de la orquesta universitaria | PUBLICADO | 2027-01-03 | 19:00:00
    5 | Obra del grupo de teatro | PUBLICADO | 2027-01-18 | 18:30:00
    6 | Conferencia de arte y ciudad | PUBLICADO | 2027-02-02 | 10:00:00
    7 | Festival cancelado | CANCELADO | 2026-12-19 | 19:00:00
    8 | Cine foro E04 | PUBLICADO | 2026-12-16 | 16:00:00
    9 | Poesia E05 | PUBLICADO | 2026-12-17 | 16:00:00
    10 | Monologo E06 | PUBLICADO | 2026-12-18 | 16:00:00
    11 | Matinal E08 | PUBLICADO | 2026-12-06 | 10:00:00

errores de JavaScript: ninguno
[2026-12-04 19:30:45] registro del servidor: respuestas 500: 0; trazas: 0
```

### Consultas SQL de una petición

Registro de PostgreSQL con `log_statement=all` durante un `GET /cartelera` (la hora de la base está en UTC).

```text
[2026-12-04 19:30:29] GET /cartelera -> 200, 8 evento(s)
2026-12-05 00:30:29.321 UTC [84] LOG:  statement: BEGIN
2026-12-05 00:30:29.322 UTC [84] LOG:  execute <unnamed>: SELECT evento.id, evento.nombre, evento.fecha, evento.hora_inicio, evento.lugar, evento.estado
  FROM evento
  WHERE evento.estado = $1
2026-12-05 00:30:29.322 UTC [84] DETAIL:  Parameters: $1 = 'PUBLICADO'
2026-12-05 00:30:29.323 UTC [84] LOG:  execute <unnamed>: SELECT localidad.evento_id, localidad.id, localidad.nombre, localidad.aforo, localidad.precio
  FROM localidad
  WHERE localidad.evento_id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER, $4::INTEGER, $5::INTEGER, $6::INTEGER, $7::INTEGER, $8::INTEGER) ORDER BY localidad.id
2026-12-05 00:30:29.323 UTC [84] DETAIL:  Parameters: $1 = '2', $2 = '3', $3 = '4', $4 = '5', $5 = '6', $6 = '8', $7 = '9', $8 = '10'
2026-12-05 00:30:29.325 UTC [84] LOG:  execute <unnamed>: SELECT reserva.localidad_id, coalesce(sum(reserva.cantidad) FILTER (WHERE reserva.estado = $1), $2::INTEGER) AS coalesce_1, coalesce(sum(reserva.cantidad) FILTER (WHERE reserva.estado = $3 AND reserva.vence_en > $4::TIMESTAMP WITH TIME ZONE), $5::INTEGER) AS coalesce_3
  FROM reserva
  WHERE reserva.localidad_id IN ($6::INTEGER, $7::INTEGER, $8::INTEGER, $9::INTEGER, $10::INTEGER, $11::INTEGER, $12::INTEGER, $13::INTEGER, $14::INTEGER, $15::INTEGER, $16::INTEGER, $17::INTEGER) GROUP BY reserva.localidad_id
2026-12-05 00:30:29.325 UTC [84] DETAIL:  Parameters: $1 = 'CONFIRMADA', $2 = '0', $3 = 'VIGENTE', $4 = '2026-12-05 00:39:06.84166+00', $5 = '0', $6 = '2', $7 = '3', $8 = '4', $9 = '5', $10 = '6', $11 = '7', $12 = '8', $13 = '9', $14 = '10', $15 = '12', $16 = '13', $17 = '14'
2026-12-05 00:30:29.325 UTC [84] LOG:  statement: ROLLBACK
[2026-12-04 19:30:30] FOR UPDATE: 0; INSERT: 0; UPDATE: 0; now()/CURRENT_TIMESTAMP: 0
[2026-12-04 19:30:31] datos iguales antes y después de consultar: True
```
