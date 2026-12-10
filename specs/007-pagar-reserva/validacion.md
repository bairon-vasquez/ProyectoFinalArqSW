# Validación CU-07: Pagar reserva

Revisa: Mariana García (gerente de calidad y proceso) · Estado: revisada por Mariana García, 08/12/2026 · Ejecutada el 2026-12-04 sobre `main` en `a737f76` (T-07-23)

Spec: [spec.md](spec.md). Formato según la sección 7 de [estandares.md](../../docs/equipo/estandares.md): un escenario por fila, sin omitir ninguno. Un escenario sin evidencia cuenta como no validado.

**Resumen:** los 12 escenarios de la spec **cumplen** con `PASARELA_PAGO=simulada_a` y `simulada_b`. La validación arquitectónica encontró dos puntos que **no cumplen** (ADR-005 y una parte del plan); están en [Hallazgos](#hallazgos).

**Revisión posterior (2026-12-04, `7befefc`):** H-01 y H-03 están resueltos y H-02 se aceptó. Ver [Revisión de los hallazgos](#revisión-de-los-hallazgos-2026-12-04-7befefc).

## Entorno y arranque

- Windows 11, Python 3.12 en un entorno nuevo instalado desde `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, opentelemetry-api 1.46.1), Node 22.14.0 y npm 11.12.1.
- PostgreSQL 17.12 con el `docker-compose.yml` del repositorio. El puerto 5432 estaba ocupado, así que se publicó en el 15432 con un archivo adicional fuera del repositorio, en un proyecto y un volumen nuevos.
- `.env` copiado de `.env.example`; solo se cambiaron las credenciales, el puerto de la base, `PASARELA_PAGO` y `RELOJ`.
- Comandos, desde la raíz: `docker compose up -d`, `alembic upgrade head`, `python -m scripts.cargar_datos` (con `PYTHONPATH=src/backend`) y `uvicorn arranque:crear_app --factory --app-dir src/backend`. En `src/frontend`: `npm install` y `npm start`.
- El README todavía no trae los comandos de los pasos 4 a 7; se usaron los anteriores, tomados del código.
- Cada corrida de escenarios empezó con la base vacía (`down -v`, migraciones y datos de demostración). Las reservas se crearon con `POST /reservas` (CU-06).
- Datos: `1000000001` aprobado, `1000000002` rechazado y `1000000003` pendiente; los documentos `4000000001` a `4000000004` no están en los archivos de respuestas y se aprueban.

## Validación funcional

Las horas entre corchetes de los registros son las del equipo (America/Bogota). Con `RELOJ=controlable` la hora del sistema está congelada y solo avanza con `POST /demo/reloj/adelantar`; la **hora simulada** es la que devuelve esa ruta. Los registros completos están en el [anexo](#anexo-registros).

| Escenario | Resultado (cumple / no cumple, obtenido frente a esperado) | Evidencia (consola y base, 2026-12-04) |
|---|---|---|
| CU07-E01 Pago aprobado | **Cumple.** Esperado: pago aprobado con referencia, reserva confirmada y monto igual al de la reserva. Obtenido: 200 `aprobado`, referencia `A-` / `B-`, reserva `CONFIRMADA` de 30000 y pago `APROBADO` de 30000 | A 19:00:01-02, reserva 1. B 19:00:22, reserva 1. En pantalla: "Pago aprobado. Referencia: …" |
| CU07-E02 Pago rechazado | **Cumple.** Esperado: rechazado con motivo y reserva vigente. Obtenido: 200 `rechazado`, "Fondos insuficientes", reserva `VIGENTE` | A 19:00:02, reserva 2, pago 2 `RECHAZADO`. B 19:00:22. En pantalla: "Pago rechazado: Fondos insuficientes" |
| CU07-E03 Reintento tras un rechazo | **Cumple.** Esperado: se acepta y se guarda como pago nuevo. Obtenido: 200 y dos filas de pago (2 y 3) para la reserva 2, con referencias distintas | A 19:00:02. B 19:00:22-23 |
| CU07-E04 Pago pendiente | **Cumple.** Esperado: pendiente y reserva vigente con el plazo corriendo. Obtenido: 200 `pendiente`, reserva `VIGENTE` y `vence_en` sin cambio (t0 + 10 min) | A 19:00:02-03, reserva 3, `vence_en` 19:10:00.581971. B 19:00:23, `vence_en` 19:10:20.851570. En pantalla: "Pago pendiente: espere la respuesta…" |
| CU07-E05 Nuevo intento con un pago pendiente | **Cumple.** Esperado: rechazo con aviso de esperar, sin llamar a la pasarela. Obtenido: 409 `PagoPendiente`, "La reserva tiene un pago en curso: espera su respuesta.", sigue un solo pago y la pasarela se llamó una sola vez para la reserva 3 | A 19:00:03-04. B 19:00:24. [Llamadas a la pasarela](#llamadas-a-la-pasarela). En pantalla: el mismo mensaje |
| CU07-E06 Reserva vencida (hora simulada: A `2026-12-04T19:10:00.581971-05:00`, B `19:10:20.851570`, t0 + 10:00) | **Cumple.** Esperado: rechazo por vencida, sin llamar a la pasarela. Obtenido: 409 `ReservaVencida`, ningún pago registrado y ninguna llamada para la reserva 9 | A 19:00:06-07. B 19:00:27. [Llamadas a la pasarela](#llamadas-a-la-pasarela) |
| CU07-E07 Límite del plazo (hora simulada: A t0 = `19:10:00.581971`, 9:59 = `19:19:59.581971`, 10:00 = `19:20:00.581971`; B t0 = `19:10:20.851570`) | **Cumple.** Esperado: a los 9:59 se acepta y a los 10:00 se rechaza. Obtenido: a los 9:59, 200 en las reservas 10 (`rechazado`) y 11 (`aprobado`); a los 10:00, 409 `ReservaVencida` en la reserva 12, sin pago, y en la 10 | A 19:00:07-09. B 19:00:27-29 |
| CU07-E08 Cierre de la venta (hora simulada: evento 1 inicia `2027-01-03T19:00:00-05:00`; reserva a las `18:55:00.581971` en A y `18:55:00.851570` en B; pago a las `19:00:00.581971` y `19:00:00.851570`) | **Cumple.** Esperado: rechazo por venta cerrada con la reserva dentro de sus 10 minutos, sin llamar a la pasarela. Obtenido: 409 `VentaCerrada`, `vence_en` 19:05, ningún pago y ninguna llamada para la reserva 13. La reserva se creó menos de 1 s después de "inicio menos 5 minutos" | A 19:00:09. B 19:00:29. [Llamadas a la pasarela](#llamadas-a-la-pasarela) |
| CU07-E09 Dos pagos simultáneos | **Cumple.** Esperado: un solo pago activo y la otra solicitud rechazada. Obtenido: en 5 reservas por pasarela, una respuesta 200 y una 409 (`PagoPendiente` o `ReservaYaPagada`), 1 pago activo y 1 pago en total; una llamada a la pasarela por reserva | A 19:00:04-06, reservas 4 a 8. B 19:00:25-27 |
| CU07-E10 Reserva ya pagada | **Cumple.** Esperado: rechazo. Obtenido: 409 `ReservaYaPagada`, "La reserva ya está pagada.", sin pago nuevo | A 19:00:04, reserva 1. B 19:00:24-25 |
| CU07-E11 Reserva inexistente | **Cumple.** Esperado: error de reserva no encontrada. Obtenido: 404 `ReservaNoEncontrada`, "No existe la reserva 999999." | A 19:00:04. B 19:00:25 |
| CU07-E12 Cambio de pasarela por configuración | **Cumple.** Esperado: referencia `A-` y `B-`, mismo resultado y `git diff --name-only HEAD` vacío. Obtenido: con `simulada_a`, `A-8a7337b4…`; se editó `.env`, se reinició y con `simulada_b`, `B-98b6612c…`; ambos `aprobado` y `CONFIRMADA`; el diff y `git status` vacíos | 18:58:51-18:59:04, `RELOJ=sistema`. [Registro de E12](#registro-de-cu07-e12) |

## Validación arquitectónica

| Verificación | Resultado | Evidencia (2026-12-04, `a737f76`) |
|---|---|---|
| Regla de dependencia | **Cumple** | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `git diff --name-only main -- src/backend/nucleo` vacío; `lint-imports`: 4 contratos cumplidos, 0 rotos |
| ADR-001 (hexagonal) | **Cumple** | Puerto `PagarReserva` en `nucleo/puertos/entrada/pagar_reserva.py:29`; `ServicioPagarReserva` en `nucleo/aplicacion/pagar_reserva.py:32`; solo `arranque.py:244-252` lo crea |
| ADR-002 (FastAPI) | **Cumple** | Ruta `POST /pagos` en `rutas_comprador.py:35`; traducción a HTTP en `errores.py:41-46`; ningún `HTTPException` ni `JSONResponse` fuera de `errores.py`; Pydantic no aparece en el núcleo |
| ADR-003 (Angular) | **Cumple** | `api/pagos-api.ts:23` solo llama a la API; la pantalla muestra lo que responde el backend (filas E01, E02, E04 y E05) |
| ADR-005 (pasarelas) | **No cumple** | Cumple el puerto `PasarelaPago` (`pasarela_pago.py:12`), los dos adaptadores y el cambio por `.env` (E12). No cumple dos puntos: H-01 y H-02 |
| ADR-006 (persistencia) | **Cumple** | Dos transacciones alrededor de la pasarela (`pagar_reserva.py:52`, `:55`, `:59`, `:69`, `:98`); índice único parcial en `modelos.py:110-113`; bloqueo con `with_for_update` en `repositorios_sql.py:167` y `:228`; E09 |
| ADR-007 (reloj) | **Cumple** | La hora se pide una vez en `pagar_reserva.py:51`; `datetime.now` solo está en `reloj_sistema.py:13` y `reloj_controlable.py:16`; E06 a E08 |
| Convenciones de AGENTS.md | **Cumple** | `ruff check` sin errores; `ruff format --check`: 53 archivos; `mypy src/backend` sin errores; 53 archivos sin identificadores con tildes ni `ñ`; sin `typing.Protocol`; `npm run lint` y `npm run build` sin errores |
| Pantalla de pago según [plan.md](plan.md) | **No cumple** | El plan pide el resumen (monto y vencimiento). Ver H-03 |

## Hallazgos

No se corrigió código en esta fase.

| ID | Esperado | Obtenido | Dónde |
|---|---|---|---|
| H-01 | ADR-005 y plan: al arrancar se escribe en el registro `Pasarela activa: simulada_a` (el README la usa en la demostración) | Con el arranque normal de `uvicorn` la línea no aparece: 0 apariciones en los registros de las corridas A y B y en el [registro de E12](#registro-de-cu07-e12). El adaptador la emite con `registro.info` (`pasarela_simulada_a.py:28`), pero la aplicación no configura el registro. No afecta ningún escenario de la spec | `arranque.py` no configura `logging` |
| H-02 | ADR-005: agregar una pasarela modifica una línea de `arranque.py`, la entrada del registro | Hay que tocar `VALORES_VALIDOS` (`arranque.py:64`), el diccionario de `crear_pasarela_pago` y la importación. El núcleo no cambia (EAC-01 se mantiene) | `arranque.py` |
| H-03 | Plan: la pantalla muestra el resumen de la reserva (monto y vencimiento) | Muestra "El resumen de la reserva no está disponible en esta pantalla." Los datos llegan en el estado de navegación desde el formulario de reserva (T-06-19), que todavía no existe | `comprador/pagar-reserva/` |

**Otras observaciones**, fuera de los escenarios:

- El README no permite instalar ni arrancar desde cero (pasos 4 a 7 sin completar).
- `requirements.txt` no fija `opentelemetry-api`. Con la 1.46.0, la API respondía 500 a toda petición; la 1.46.1, usada aquí, no falla.
- `cargar_datos.py` repite los eventos si se ejecuta dos veces (issue #94).

## Anexo: registros

Salida de un script de apoyo que llama a la API, avanza el reloj y consulta la base con `psql`. El script no forma parte del repositorio. Las referencias aparecen recortadas.

### Registro de CU07-E12

```text
[2026-12-04 18:58:51] .env: PASARELA_PAGO=simulada_a, RELOJ=sistema
[2026-12-04 18:58:57] base nueva: docker compose down -v / up -d, alembic upgrade head, python -m scripts.cargar_datos
[2026-12-04 18:58:57] HEAD=a737f76; git diff --name-only HEAD=[]
[2026-12-04 18:59:00] API arriba: uvicorn arranque:crear_app --factory --app-dir src/backend
[2026-12-04 18:59:00] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=1 monto=30000 vence_en=2026-12-04T19:09:00.405776-05:00
[2026-12-04 18:59:00] POST /pagos reserva_id=1 -> 200 {"reserva_id": 1, "estado": "aprobado", "referencia": "A-8a7337b4…", "motivo": null}
[2026-12-04 18:59:00] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | A-8a7337b4 | -']
[2026-12-04 18:59:00] API detenida
[2026-12-04 18:59:00] registro de arranque de uvicorn:
    INFO:     Started server process [17272]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
    INFO:     127.0.0.1:57943 - "GET /openapi.json HTTP/1.1" 200 OK
    INFO:     127.0.0.1:57944 - "POST /reservas HTTP/1.1" 201 Created
    INFO:     127.0.0.1:57946 - "POST /pagos HTTP/1.1" 200 OK
[2026-12-04 18:59:00] .env: PASARELA_PAGO=simulada_b
[2026-12-04 18:59:03] API arriba: uvicorn arranque:crear_app --factory --app-dir src/backend
[2026-12-04 18:59:03] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=2 monto=30000 vence_en=2026-12-04T19:09:03.474779-05:00
[2026-12-04 18:59:03] POST /pagos reserva_id=2 -> 200 {"reserva_id": 2, "estado": "aprobado", "referencia": "B-98b6612c…", "motivo": null}
[2026-12-04 18:59:03] BD reserva 2 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['2 | APROBADO | 30000 | B-98b6612c | -']
[2026-12-04 18:59:03] API detenida
[2026-12-04 18:59:03] registro de arranque de uvicorn:
    INFO:     Started server process [13616]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
    INFO:     127.0.0.1:57958 - "GET /openapi.json HTTP/1.1" 200 OK
    INFO:     127.0.0.1:57959 - "POST /reservas HTTP/1.1" 201 Created
    INFO:     127.0.0.1:57961 - "POST /pagos HTTP/1.1" 200 OK
[2026-12-04 18:59:03] git diff --name-only HEAD=[]
[2026-12-04 18:59:04] git diff --name-only HEAD -- src/backend/nucleo=[]
[2026-12-04 18:59:04] git status --short=[]
```

### Corrida A: `PASARELA_PAGO=simulada_a`, `RELOJ=controlable`

```text
[2026-12-04 18:59:52] .env: PASARELA_PAGO=simulada_a, RELOJ=controlable
[2026-12-04 18:59:59] base nueva: docker compose down -v / up -d, alembic upgrade head, python -m scripts.cargar_datos
[2026-12-04 19:00:01] API arriba: uvicorn arranque:crear_app --factory --app-dir src/backend

--- CU07-E01
[2026-12-04 19:00:01] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=1 monto=30000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:01] POST /pagos reserva_id=1 -> 200 {"reserva_id": 1, "estado": "aprobado", "referencia": "A-2465259d…", "motivo": null}
[2026-12-04 19:00:02] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | A-2465259d | -']

--- CU07-E02
[2026-12-04 19:00:02] POST /reservas doc=1000000002 localidad=1 -> 201 reserva_id=2 monto=30000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:02] POST /pagos reserva_id=2 -> 200 {"reserva_id": 2, "estado": "rechazado", "referencia": "A-778dda4e…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:02] BD reserva 2 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['2 | RECHAZADO | 30000 | A-778dda4e | Fondos insuficientes']

--- CU07-E03
[2026-12-04 19:00:02] POST /pagos reserva_id=2 -> 200 {"reserva_id": 2, "estado": "rechazado", "referencia": "A-0bb5606c…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:02] BD reserva 2 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['2 | RECHAZADO | 30000 | A-778dda4e | Fondos insuficientes', '3 | RECHAZADO | 30000 | A-0bb5606c | Fondos insuficientes']

--- CU07-E04
[2026-12-04 19:00:02] POST /reservas doc=1000000003 localidad=1 -> 201 reserva_id=3 monto=30000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:02] POST /pagos reserva_id=3 -> 200 {"reserva_id": 3, "estado": "pendiente", "referencia": "A-79c7fa83…", "motivo": null}
[2026-12-04 19:00:03] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | A-79c7fa83 | -']
[2026-12-04 19:00:03] vence_en en la base: 2026-12-04 19:10:00.581971

--- CU07-E05
[2026-12-04 19:00:03] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | A-79c7fa83 | -']
[2026-12-04 19:00:03] POST /pagos reserva_id=3 -> 409 {"codigo": "PagoPendiente", "mensaje": "La reserva tiene un pago en curso: espera su respuesta."}
[2026-12-04 19:00:04] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | A-79c7fa83 | -']

--- CU07-E10
[2026-12-04 19:00:04] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | A-2465259d | -']
[2026-12-04 19:00:04] POST /pagos reserva_id=1 -> 409 {"codigo": "ReservaYaPagada", "mensaje": "La reserva ya está pagada."}
[2026-12-04 19:00:04] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | A-2465259d | -']

--- CU07-E11
[2026-12-04 19:00:04] BD reservas con id 999999: 0
[2026-12-04 19:00:04] POST /pagos reserva_id=999999 -> 404 {"codigo": "ReservaNoEncontrada", "mensaje": "No existe la reserva 999999."}

--- CU07-E09
[2026-12-04 19:00:04] POST /reservas doc=4000000001 localidad=6 -> 201 reserva_id=4 monto=35000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:05] 2 POST /pagos simultáneos reserva_id=4 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:05] POST /reservas doc=4000000002 localidad=1 -> 201 reserva_id=5 monto=30000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:05] 2 POST /pagos simultáneos reserva_id=5 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:05] POST /reservas doc=4000000003 localidad=6 -> 201 reserva_id=6 monto=35000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:06] 2 POST /pagos simultáneos reserva_id=6 -> ['200 aprobado', '409 PagoPendiente']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:06] POST /reservas doc=4000000004 localidad=1 -> 201 reserva_id=7 monto=30000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:06] 2 POST /pagos simultáneos reserva_id=7 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:06] POST /reservas doc=1000000003 localidad=5 -> 201 reserva_id=8 monto=20000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:06] 2 POST /pagos simultáneos reserva_id=8 -> ['200 pendiente', '409 PagoPendiente']; BD pagos activos=1, pagos en total=1

--- CU07-E06
[2026-12-04 19:00:06] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=9 monto=25000 vence_en=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:06] t0 simulada=2026-12-04T19:00:00.581971-05:00
[2026-12-04 19:00:06] POST /demo/reloj/adelantar segundos=600 -> 200 ahora simulada=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:07] BD reserva 9 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno
[2026-12-04 19:00:07] POST /pagos reserva_id=9 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:07] BD reserva 9 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno

--- CU07-E07
[2026-12-04 19:00:07] POST /reservas doc=1000000002 localidad=1 -> 201 reserva_id=10 monto=30000 vence_en=2026-12-04T19:20:00.581971-05:00
[2026-12-04 19:00:07] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=11 monto=25000 vence_en=2026-12-04T19:20:00.581971-05:00
[2026-12-04 19:00:07] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=12 monto=25000 vence_en=2026-12-04T19:20:00.581971-05:00
[2026-12-04 19:00:07] t0 simulada=2026-12-04T19:10:00.581971-05:00
[2026-12-04 19:00:07] POST /demo/reloj/adelantar segundos=599 -> 200 ahora simulada=2026-12-04T19:19:59.581971-05:00
[2026-12-04 19:00:07] transcurrido desde t0: 0:09:59
[2026-12-04 19:00:07] POST /pagos reserva_id=10 -> 200 {"reserva_id": 10, "estado": "rechazado", "referencia": "A-abf7805b…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:07] BD reserva 10 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['10 | RECHAZADO | 30000 | A-abf7805b | Fondos insuficientes']
[2026-12-04 19:00:08] POST /pagos reserva_id=11 -> 200 {"reserva_id": 11, "estado": "aprobado", "referencia": "A-c47ece3f…", "motivo": null}
[2026-12-04 19:00:08] BD reserva 11 (estado | monto): CONFIRMADA | 25000; pagos (id | estado | monto | referencia | motivo): ['11 | APROBADO | 25000 | A-c47ece3f | -']
[2026-12-04 19:00:08] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:20:00.581971-05:00
[2026-12-04 19:00:08] transcurrido desde t0: 0:10:00
[2026-12-04 19:00:08] POST /pagos reserva_id=12 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:08] BD reserva 12 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno
[2026-12-04 19:00:08] POST /pagos reserva_id=10 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:09] BD reserva 10 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['10 | RECHAZADO | 30000 | A-abf7805b | Fondos insuficientes']

--- CU07-E08
[2026-12-04 19:00:09] evento 1 inicia (America/Bogota) 2027-01-03T19:00:00-05:00
[2026-12-04 19:00:09] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:20:01.581971-05:00
[2026-12-04 19:00:09] POST /demo/reloj/adelantar segundos=2590499 -> 200 ahora simulada=2027-01-03T18:55:00.581971-05:00
[2026-12-04 19:00:09] reloj respecto de inicio - 5 min: 0.582 s después
[2026-12-04 19:00:09] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=13 monto=30000 vence_en=2027-01-03T19:05:00.581971-05:00
[2026-12-04 19:00:09] POST /demo/reloj/adelantar segundos=300 -> 200 ahora simulada=2027-01-03T19:00:00.581971-05:00
[2026-12-04 19:00:09] ahora simulada >= inicio: True; reserva aún en plazo (ahora < vence_en): True
[2026-12-04 19:00:09] POST /pagos reserva_id=13 -> 409 {"codigo": "VentaCerrada", "mensaje": "La venta del evento está cerrada."}
[2026-12-04 19:00:09] BD reserva 13 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ninguno

--- PANTALLA de pago (Angular en http://localhost:4200)
[2026-12-04 19:00:09] POST /reservas doc=1000000001 localidad=5 -> 201 reserva_id=14 monto=20000 vence_en=2027-01-03T19:10:00.581971-05:00
[2026-12-04 19:00:09] POST /reservas doc=1000000002 localidad=5 -> 201 reserva_id=15 monto=20000 vence_en=2027-01-03T19:10:00.581971-05:00
[2026-12-04 19:00:09] POST /reservas doc=1000000003 localidad=5 -> 201 reserva_id=16 monto=20000 vence_en=2027-01-03T19:10:00.581971-05:00
[2026-12-04 19:00:11] pantalla reserva 14 (HTTP 200): Pagar reserva 14 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago aprobado. Referencia: A-3e0e1bd7…
[2026-12-04 19:00:11] pantalla reserva 15 (HTTP 200): Pagar reserva 15 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago rechazado: Fondos insuficientes / Puede intentar de nuevo dentro del plazo de la reserva.
[2026-12-04 19:00:12] pantalla reserva 16 (HTTP 200): Pagar reserva 16 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago pendiente: espere la respuesta de la pasarela antes de pagar de nuevo.
[2026-12-04 19:00:12] pantalla reserva 16 (HTTP 409): Pagar reserva 16 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / La reserva tiene un pago en curso: espera su respuesta.
[2026-12-04 19:00:12] errores de JavaScript: ninguno
[2026-12-04 19:00:12] API detenida

--- registro del servidor
[2026-12-04 19:00:12] líneas con 'Pasarela activa': 0; respuestas 500: 0
```

### Corrida B: `PASARELA_PAGO=simulada_b`, `RELOJ=controlable`

```text
[2026-12-04 19:00:13] .env: PASARELA_PAGO=simulada_b, RELOJ=controlable
[2026-12-04 19:00:19] base nueva: docker compose down -v / up -d, alembic upgrade head, python -m scripts.cargar_datos
[2026-12-04 19:00:21] API arriba: uvicorn arranque:crear_app --factory --app-dir src/backend

--- CU07-E01
[2026-12-04 19:00:22] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=1 monto=30000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:22] POST /pagos reserva_id=1 -> 200 {"reserva_id": 1, "estado": "aprobado", "referencia": "B-2e662141…", "motivo": null}
[2026-12-04 19:00:22] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | B-2e662141 | -']

--- CU07-E02
[2026-12-04 19:00:22] POST /reservas doc=1000000002 localidad=1 -> 201 reserva_id=2 monto=30000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:22] POST /pagos reserva_id=2 -> 200 {"reserva_id": 2, "estado": "rechazado", "referencia": "B-373bc74e…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:22] BD reserva 2 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['2 | RECHAZADO | 30000 | B-373bc74e | Fondos insuficientes']

--- CU07-E03
[2026-12-04 19:00:22] POST /pagos reserva_id=2 -> 200 {"reserva_id": 2, "estado": "rechazado", "referencia": "B-eacc79b2…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:23] BD reserva 2 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['2 | RECHAZADO | 30000 | B-373bc74e | Fondos insuficientes', '3 | RECHAZADO | 30000 | B-eacc79b2 | Fondos insuficientes']

--- CU07-E04
[2026-12-04 19:00:23] POST /reservas doc=1000000003 localidad=1 -> 201 reserva_id=3 monto=30000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:23] POST /pagos reserva_id=3 -> 200 {"reserva_id": 3, "estado": "pendiente", "referencia": "B-3bb305a2…", "motivo": null}
[2026-12-04 19:00:23] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | B-3bb305a2 | -']
[2026-12-04 19:00:23] vence_en en la base: 2026-12-04 19:10:20.85157

--- CU07-E05
[2026-12-04 19:00:24] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | B-3bb305a2 | -']
[2026-12-04 19:00:24] POST /pagos reserva_id=3 -> 409 {"codigo": "PagoPendiente", "mensaje": "La reserva tiene un pago en curso: espera su respuesta."}
[2026-12-04 19:00:24] BD reserva 3 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['4 | PENDIENTE | 30000 | B-3bb305a2 | -']

--- CU07-E10
[2026-12-04 19:00:24] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | B-2e662141 | -']
[2026-12-04 19:00:24] POST /pagos reserva_id=1 -> 409 {"codigo": "ReservaYaPagada", "mensaje": "La reserva ya está pagada."}
[2026-12-04 19:00:25] BD reserva 1 (estado | monto): CONFIRMADA | 30000; pagos (id | estado | monto | referencia | motivo): ['1 | APROBADO | 30000 | B-2e662141 | -']

--- CU07-E11
[2026-12-04 19:00:25] BD reservas con id 999999: 0
[2026-12-04 19:00:25] POST /pagos reserva_id=999999 -> 404 {"codigo": "ReservaNoEncontrada", "mensaje": "No existe la reserva 999999."}

--- CU07-E09
[2026-12-04 19:00:25] POST /reservas doc=4000000001 localidad=6 -> 201 reserva_id=4 monto=35000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:25] 2 POST /pagos simultáneos reserva_id=4 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:25] POST /reservas doc=4000000002 localidad=1 -> 201 reserva_id=5 monto=30000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:25] 2 POST /pagos simultáneos reserva_id=5 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:25] POST /reservas doc=4000000003 localidad=6 -> 201 reserva_id=6 monto=35000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:26] 2 POST /pagos simultáneos reserva_id=6 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:26] POST /reservas doc=4000000004 localidad=1 -> 201 reserva_id=7 monto=30000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:26] 2 POST /pagos simultáneos reserva_id=7 -> ['200 aprobado', '409 ReservaYaPagada']; BD pagos activos=1, pagos en total=1
[2026-12-04 19:00:26] POST /reservas doc=1000000003 localidad=5 -> 201 reserva_id=8 monto=20000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:27] 2 POST /pagos simultáneos reserva_id=8 -> ['200 pendiente', '409 PagoPendiente']; BD pagos activos=1, pagos en total=1

--- CU07-E06
[2026-12-04 19:00:27] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=9 monto=25000 vence_en=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:27] t0 simulada=2026-12-04T19:00:20.851570-05:00
[2026-12-04 19:00:27] POST /demo/reloj/adelantar segundos=600 -> 200 ahora simulada=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:27] BD reserva 9 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno
[2026-12-04 19:00:27] POST /pagos reserva_id=9 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:27] BD reserva 9 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno

--- CU07-E07
[2026-12-04 19:00:27] POST /reservas doc=1000000002 localidad=1 -> 201 reserva_id=10 monto=30000 vence_en=2026-12-04T19:20:20.851570-05:00
[2026-12-04 19:00:27] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=11 monto=25000 vence_en=2026-12-04T19:20:20.851570-05:00
[2026-12-04 19:00:27] POST /reservas doc=1000000001 localidad=3 -> 201 reserva_id=12 monto=25000 vence_en=2026-12-04T19:20:20.851570-05:00
[2026-12-04 19:00:27] t0 simulada=2026-12-04T19:10:20.851570-05:00
[2026-12-04 19:00:27] POST /demo/reloj/adelantar segundos=599 -> 200 ahora simulada=2026-12-04T19:20:19.851570-05:00
[2026-12-04 19:00:27] transcurrido desde t0: 0:09:59
[2026-12-04 19:00:27] POST /pagos reserva_id=10 -> 200 {"reserva_id": 10, "estado": "rechazado", "referencia": "B-3a5eab02…", "motivo": "Fondos insuficientes"}
[2026-12-04 19:00:28] BD reserva 10 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['10 | RECHAZADO | 30000 | B-3a5eab02 | Fondos insuficientes']
[2026-12-04 19:00:28] POST /pagos reserva_id=11 -> 200 {"reserva_id": 11, "estado": "aprobado", "referencia": "B-5b81e11a…", "motivo": null}
[2026-12-04 19:00:28] BD reserva 11 (estado | monto): CONFIRMADA | 25000; pagos (id | estado | monto | referencia | motivo): ['11 | APROBADO | 25000 | B-5b81e11a | -']
[2026-12-04 19:00:28] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:20:20.851570-05:00
[2026-12-04 19:00:28] transcurrido desde t0: 0:10:00
[2026-12-04 19:00:28] POST /pagos reserva_id=12 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:28] BD reserva 12 (estado | monto): VIGENTE | 25000; pagos (id | estado | monto | referencia | motivo): ninguno
[2026-12-04 19:00:28] POST /pagos reserva_id=10 -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[2026-12-04 19:00:29] BD reserva 10 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ['10 | RECHAZADO | 30000 | B-3a5eab02 | Fondos insuficientes']

--- CU07-E08
[2026-12-04 19:00:29] evento 1 inicia (America/Bogota) 2027-01-03T19:00:00-05:00
[2026-12-04 19:00:29] POST /demo/reloj/adelantar segundos=1 -> 200 ahora simulada=2026-12-04T19:20:21.851570-05:00
[2026-12-04 19:00:29] POST /demo/reloj/adelantar segundos=2590479 -> 200 ahora simulada=2027-01-03T18:55:00.851570-05:00
[2026-12-04 19:00:29] reloj respecto de inicio - 5 min: 0.852 s después
[2026-12-04 19:00:29] POST /reservas doc=1000000001 localidad=1 -> 201 reserva_id=13 monto=30000 vence_en=2027-01-03T19:05:00.851570-05:00
[2026-12-04 19:00:29] POST /demo/reloj/adelantar segundos=300 -> 200 ahora simulada=2027-01-03T19:00:00.851570-05:00
[2026-12-04 19:00:29] ahora simulada >= inicio: True; reserva aún en plazo (ahora < vence_en): True
[2026-12-04 19:00:29] POST /pagos reserva_id=13 -> 409 {"codigo": "VentaCerrada", "mensaje": "La venta del evento está cerrada."}
[2026-12-04 19:00:29] BD reserva 13 (estado | monto): VIGENTE | 30000; pagos (id | estado | monto | referencia | motivo): ninguno

--- PANTALLA de pago (Angular en http://localhost:4200)
[2026-12-04 19:00:30] POST /reservas doc=1000000001 localidad=5 -> 201 reserva_id=14 monto=20000 vence_en=2027-01-03T19:10:00.851570-05:00
[2026-12-04 19:00:30] POST /reservas doc=1000000002 localidad=5 -> 201 reserva_id=15 monto=20000 vence_en=2027-01-03T19:10:00.851570-05:00
[2026-12-04 19:00:30] POST /reservas doc=1000000003 localidad=5 -> 201 reserva_id=16 monto=20000 vence_en=2027-01-03T19:10:00.851570-05:00
[2026-12-04 19:00:31] pantalla reserva 14 (HTTP 200): Pagar reserva 14 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago aprobado. Referencia: B-58f0bf83…
[2026-12-04 19:00:31] pantalla reserva 15 (HTTP 200): Pagar reserva 15 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago rechazado: Fondos insuficientes / Puede intentar de nuevo dentro del plazo de la reserva.
[2026-12-04 19:00:32] pantalla reserva 16 (HTTP 200): Pagar reserva 16 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / Pago pendiente: espere la respuesta de la pasarela antes de pagar de nuevo.
[2026-12-04 19:00:32] pantalla reserva 16 (HTTP 409): Pagar reserva 16 / El resumen de la reserva no está disponible en esta pantalla. / Pagar / La reserva tiene un pago en curso: espera su respuesta.
[2026-12-04 19:00:32] errores de JavaScript: ninguno
[2026-12-04 19:00:33] API detenida

--- registro del servidor
[2026-12-04 19:00:33] líneas con 'Pasarela activa': 0; respuestas 500: 0
```

### Llamadas a la pasarela

Corridas adicionales, iguales a las anteriores, con la API iniciada por un lanzador que anota cada llamada a `iniciar_pago` sin modificar ningún archivo (2026-12-04, 19:00:38 a 19:01:12). En ambas, las reservas 9 (E06), 12 (E07, a los 10:00), 13 (E08) y 999999 (E11) no tienen ninguna llamada; la reserva 3 (E04 y E05) y la 1 (E01 y E10) tienen una sola; la 10 tiene una sola, la de los 9:59.

```text
LLAMADA A LA PASARELA simulada_a reserva=1
LLAMADA A LA PASARELA simulada_a reserva=2
LLAMADA A LA PASARELA simulada_a reserva=2
LLAMADA A LA PASARELA simulada_a reserva=3
LLAMADA A LA PASARELA simulada_a reserva=4
LLAMADA A LA PASARELA simulada_a reserva=5
LLAMADA A LA PASARELA simulada_a reserva=6
LLAMADA A LA PASARELA simulada_a reserva=7
LLAMADA A LA PASARELA simulada_a reserva=8
LLAMADA A LA PASARELA simulada_a reserva=10
LLAMADA A LA PASARELA simulada_a reserva=11

LLAMADA A LA PASARELA simulada_b reserva=1
LLAMADA A LA PASARELA simulada_b reserva=2
LLAMADA A LA PASARELA simulada_b reserva=2
LLAMADA A LA PASARELA simulada_b reserva=3
LLAMADA A LA PASARELA simulada_b reserva=4
LLAMADA A LA PASARELA simulada_b reserva=5
LLAMADA A LA PASARELA simulada_b reserva=6
LLAMADA A LA PASARELA simulada_b reserva=7
LLAMADA A LA PASARELA simulada_b reserva=8
LLAMADA A LA PASARELA simulada_b reserva=10
LLAMADA A LA PASARELA simulada_b reserva=11
```

## Revisión de los hallazgos (2026-12-04, `7befefc`)

Revisa: Mariana García (gerente de calidad y proceso). Se repitieron **solo H-01, H-02 y H-03**, después de las correcciones del PR #178. La tabla de [Hallazgos](#hallazgos) y el resto del documento se conservan como se registraron sobre `a737f76`. No se corrigió código.

**Entorno:** clon nuevo en una carpeta temporal; Windows 11, Python 3.12.5 con `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, opentelemetry-api 1.46.1), Node 24.22.1. Pasos del [README](../../README.md#instalación-desde-cero), con PostgreSQL en un proyecto y un volumen nuevos (`-p t0723`) en el puerto 15432, porque el 5432 estaba ocupado. En `.env` solo se cambiaron las credenciales, el puerto de la base y, durante la revisión, `PASARELA_PAGO`; `RELOJ=sistema`. La pantalla se manejó con Edge sin ventana y un script temporal fuera del repositorio.

| ID | Resultado | Obtenido frente a esperado | Evidencia (2026-12-04) |
|---|---|---|---|
| H-01 | **Resuelto** | Esperado: al arrancar se escribe `Pasarela activa: …`. Obtenido: con el comando del README la consola muestra `INFO: Pasarela activa: simulada_a` y, tras cambiar el `.env`, `simulada_b`; aparece una sola vez, también después de varios pagos | 21:07:10 y 21:07:37 en el [registro](#registro-de-la-revisión) |
| H-02 | **Aceptado** (Mariana García, 2026-12-04) | `arranque.py` tiene ahora un solo registro `PASARELAS`, como el ejemplo del ADR-005, y los valores válidos salen de él: ya no hay que tocar `VALORES_VALIDOS` ni `crear_pasarela_pago`. Agregar una pasarela modifica **dos líneas** de `arranque.py`: la importación y la entrada del registro. El ADR-005 (procedimiento, paso 2, y consecuencias) y DT-03 dicen **una línea**. Se acepta la diferencia: la importación acompaña al registro explícito en `arranque.py`. Queda por ajustar la redacción del ADR-005 y DT-03. Ver [comparación](#h-02-comparación-con-el-adr-005-y-dt-03) | 21:07:46 a 21:08:01 |
| H-03 | **Resuelto** | Esperado: la pantalla de pago muestra monto y vencimiento. Obtenido, recorriendo cartelera → Reservar → Ir a pagar: "Monto $ 30.000" y "La reserva vence 04/12/2026, 9:17 p. m.", iguales a la respuesta de `POST /reservas` y a la base; se mantienen al recargar y después de pagar, con los resultados aprobado, rechazado y pendiente. Si se abre la dirección de pago directamente, sin pasar por la reserva, dice "El resumen de la reserva no está disponible en esta pantalla." (consultar una reserva es CU-11, fuera de esta spec) | 21:07:13 a 21:07:45; reservas 1 a 4 |

### H-02: comparación con el ADR-005 y DT-03

| Punto | ADR-005 y DT-03 | Estado en `7befefc` |
|---|---|---|
| Registro por puerto en `arranque.py` | Diccionario `PASARELAS` | Cumple (`arranque.py:72-75`) |
| Valor ausente o no registrado | No arranca y muestra los valores válidos | Cumple: con `simulada_c` sin registrar, código 1 y "Valores válidos: simulada_a, simulada_b." |
| Líneas de `arranque.py` al agregar una pasarela | Una: la entrada del registro | Dos: importación (junto a `arranque.py:15-16`) y entrada; el comentario de `arranque.py:71` lo dice |
| Núcleo | No se toca (EAC-01) | Cumple |

Ensayo desechable, solo en el clon temporal: se creó `pasarela_simulada_c.py`, se agregaron las dos líneas y `PASARELA_PAGO=simulada_c`. La consola mostró `Pasarela activa: simulada_c`, un pago hecho desde la pantalla quedó aprobado con referencia `C-`, `git diff --numstat` dio 2 líneas agregadas en `arranque.py` y `git diff --name-only HEAD -- src/backend/nucleo` quedó vacío. Después se descartó el ensayo (`git status` limpio). `.env.example` y la tabla del README son documentación y no se cambiaron en el ensayo.

### Registro de la revisión

Se omiten las líneas de la traza con rutas del equipo. Las horas de `vence_en` en la base están en UTC.

```text
[2026-12-04 21:07:06] HEAD 7befefc Merge pull request #179 from bairon-vasquez/feature/T-03-01-bloquear-reasignacion
[2026-12-04 21:07:07] git status --short = ""
[2026-12-04 21:07:07] 
--- H-01 y H-03 con simulada_a
[2026-12-04 21:07:10] consola al arrancar (uvicorn arranque:crear_app --factory --app-dir src/backend):
    INFO:     Pasarela activa: simulada_a
    INFO:     SIA activo: simulado
    INFO:     Started server process [36180]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
[2026-12-04 21:07:13] A aprobado cartelera -> Reservar, ruta /comprador/reservar/1
[2026-12-04 21:07:14] A aprobado la pantalla pide POST /reservas {"localidad_id":1,"cantidad":1,"documento":"1000000001","correo":"demo@example.com","celular":"3000000001"} -> 201 {"reserva_id":1,"localidad_id":1,"cantidad":1,"precio_unitario":30000,"con_descuento":false,"monto":30000,"vence_en":"2026-12-04T21:17:13.989935-05:00","aviso_tarifa_general":false}
[2026-12-04 21:07:14] A aprobado pantalla de reserva: Reservar boletas, localidad 1 | Reserva 1 creada. | Localidad | 1 | Cantidad | 1 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Ir a pagar
[2026-12-04 21:07:16] A aprobado pantalla de pago, ruta /comprador/pagar/1: Pagar reserva 1 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:16] SQL: select id, monto, vence_en, estado from reserva where id = 1 => 1|30000|2026-12-05 02:17:13.989935+00|VIGENTE
[2026-12-04 21:07:18] A aprobado tras recargar la página: Pagar reserva 1 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:20] A aprobado la pantalla pide POST /pagos {"reserva_id":1} -> 200 {"reserva_id":1,"estado":"aprobado","referencia":"A-581a275e…","motivo":null}
[2026-12-04 21:07:20] A aprobado tras Pagar: Pagar reserva 1 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar | Pago aprobado. Referencia: A-581a275e…
[2026-12-04 21:07:21] SQL: select r.estado, p.estado, p.monto, left(p.referencia, 10) from reserva r join pago p on p.reserva_id = r.id where r.id = 1 => CONFIRMADA|APROBADO|30000|A-581a275e
[2026-12-04 21:07:22] A rechazado cartelera -> Reservar, ruta /comprador/reservar/1
[2026-12-04 21:07:23] A rechazado la pantalla pide POST /reservas {"localidad_id":1,"cantidad":1,"documento":"1000000002","correo":"demo@example.com","celular":"3000000001"} -> 201 {"reserva_id":2,"localidad_id":1,"cantidad":1,"precio_unitario":30000,"con_descuento":false,"monto":30000,"vence_en":"2026-12-04T21:17:22.770831-05:00","aviso_tarifa_general":false}
[2026-12-04 21:07:23] A rechazado pantalla de reserva: Reservar boletas, localidad 1 | Reserva 2 creada. | Localidad | 1 | Cantidad | 1 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Ir a pagar
[2026-12-04 21:07:24] A rechazado pantalla de pago, ruta /comprador/pagar/2: Pagar reserva 2 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:25] SQL: select id, monto, vence_en, estado from reserva where id = 2 => 2|30000|2026-12-05 02:17:22.770831+00|VIGENTE
[2026-12-04 21:07:27] A rechazado la pantalla pide POST /pagos {"reserva_id":2} -> 200 {"reserva_id":2,"estado":"rechazado","referencia":"A-8b0e0318…","motivo":"Fondos insuficientes"}
[2026-12-04 21:07:27] A rechazado tras Pagar: Pagar reserva 2 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar | Pago rechazado: Fondos insuficientes | Puede intentar de nuevo dentro del plazo de la reserva.
[2026-12-04 21:07:27] SQL: select r.estado, p.estado, p.monto, left(p.referencia, 10) from reserva r join pago p on p.reserva_id = r.id where r.id = 2 => VIGENTE|RECHAZADO|30000|A-8b0e0318
[2026-12-04 21:07:28] A pendiente cartelera -> Reservar, ruta /comprador/reservar/1
[2026-12-04 21:07:29] A pendiente la pantalla pide POST /reservas {"localidad_id":1,"cantidad":1,"documento":"1000000003","correo":"demo@example.com","celular":"3000000001"} -> 201 {"reserva_id":3,"localidad_id":1,"cantidad":1,"precio_unitario":30000,"con_descuento":false,"monto":30000,"vence_en":"2026-12-04T21:17:28.932147-05:00","aviso_tarifa_general":false}
[2026-12-04 21:07:29] A pendiente pantalla de reserva: Reservar boletas, localidad 1 | Reserva 3 creada. | Localidad | 1 | Cantidad | 1 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Ir a pagar
[2026-12-04 21:07:31] A pendiente pantalla de pago, ruta /comprador/pagar/3: Pagar reserva 3 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:31] SQL: select id, monto, vence_en, estado from reserva where id = 3 => 3|30000|2026-12-05 02:17:28.932147+00|VIGENTE
[2026-12-04 21:07:33] A pendiente la pantalla pide POST /pagos {"reserva_id":3} -> 200 {"reserva_id":3,"estado":"pendiente","referencia":"A-a989fd9d…","motivo":null}
[2026-12-04 21:07:33] A pendiente tras Pagar: Pagar reserva 3 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar | Pago pendiente: espere la respuesta de la pasarela antes de pagar de nuevo.
[2026-12-04 21:07:33] SQL: select r.estado, p.estado, p.monto, left(p.referencia, 10) from reserva r join pago p on p.reserva_id = r.id where r.id = 3 => VIGENTE|PENDIENTE|30000|A-a989fd9d
[2026-12-04 21:07:34] URL de pago abierta directamente (sin pasar por la reserva): Pagar reserva 1 | El resumen de la reserva no está disponible en esta pantalla. | Pagar
[2026-12-04 21:07:34] consola tras los pagos, líneas con "Pasarela activa": ["INFO:     Pasarela activa: simulada_a"]
[2026-12-04 21:07:35] API detenida
[2026-12-04 21:07:35] 
--- H-01 con simulada_b
[2026-12-04 21:07:35] .env: PASARELA_PAGO=simulada_b
[2026-12-04 21:07:37] consola al arrancar (uvicorn arranque:crear_app --factory --app-dir src/backend):
    INFO:     Pasarela activa: simulada_b
    INFO:     SIA activo: simulado
    INFO:     Started server process [34636]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
[2026-12-04 21:07:39] B aprobado cartelera -> Reservar, ruta /comprador/reservar/1
[2026-12-04 21:07:40] B aprobado la pantalla pide POST /reservas {"localidad_id":1,"cantidad":1,"documento":"1000000001","correo":"demo@example.com","celular":"3000000001"} -> 201 {"reserva_id":4,"localidad_id":1,"cantidad":1,"precio_unitario":30000,"con_descuento":false,"monto":30000,"vence_en":"2026-12-04T21:17:39.770866-05:00","aviso_tarifa_general":false}
[2026-12-04 21:07:40] B aprobado pantalla de reserva: Reservar boletas, localidad 1 | Reserva 4 creada. | Localidad | 1 | Cantidad | 1 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Ir a pagar
[2026-12-04 21:07:41] B aprobado pantalla de pago, ruta /comprador/pagar/4: Pagar reserva 4 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:43] SQL: select id, monto, vence_en, estado from reserva where id = 4 => 4|30000|2026-12-05 02:17:39.770866+00|VIGENTE
[2026-12-04 21:07:45] B aprobado la pantalla pide POST /pagos {"reserva_id":4} -> 200 {"reserva_id":4,"estado":"aprobado","referencia":"B-699e1396…","motivo":null}
[2026-12-04 21:07:45] B aprobado tras Pagar: Pagar reserva 4 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar | Pago aprobado. Referencia: B-699e1396…
[2026-12-04 21:07:45] SQL: select r.estado, p.estado, p.monto, left(p.referencia, 10) from reserva r join pago p on p.reserva_id = r.id where r.id = 4 => CONFIRMADA|APROBADO|30000|B-699e1396
[2026-12-04 21:07:46] API detenida
[2026-12-04 21:07:46] git status --short = "" ; git diff --name-only HEAD = ""
[2026-12-04 21:07:46] 
--- H-02: valor no registrado
[2026-12-04 21:07:46] .env: PASARELA_PAGO=simulada_c
[2026-12-04 21:07:49] arranque con simulada_c sin registrar, código 1 
    arranque.ErrorDeConfiguracion: El backend no arranca:
    - La variable PASARELA_PAGO tiene un valor no válido: 'simulada_c'. Valores válidos: simulada_a, simulada_b.
[2026-12-04 21:07:49] 
--- H-02: ensayo desechable en el clon temporal: agregar simulada_c
[2026-12-04 21:07:49] git diff de arranque.py:
diff --git a/src/backend/arranque.py b/src/backend/arranque.py
index 6972842..a43bc59 100644
--- a/src/backend/arranque.py
+++ b/src/backend/arranque.py
@@ -16,0 +17 @@ from adaptadores.salida.pasarelas.pasarela_simulada_b import PasarelaSimuladaB
+from adaptadores.salida.pasarelas.pasarela_simulada_c import PasarelaSimuladaC
@@ -74,0 +76 @@ PASARELAS: dict[str, type[PasarelaPago]] = {
+    "simulada_c": PasarelaSimuladaC,
[2026-12-04 21:07:49] git diff --numstat: 2	0	src/backend/arranque.py | sin seguimiento: src/backend/adaptadores/salida/pasarelas/pasarela_simulada_c.py
[2026-12-04 21:07:52] consola al arrancar (uvicorn arranque:crear_app --factory --app-dir src/backend):
    INFO:     Pasarela activa: simulada_c
    INFO:     SIA activo: simulado
    INFO:     Started server process [33944]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
[2026-12-04 21:07:54] C aprobado cartelera -> Reservar, ruta /comprador/reservar/1
[2026-12-04 21:07:55] C aprobado la pantalla pide POST /reservas {"localidad_id":1,"cantidad":1,"documento":"1000000001","correo":"demo@example.com","celular":"3000000001"} -> 201 {"reserva_id":5,"localidad_id":1,"cantidad":1,"precio_unitario":30000,"con_descuento":false,"monto":30000,"vence_en":"2026-12-04T21:17:54.762019-05:00","aviso_tarifa_general":false}
[2026-12-04 21:07:55] C aprobado pantalla de reserva: Reservar boletas, localidad 1 | Reserva 5 creada. | Localidad | 1 | Cantidad | 1 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Ir a pagar
[2026-12-04 21:07:56] C aprobado pantalla de pago, ruta /comprador/pagar/5: Pagar reserva 5 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar
[2026-12-04 21:07:58] SQL: select id, monto, vence_en, estado from reserva where id = 5 => 5|30000|2026-12-05 02:17:54.762019+00|VIGENTE
[2026-12-04 21:08:00] C aprobado la pantalla pide POST /pagos {"reserva_id":5} -> 200 {"reserva_id":5,"estado":"aprobado","referencia":"C-8efa833d…","motivo":null}
[2026-12-04 21:08:00] C aprobado tras Pagar: Pagar reserva 5 | Monto | $ 30.000 | La reserva vence | 04/12/2026, 9:17 p. m. | Pagar | Pago aprobado. Referencia: C-8efa833d…
[2026-12-04 21:08:01] SQL: select r.estado, p.estado, p.monto, left(p.referencia, 10) from reserva r join pago p on p.reserva_id = r.id where r.id = 5 => CONFIRMADA|APROBADO|30000|C-8efa833d
[2026-12-04 21:08:01] API detenida
[2026-12-04 21:08:01] git diff --name-only HEAD -- src/backend/nucleo = ""
[2026-12-04 21:08:01] .env: PASARELA_PAGO=simulada_a
[2026-12-04 21:08:01] ensayo descartado; git status --short = ""
[2026-12-04 21:08:01] errores de JavaScript: 0
```

## Revalidación después de CU-10 (2026-12-09, `59517c0`, T-07-24)

Ejecutó: Mariana García · Revisa: Sergio Velásquez · Estado: revisada por Sergio Velásquez, 09/12/2026.

**Repetición en la revisión (09/12/2026, `main` en `3e2d55f`):** Sergio Velásquez pidió al agente de IA repetir las pruebas por la API, con PostgreSQL 17 temporal y una base vacía por pasarela. Con `simulada_a` y `simulada_b`, los 12 escenarios y los cuatro casos de aprobado tardío dieron los mismos resultados; Ruff, mypy e import-linter pasan (4 contratos cumplidos) y `git diff --name-only HEAD` quedó vacío. Además se cubrió parte de lo que no se había podido probar:

- Evento cancelado mientras la pasarela responde "aprobado": el pago se reembolsa ("el evento fue cancelado"), la reserva queda `ANULADA` y sin boletas.
- Pago de una reserva ya anulada: 409 `EventoNoDisponible`, "El evento fue cancelado.", sin llamar a la pasarela ni registrar un pago.
- Margen de sobreventa en el límite del plazo (T-07-25): con aforo 1, el pago se aprueba, la otra compra recibe `CupoAgotado` y queda una sola boleta ocupada.

CU-10 cambió `ServicioPagarReserva`: un "aprobado" que llega cuando la reserva ya no se puede confirmar se entrega a CU-10 ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)). Se repitieron los escenarios de la spec y se probó esa regla. Los resultados anteriores no se modifican.

**Resumen:** los 12 escenarios **cumplen** con `simulada_a` y `simulada_b`, y los cuatro casos de aprobado tardío se comportan como dice la spec.

**Entorno:** clon limpio de `main`, Python 3.12.5, PostgreSQL 17 temporal en un contenedor fuera del repositorio, base vacía por pasarela, `RELOJ=controlable` y `MENSAJERIA=consola`. Todo por la API (`POST /reservas`, `POST /pagos`, `POST /demo/reloj/adelantar`). Para contar las llamadas y demorar la respuesta se envolvió la pasarela simulada con un script de prueba fuera del repositorio.

### Escenarios

| Escenario | Resultado | Evidencia (igual con las dos pasarelas) |
|---|---|---|
| CU07-E01 Pago aprobado | Cumple | 200 `aprobado`; reserva `CONFIRMADA`, pago `APROBADO` por 60000 (el monto de la reserva) y 2 boletas |
| CU07-E02 Pago rechazado | Cumple | 200 `rechazado`, "Fondos insuficientes"; reserva `VIGENTE` |
| CU07-E03 Reintento tras un rechazo | Cumple | El segundo intento se acepta y queda como un segundo pago |
| CU07-E04 Pago pendiente | Cumple | 200 `pendiente`; reserva `VIGENTE` |
| CU07-E05 Nuevo intento con un pago pendiente | Cumple | 409 `PagoPendiente`; una sola llamada a la pasarela |
| CU07-E06 Reserva vencida | Cumple | Reloj +600 s: 409 `ReservaVencida`; 0 llamadas y 0 pagos |
| CU07-E07 Límite del plazo | Cumple | A 9:59, 200 `aprobado`; a 10:00, 409 `ReservaVencida` sin llamar a la pasarela |
| CU07-E08 Cierre de la venta | Cumple | Evento a 5 min, reloj +301 s: 409 `VentaCerrada`; 0 llamadas |
| CU07-E09 Dos pagos simultáneos | Cumple | 10 de 10 repeticiones: un 200 y un 409, con un solo pago activo |
| CU07-E10 Reserva ya pagada | Cumple | 409 `ReservaYaPagada`; sin una segunda llamada |
| CU07-E11 Reserva inexistente | Cumple | 404 `ReservaNoEncontrada` |
| CU07-E12 Cambio de pasarela por configuración | Cumple | Referencias `A-` y `B-` con los mismos resultados; `git diff --name-only HEAD` vacío |

### Aprobado que llega tarde

La pasarela de prueba retiene la respuesta "aprobado" mientras se adelanta el reloj.

| Caso | Resultado | Evidencia |
|---|---|---|
| La reserva vence y queda cupo | Cumple | `aprobado`; reserva `CONFIRMADA` con su boleta; sin reembolso |
| La reserva vence y otro comprador toma el último cupo | Cumple | `reembolsado`, "la reserva venció y ya no hay cupo suficiente"; 1 reembolso, 0 boletas |
| Llega la hora de inicio | Cumple | `reembolsado`, "la confirmación llegó desde la hora de inicio del evento"; 1 reembolso, 0 boletas |
| La pasarela rechaza el reembolso | Cumple | Responde `aprobado` con el motivo; el pago queda `APROBADO` sin boletas (DT-01) y no se reintenta |

### Arquitectura

Ruff, mypy e import-linter pasan (4 contratos cumplidos).

### No se probó

- El aprobado tardío sobre una reserva **anulada**: la cancelación (CU-04) todavía no está en `main`. Se valida con CU-04 (E20).
- La pantalla de pago en el navegador y el margen de sobreventa en el límite del plazo: son T-07-25 (#265).
