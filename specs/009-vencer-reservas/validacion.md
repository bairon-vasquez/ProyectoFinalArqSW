# Validación CU-09: Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Estado: revisada por Mariana García, 09/12/2026 · Ejecutada el 2026-12-09 sobre `feature/T-09-11-aviso-vencer-reservas` en `cdacb8b`

Spec: [spec.md](spec.md). **Resumen:** los **17 escenarios cumplen**. E15 y E16 se validaron con CU-10; los otros 15, en esta corrida.

## Entorno

PostgreSQL 17 y Python 3.12 en contenedores temporales, fuera del repositorio, con `alembic upgrade head` (una sola cabeza, `0004`), `PASARELA_PAGO=simulada_a` y `MENSAJERIA=consola`. La API se levantó con `arranque.crear_app()` y uvicorn, y la tarea periódica corrió con su intervalo real de 30 segundos.

La mensajería se sustituyó por una subclase del adaptador real, para contar los avisos y forzar el fallo de E14. Los pagos `INICIADO` y la reserva `ANULADA` se prepararon con SQL, porque el sistema no puede producirlos a voluntad (CU-04 no existe todavía).

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU09-E01 Vence sin pago | Cumple | La reserva pasa a `VENCIDA`, el cupo de 6 a 10 y no hay aviso |
| CU09-E02 Límite del plazo | Cumple | En t0+9:59, tras un ciclo, sigue `VIGENTE` y cupo 6; en t0+10:00, cupo 10 |
| CU09-E03 Se libera antes de la tarea | Cumple | En t0+10:00 la reserva aún figura `VIGENTE`, la cartelera muestra 10 y otro comprador reserva 4: 201 |
| CU09-E04 No cuenta para el máximo | Cumple | El mismo comprador reserva 4 de nuevo: 201 |
| CU09-E05 Pagar una vencida | Cumple | 409 `ReservaVencida` antes del ciclo y 0 pagos registrados |
| CU09-E06 Una pagada no vence | Cumple | Sigue `CONFIRMADA`, cupo 6, sin aviso |
| CU09-E07 Con pago rechazado | Cumple | `VENCIDA`, cupo 10; el pago conserva "Fondos insuficientes"; sin aviso |
| CU09-E08 Con pago pendiente | Cumple | `VENCIDA`, cupo 10; el pago sigue `PENDIENTE`; sin aviso |
| CU09-E09 Confirmación posterior | Cumple | La notificación "aprobado" responde 200: reserva `CONFIRMADA` y 4 boletas |
| CU09-E10 Pago sin respuesta | Cumple | `VENCIDA`, cupo 10, pago `RECHAZADO` "sin respuesta de la pasarela" y un aviso: "Tu reserva venció" / "venció y no se emitieron boletas" / "Si te hicieron el cobro, comunícate directamente con la pasarela de pago" |
| CU09-E11 No repite | Cumple | Tras otro ciclo, reservas y pagos sin cambios; los avisos siguen en 3 |
| CU09-E12 Reloj adelantable | Cumple | La tarea venció la reserva 25 s después de adelantar |
| CU09-E13 Reloj del sistema | Cumple | Con `RELOJ=sistema`, `POST /demo/reloj/adelantar` responde 404 |
| CU09-E14 Falla el aviso | Cumple | `VENCIDA`, cupo 10, pago `RECHAZADO`; el registro dice "No se envió el aviso de la reserva 7" y hubo un solo intento |
| CU09-E15 "Aprobado" tardío | Cumple | [Validación de CU-10](../010-procesar-confirmacion/validacion.md): con y sin la tarea, sin cupo se reembolsa y no se excede el aforo; con cupo se confirma (CU10-E19) |
| CU09-E16 "Pendiente" o "rechazado" tardío | Cumple | [Validación de CU-10](../010-procesar-confirmacion/validacion.md): `VENCIDA/PENDIENTE` y `VENCIDA/RECHAZADO` con "Fondos insuficientes" |
| CU09-E17 Reserva anulada | Cumple | Sigue `ANULADA`, el pago queda `RECHAZADO` "sin respuesta de la pasarela" y se envía un aviso |

## Validación arquitectónica

- **Regla de dependencia:** el `grep` sobre `nucleo/` no devuelve nada; `lint-imports`: 4 contratos cumplidos.
- **ADR-001:** `VencerReservas` en `nucleo/puertos/entrada/vencer_reservas.py`, implementado por `ServicioVencerReservas`; la tarea está en `adaptadores/entrada/tarea_vencimiento.py`.
- **ADR-005:** el aviso sale por el puerto `ServicioMensajeria`; `arranque.crear_vencer_reservas` entrega el adaptador que elige `MENSAJERIA`.
- **ADR-006:** una transacción por reserva, bloqueos reserva y luego pago; el aviso se envía después de confirmar (`nucleo/aplicacion/vencer_reservas.py`, `_vencer_una`).
- **ADR-007:** `reloj.ahora()` una vez por ciclo; la consulta recibe la hora como parámetro; intervalo de 30 s (`tarea_vencimiento.py`).
- **Convenciones:** `ruff check`, `ruff format --check` y `mypy src/backend` sin errores. Sin cambios en el frontend ni migraciones.
