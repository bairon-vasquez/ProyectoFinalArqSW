# Validación CU-12: Acceder a la parte de administración

Revisa: Bairon Vásquez · Estado: revisada por Bairon Vásquez, 09/12/2026 · Ejecutada el 08/12/2026 sobre `feature/CU-12-acceso-administracion` en `b6dc5f3` (T-12-12)

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md).

**Resumen:** los 11 escenarios **cumplen** y la validación arquitectónica no encontró incumplimientos.

**Repetición en la revisión (09/12/2026, `main` en `65f8841`):** Bairon Vásquez pidió al agente de IA repetir los escenarios en un clon limpio, con PostgreSQL 16 temporal. Los 11 volvieron a cumplir (E04 por revisión de código, en `rutas_admin.py:69`), y `ruff`, `mypy` (73 archivos) e `lint-imports` pasan.

**Repetición tras integrar `main` (`c59c2fd`, con el PR #233 de CU-08):** E01 a E03, E05 a E09 y E11 dieron los mismos resultados (20:36:06 a 20:37:03), y `ruff`, `mypy` (56 archivos) e `lint-imports` pasan. La integración no cambió el frontend. Las horas de las tablas son de la primera corrida.

**Segunda integración de `main` (con CU-09, PR #234 y #236):** hubo conflictos en `aplicacion.py` y `arranque.py`, resueltos conservando la clave de administración y la tarea de vencimiento. Se repitieron las mismas pruebas con los mismos resultados (20:46:18 a 20:47:28); `ruff`, `mypy` (64 archivos) e `lint-imports` pasan.

## Entorno

- Windows 11, Python 3.12.5 (el `.venv` del repositorio), Node 24.22.1 (el [ADR-003](../../docs/adr/ADR-003-frontend.md) fija Node 22) y Microsoft Edge sin ventana, manejado con Playwright desde fuera del repositorio.
- Base temporal: un contenedor `postgres:17` nuevo en el puerto 15433, eliminado al terminar.
- Backend: copia del commit validado (`git archive`) fuera del repositorio, con su propio `.env`. El `.env` del equipo no se usó ni se cambió.
- Frontend: `npm ci` y `npm start` en `src/frontend`.
- `RELOJ=sistema`, `PASARELA_PAGO=simulada_a`. Las claves son de ejemplo.

## Validación funcional

Las horas son las del equipo (America/Bogota).

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU12-E01 Operación con la clave válida | **Cumple** | 20:31:51, `POST /eventos` con la clave: 201, evento 1 `borrador` |
| CU12-E02 Solicitud sin la clave | **Cumple** | 20:31:54-58, las tres solicitudes: 401 `{"codigo":"AccesoNoAutorizado","mensaje":"La clave de administración falta o no es correcta."}`. La base siguió con `1:BORRADOR` |
| CU12-E03 Clave que no coincide | **Cumple** | 20:32:00-08, las cinco claves de la tabla: 401 con el mismo cuerpo. El evento 1 siguió en `BORRADOR` |
| CU12-E04 Comparación en tiempo constante | **Cumple** (revisión de código) | `rutas_admin.py:59` usa `secrets.compare_digest` sobre bytes |
| CU12-E05 Ruta nueva protegida | **Cumple** | Ruta `GET /ruta-de-prueba` agregada al router de administración sin verificación propia, desde un módulo fuera del repositorio. 20:32:26 sin clave: 401. 20:32:28 con clave: 200 `{"ok":true}` |
| CU12-E06 El comprador no necesita la clave | **Cumple** | 20:32:11-16, sin cabecera: `GET /cartelera` 200, `POST /reservas` 201 y `POST /pagos` 200 `aprobado` |
| CU12-E07 Cambiar la clave | **Cumple** | Se cambió solo el `.env` y se reinició. 20:32:21 con la anterior: 401. 20:32:23 con `clave-nueva-456789`: 200 |
| CU12-E08 La clave en las pantallas | **Cumple** | 20:33:17: registra el evento 6, ve los borradores y publica el 6; las cuatro solicitudes posteriores a escribir la clave válida la llevan en `X-Clave-Administracion`. Tras recargar y pasar a `/admin/borradores` no la pide. 20:34:39-40: "Olvidar clave" la vuelve a pedir en las dos pantallas. 20:33:19: una pestaña nueva la pide |
| CU12-E09 Clave incorrecta | **Cumple** | 20:33:16, con "otra-clave": muestra el mensaje, no crea el evento, vacía `sessionStorage`, vuelve a pedir la clave y conserva los siete campos escritos |
| CU12-E10 Ninguna clave real en el repositorio | **Cumple** | `.env.example:81` es `CLAVE_ADMINISTRACION=<clave>`; el README explica cómo definirla y entrar, sin ninguna clave; `.env` está ignorado por Git; las claves de ejemplo solo aparecen en `specs/` |
| CU12-E11 No arranca sin una clave válida | **Cumple** | 20:32:29-35, `uvicorn` termina con código 1 en los siete casos (ausente, vacía, 15 caracteres, espacio, tilde, `ñ` y marcador). El error nombra `CLAVE_ADMINISTRACION` y lo que se exige, sin el valor recibido |

## Validación arquitectónica

| Verificación | Resultado | Evidencia |
|---|---|---|
| Regla de dependencia | **Cumple** | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `git diff --name-only main -- src/backend/nucleo` vacío; `lint-imports`: 4 contratos cumplidos |
| ADR-001 y ADR-008 | **Cumple** | El núcleo no cambia; la dependencia se aplica al router completo (`rutas_admin.py:52` y `:62`, `aplicacion.py:59`); no hay entidad `Organizador` |
| ADR-002 (FastAPI) | **Cumple** | `APIKeyHeader` y `Security`, sin librerías nuevas; la respuesta 401 se arma en `errores.py:57` |
| ADR-003 (Angular) | **Cumple** | La pantalla no valida la clave: la envía y muestra lo que responde la API (E09) |
| ADR-005 (configuración) | **Cumple** | Solo `arranque.py` lee la variable (`:151`, `:173`, `:361`) |
| Convenciones de AGENTS.md | **Cumple** | `ruff check` y `ruff format --check` sin cambios pendientes; `mypy src/backend` sin errores; `npm run lint` y `npm run build` sin errores |

## Observaciones

Fuera de los escenarios de la spec:

- No hay enlaces entre las pantallas de administración (ya estaba fuera del alcance del plan): se cambió de pantalla por la dirección.
- No se probó escribir en la pantalla caracteres que una cabecera HTTP no admite (por ejemplo, un emoji).
