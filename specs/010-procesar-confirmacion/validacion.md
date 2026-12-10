# Validación CU-10: Procesar la confirmación de la pasarela

Autor: Sergio Velásquez · Estado: revisada por Mariana García, 09/12/2026 · Ejecutada el 2026-12-08 sobre `feature/CU-10-procesar-confirmacion` en `a252ca0`

Spec: [spec.md](spec.md). **Resumen:** los **22 escenarios cumplen**, con `simulada_a` y con `simulada_b`. Quedan dos observaciones al final.

## Entorno

PostgreSQL 17 y Python 3.12 en contenedores temporales, `alembic upgrade head` (una sola cabeza, `0004`), `RELOJ=controlable`, `MENSAJERIA=consola`. La API se levantó con `arranque.crear_app()` y uvicorn, y se llamó por HTTP.

Para observar y forzar fallos, la pasarela y la mensajería se sustituyeron por subclases de los adaptadores reales. Los eventos, la cancelación y las reservas `ANULADA` se prepararon con SQL, porque CU-04 no existe.

En la evidencia, el estado se escribe reserva/pago/boletas.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU10-E01 Confirmación vigente | Cumple | 200; `CONFIRMADA/APROBADO/2`; un envío con 2 QR |
| CU10-E02 Rechazo vigente | Cumple | `VIGENTE/RECHAZADO/0`; aviso de rechazo; un nuevo pago responde 200 |
| CU10-E03 Rechazo vencida | Cumple | Pago `RECHAZADO`; sin aviso ni reembolso |
| CU10-E04 Tardía con cupo | Cumple | `CONFIRMADA/APROBADO/2`; cupo libre 8 |
| CU10-E05 Tardía sin cupo | Cumple | Pago `REEMBOLSADO`, 0 boletas, reembolso de 2000 sobre la referencia; cupo libre 1; el aviso trae evento, motivo, monto y referencia |
| CU10-E06 Desde la hora de inicio | Cumple | Pago `REEMBOLSADO`, 0 boletas |
| CU10-E07 Evento cancelado | Cumple | Pago `REEMBOLSADO`, motivo "el evento fue cancelado" |
| CU10-E08 Más de 4 boletas | Cumple | Pago `REEMBOLSADO`, motivo del máximo de 4 |
| CU10-E09 Repetida | Cumple | Dos repeticiones: 200, sin cambios, sin avisos ni reembolsos |
| CU10-E10 Simultáneas | Cumple | 10 de 10: dos 200, un solo envío, 2 boletas |
| CU10-E11 Último cupo | Cumple | 10 de 10: la reserva nueva responde 201, el pago se reembolsa y hay 1 sola boleta ocupada. El orden contrario no se dio en la prueba concurrente |
| CU10-E12 Sigue pendiente | Cumple | `VIGENTE/PENDIENTE/0`; sin avisos |
| CU10-E13 Desconocido o inválido | Cumple | 404 `PagoNoEncontrado`; 422 `NotificacionInvalida`; 422 con un cuerpo que no es objeto |
| CU10-E14 Reembolso rechazado | Cumple | Rechazo y falta de respuesta: pago `APROBADO`, 0 boletas, un solo intento, aviso para contactar a la pasarela |
| CU10-E15 Cinco casos tardíos | Cumple | Con cupo `APROBADO/2`; los otros cuatro `REEMBOLSADO/0`; 0 reservas pagadas dos veces; 0,1 s |
| CU10-E16 Otra pasarela | Cumple | Todos los escenarios repetidos con `simulada_b` (referencias `B-`); `git diff --name-only HEAD` vacío |
| CU10-E17 Falla el aviso | Cumple | 200; se conserva `CONFIRMADA/APROBADO/2` o el pago `REEMBOLSADO` |
| CU10-E18 Falla la emisión | Cumple | 500 `EmisionFallida`; `VIGENTE/PENDIENTE/0`; al repetir la notificación, `CONFIRMADA/APROBADO/2` |
| CU10-E19 Aprobado tardío de CU-07 | Cumple | Con y sin la tarea de vencimiento: `aprobado`, `CONFIRMADA/APROBADO/2` |
| CU10-E20 Reserva anulada | Cumple | 200 `reembolsado`; `ANULADA/REEMBOLSADO/0`; aviso; sin error interno |
| CU10-E21 Descuento ya usado | Cumple | Pago `REEMBOLSADO`, 0 boletas |
| CU10-E22 Aprobado desde el inicio | Cumple | 200 `reembolsado`; pago `REEMBOLSADO`, 0 boletas |

### Escenarios de otros casos de uso

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU09-E09 Confirmación posterior al vencimiento | Cumple | `CONFIRMADA/APROBADO/2` |
| CU09-E15 "Aprobado" tras el vencimiento, sin cupo | Cumple | Con y sin la tarea: `reembolsado`, 0 boletas, cupo sin exceder |
| CU09-E16 "Pendiente" o "rechazado" tardíos | Cumple | `VENCIDA/PENDIENTE/0` y `VENCIDA/RECHAZADO/0` con "Fondos insuficientes" |
| CU-04, D-13 | Cumple | Es CU10-E20 |
| CU-07: aprobado, rechazado y pendiente a tiempo | Cumple | Sin cambios; el aprobado envía las boletas |

## Validación arquitectónica

- **Regla de dependencia:** la búsqueda de imports en `nucleo/` no devuelve nada; import-linter, 4 contratos cumplidos.
- **Calidad:** Ruff, formato y mypy sin errores; `npm run lint` y `npm run build` correctos.
- **ADR-001 y vista de desarrollo:** puerto, servicio y `rutas_notificaciones_pago` con los nombres de la vista. Sin puertos de salida ni carpetas nuevas.
- **ADR-002:** las excepciones se traducen solo en `errores.py`; los esquemas Pydantic, en el adaptador.
- **ADR-005:** la ruta traduce con `interpretar_notificacion` del adaptador activo; CU-07 entrega a CU-10 el aprobado tardío.
- **ADR-006:** `ServicioProcesarConfirmacionPago._bloquear` toma comprador, localidad, reserva y pago; la pasarela y la mensajería se llaman después de confirmar.
- **ADR-007:** la hora sale del puerto `Reloj`.

## Observaciones

1. **Ventana estrecha en CU-07, en el límite del plazo.** La transacción 2 de CU-07 bloquea la reserva y el pago, pero no la localidad. Si un "aprobado" llega justo antes de t0 + 10:00 y otra reserva cuenta el cupo justo después, antes de que CU-07 confirme, las dos podrían quedarse con el mismo cupo. No se reprodujo; se deduce del código. Antes de CU-10 la ventana era cualquier momento posterior al vencimiento. Cerrarla exige que CU-07 bloquee la localidad: queda por decidir.
2. **La pantalla de pago no se probó en el navegador.** Compila y pasa el lint, pero los textos de reembolso no se vieron en ejecución.

Además, el arranque escribe dos veces "Pasarela activa", porque CU-07 y la ruta de notificaciones crean cada uno su instancia.
