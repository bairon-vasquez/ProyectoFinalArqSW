# Validación CU-08: Emitir y enviar boletas con QR

Revisa: Mariana García (gerente de calidad y proceso) · Estado: revisada por Mariana García, 09/12/2026 · Ejecutada el 08/12/2026 sobre `feature/T-08-07-boletas-composicion` en `039f4d5` (T-08-23), por Bairon Vásquez con el agente de IA

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md).

**Resumen:** los 14 escenarios de la spec **cumplen**. La validación arquitectónica encontró un punto que **no cumple** en la documentación (H-01). Las pantallas no se abrieron en un navegador.

## Entorno y arranque

- Windows 11, Python 3.12 en un entorno instalado desde `requirements.txt`, y PostgreSQL 17.12.
- Todo corrió fuera del repositorio: un clon en una carpeta temporal, con su propio `.env`, y un contenedor temporal de PostgreSQL en el puerto 15432.
- Comandos: `alembic upgrade head` (de `0001` a `0004`), `python -m scripts.cargar_datos` y `uvicorn arranque:crear_app --factory --app-dir src/backend`.
- Configuración base: `PASARELA_PAGO=simulada_a`, `MENSAJERIA=consola`, `RELOJ=sistema`. En CU08-E09 se usó `RELOJ=controlable`.
- Las reservas y los pagos se hicieron con `POST /reservas` y `POST /pagos`. Los resultados se comprobaron en las respuestas, en la base y en el registro del backend.
- En CU08-E08, E09, E10 y E14 un programa temporal arrancó la misma aplicación reemplazando una sola pieza: la función de códigos, la mensajería o el generador de QR.
- Los QR se leyeron con OpenCV, instalado solo en el entorno temporal.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU08-E01 Emisión al aprobarse el pago | Cumple | Reserva 1: 200 `aprobado`, pago `APROBADO`, reserva `CONFIRMADA` y 2 boletas `5V3PQGB94PDMXKHR` y `EGZ6QBPRU9VEKEME`: distintas, de 16 caracteres del alfabeto |
| CU08-E02 Una boleta por cada cupo | Cumple | Reserva de 4: exactamente 4 boletas |
| CU08-E03 Envío de las boletas | Cumple | Una sola notificación con asunto `Tus boletas: Concierto de la orquesta universitaria` y evento, fecha, hora, lugar, localidad, cantidad y 2 códigos, sin monto ([registro](#registro-de-una-notificación)); con `archivo`, además 2 PNG. La pantalla de pago solo muestra "Pago aprobado" y la referencia ([pagar-reserva.html](../../src/frontend/src/app/comprador/pagar-reserva/pagar-reserva.html), líneas 22 a 24) |
| CU08-E04 El QR corresponde al código | Cumple | Los 2 PNG guardados por la mensajería `archivo` se leyeron como `NF63LGEBHBTRS4A6` y `SECEK5BNPTER58GG`, los códigos de la base y en el mismo orden |
| CU08-E05 Pago rechazado | Cumple | 200 `rechazado` ("Fondos insuficientes"), reserva `VIGENTE`, 0 boletas y ninguna notificación nueva |
| CU08-E06 Pago pendiente | Cumple | 200 `pendiente`, reserva `VIGENTE`, 0 boletas y ninguna notificación nueva |
| CU08-E07 No se emiten dos veces | Cumple | Segundo pago de la reserva 1: 409 `ReservaYaPagada`; siguen 2 boletas y el número de notificaciones no cambia |
| CU08-E08 Código repetido | Cumple | El primer código generado ya existía: aviso `Código de boleta repetido en la reserva 31`, nuevo código, pago `APROBADO` y 2 boletas distintas |
| CU08-E09 La emisión sigue fallando | Cumple | La primera boleta entra y la segunda falla 3 veces: 500 `EmisionFallida` con "El pago no se pudo confirmar. No pagues de nuevo; si te cobraron, comunícate con la pasarela.", pago `INICIADO`, reserva `VIGENTE`, 0 boletas y ninguna notificación. Al adelantar 601 s: reserva `VENCIDA` y pago `RECHAZADO` ("sin respuesta de la pasarela"). La pantalla muestra el mensaje de la API ([error-api.ts](../../src/frontend/src/app/api/error-api.ts) y línea 40 de la pantalla de pago) |
| CU08-E10 Falla la mensajería | Cumple | 200 `aprobado`, reserva `CONFIRMADA`, 2 boletas; en el registro `No se enviaron las boletas de la reserva 33` con la causa, sin reintento. La respuesta es la de un pago sin fallos |
| CU08-E11 Códigos únicos y no consecutivos | Cumple | 100 boletas de 25 pagos: 0 repetidos y 0 pares seguidos consecutivos |
| CU08-E12 Cambio de mensajería | Cumple | `consola`: la notificación sale en la consola con "Imágenes adjuntas: 2" y no se crea `notificaciones/`. Tras editar el `.env` y reiniciar: `Mensajería activa: archivo`, `notificaciones/notificaciones.log` y los PNG en `notificaciones/adjuntos/`. `git diff --name-only HEAD` y `git status` vacíos |
| CU08-E13 Mensajería mal configurada | Cumple | Sin valor: no arranca, "Falta la variable MENSAJERIA. Valores válidos: consola, archivo". Con `correo`: no arranca, "tiene un valor no válido: 'correo'. Valores válidos: consola, archivo" |
| CU08-E14 Falla la generación del QR | Cumple | 200 `aprobado`, reserva `CONFIRMADA`, 2 boletas, ninguna notificación y `No se enviaron las boletas de la reserva 34` en el registro |

### Registro de una notificación

```text
INFO:     Notificación para c1000000001@example.com (3001234567)
Asunto: Tus boletas: Concierto de la orquesta universitaria
Evento: Concierto de la orquesta universitaria
Fecha: 07/01/2027
Hora de inicio: 19:00
Lugar: Auditorio principal
Localidad: General
Cantidad: 2
Códigos:
5V3PQGB94PDMXKHR
EGZ6QBPRU9VEKEME
Imágenes adjuntas: 2
```

## Validación arquitectónica

Las rutas parten de `src/backend/`.

| Verificación | Resultado | Evidencia |
|---|---|---|
| Regla de dependencia | Cumple | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `lint-imports`: 4 contratos cumplidos, 0 rotos |
| ADR-001 (hexagonal) | Cumple | Puerto `EmitirBoletas` en `nucleo/puertos/entrada/emitir_boletas.py:13`, servicio en `nucleo/aplicacion/emitir_boletas.py:25`; solo `arranque.py:340` lo crea |
| ADR-002 (FastAPI) | Cumple | `EmisionFallida` se traduce solo en `adaptadores/entrada/api/errores.py:54` |
| ADR-005 (mensajería) | Cumple | Registro `MENSAJERIAS` en `arranque.py:99`; cada adaptador anuncia que está activo (`mensajeria_consola.py:15`, `mensajeria_archivo.py:22`); E12 y E13 |
| ADR-006 (persistencia) | Cumple | `emitir` dentro de la transacción 2 (`nucleo/aplicacion/pagar_reserva.py:116`) y `enviar` después (`:64`); punto de guardado en `repositorios_sql.py:226`; código `UNIQUE` en `modelos.py:140`; E08 y E09 |
| ADR-009 (QR) | No cumple | `qrcode` solo se importa en `adaptadores/salida/qr/generador_qr_imagen.py`, y Ruff e import-linter prohíben `qrcode` y `png` en el núcleo. Falta `png` en la vista de desarrollo (H-01) |
| Convenciones de AGENTS.md | Cumple | `ruff check` sin errores; `ruff format --check`: 64 archivos; `mypy src/backend` sin errores; ningún identificador con tildes ni `ñ` |

## Hallazgos

No se corrigió código ni documentos en esta fase.

| ID | Esperado | Obtenido | Dónde |
|---|---|---|---|
| H-01 | La [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) pide agregar al comando 1 el nombre de una librería nueva en el mismo pull request, y el ADR-009 cuenta con que ese comando busque `qrcode` y `png` | El comando 1 y la regla D1 solo nombran `qrcode`. T-08-13 solo cambió `pyproject.toml`, así que Ruff e import-linter sí lo cubren | `docs/vistas/03-desarrollo.md`, sección 4 |

**Revisión posterior (08/12/2026):** H-01 corregido. La regla D1 y el comando 1 ya incluyen `png`. El comando da 0 líneas y encuentra un `import png` de prueba en el núcleo.

## Observaciones

- **Pantallas:** lo que ve el comprador (E03, E09 y E10) se comprobó con las respuestas de la API y leyendo la plantilla; no se abrió Angular. El frontend no cambió en CU-08.
- **Aviso al vencer:** en E09, al vencer la reserva no salió ninguna notificación. El aviso es de CU-09 y está pendiente en su T-09-12.
- **Aprobación tardía:** mientras no exista CU-10, una respuesta aprobada después del vencimiento confirma la reserva y emite boletas sin revisar el cupo ([ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md)). No es un escenario de CU-08 y no se probó.
