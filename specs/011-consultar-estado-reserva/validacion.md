# Validación CU-11: Consultar el estado de la reserva y del pago

Ejecutó: Bairon Vásquez · Revisa: Mariana García · Estado: revisada por Mariana García, 09/12/2026 · Ejecutada el 2026-12-09 sobre `feature/CU-02-CU-11` en `0342377` (T-11-14)

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md).

**Resumen:** los 12 escenarios **cumplen**.

## Entorno

- Windows 11, Python 3.12, PostgreSQL 16 temporal fuera del repositorio, con `alembic upgrade head`.
- `RELOJ=controlable`, `PASARELA_PAGO=simulada_a`, `SIA=simulado`, `MENSAJERIA=consola`.
- E01 a E11 por la API; E12 en Microsoft Edge (sin ventana).

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU11-E01 Reserva con pago pendiente | Cumple | 200: "Concierto de gala", "General", 2 boletas, monto 60000, `vigente` con `vence_en`, pago `pendiente` con referencia `A-` |
| CU11-E02 Sin ningún pago | Cumple | 200, `vigente` y `pago: null` |
| CU11-E03 El pendiente se confirma | Cumple | Tras la notificación "aprobado": `confirmada` y pago `aprobado` |
| CU11-E04 Pago rechazado | Cumple | `vigente`, pago `rechazado` con motivo "Fondos insuficientes" |
| CU11-E05 Varios intentos | Cumple | En la base quedan `RECHAZADO` y `APROBADO`; la consulta muestra el aprobado, con su referencia |
| CU11-E06 Vencida por el reloj | Cumple | Reloj +601 s: responde `vencida` mientras la base todavía dice `VIGENTE` |
| CU11-E07 Anulada por cancelación | Cumple | Tras cancelar el evento: `anulada` |
| CU11-E08 Pago reembolsado | Cumple | Tras cancelar el evento: pago `reembolsado`, con su referencia |
| CU11-E09 No se encuentra | Cumple | Con el documento de otro y con un número inexistente: 404 `ReservaNoEncontrada`, con el mismo mensaje y sin datos |
| CU11-E10 Falta un dato | Cumple | Sin número, sin documento o con el documento en blanco: 422 que nombra el campo |
| CU11-E11 No cambia nada | Cumple | La reserva y el pago leídos de la base antes y después de consultar son iguales |
| CU11-E12 Desde la pantalla | Cumple | En `/comprador/estado` muestra evento, localidad, boletas, monto, vencimiento, estado y referencia del pago. Con otro documento muestra "No existe la reserva 1." y oculta el resultado anterior. Sin errores de JavaScript |

## Validación arquitectónica

- **Regla de dependencia:** cumple. import-linter mantiene los 4 contratos.
- **ADR-001:** `ServicioConsultarEstadoReserva` (`nucleo/aplicacion/consultar_estado_reserva.py:23`) implementa el puerto `ConsultarEstadoReserva` y solo `arranque.py:531` lo crea.
- **ADR-002:** la API traduce entre sus esquemas y los DTO (`rutas_comprador.py:100`); `ReservaNoEncontrada` ya se traduce a 404 en `errores.py`.
- **ADR-006:** el servicio no bloquea filas ni confirma la transacción (E11).
- **ADR-007:** el vencimiento se decide con el puerto `Reloj` (`consultar_estado_reserva.py:66`).
- **Convenciones:** `ruff check`, `ruff format --check`, `mypy`, `npm run lint` y `npm run build` pasan.
