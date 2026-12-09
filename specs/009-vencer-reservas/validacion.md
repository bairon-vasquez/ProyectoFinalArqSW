# Validación CU-09: Vencer reservas sin pago confirmado

Autor: Sergio Velásquez · Estado: pendiente de revisión · **Parcial** · Ejecutada el 2026-12-08 sobre `feature/CU-09-vencer-reservas` en `d546302`

Spec: [spec.md](spec.md). **Resumen:** de 17 escenarios, **11 cumplen**, **3 no cumplen** (E10, E14 y E17: falta el aviso, que espera a CU-08) y **3 quedan sin validar** (E09, E15 y E16: dependen de CU-10).

**Repetida tras integrar `main`** (CU-08 hasta T-08-11, migración `0004` como única cabeza): mismos resultados.

## Entorno

PostgreSQL 17 y el backend en contenedores temporales con Python 3.12 y `requirements.txt`, `alembic upgrade head` (una sola cabeza, `0003`), `RELOJ=controlable`, `PASARELA_PAGO=simulada_a`. Los pagos `INICIADO` y la reserva `ANULADA` se prepararon con SQL, porque el sistema no puede producirlos a voluntad (CU-04 no existe). La tarea corrió con su intervalo real de 30 segundos.

## Validación funcional

| Escenario | Resultado | Evidencia (registro de la corrida) |
|---|---|---|
| CU09-E01 Vence sin pago | Cumple | `basico` pasa a `VENCIDA` y su cupo de 6 a 10. No hay aviso |
| CU09-E02 Límite del plazo | Cumple | En t0+9:59, tras un ciclo, `VIGENTE` y cupo 6; en t0+10:00, cupo 10 |
| CU09-E03 Se libera antes de la tarea | Cumple | En t0+10:00 la reserva aún figura `VIGENTE` y la cartelera ya muestra 10 |
| CU09-E04 No cuenta para el máximo | Cumple | El mismo comprador reserva 4 de nuevo: 201 |
| CU09-E05 Pagar una vencida | Cumple | 409 `ReservaVencida` antes del ciclo y 0 pagos registrados |
| CU09-E06 Una pagada no vence | Cumple | `pagada` sigue `CONFIRMADA`, cupo 6 |
| CU09-E07 Con pago rechazado | Cumple | `VENCIDA`; el pago conserva "Fondos insuficientes" |
| CU09-E08 Con pago pendiente | Cumple | `VENCIDA`; el pago sigue `PENDIENTE` |
| CU09-E09 Confirmación posterior | Sin validar | El pago queda `PENDIENTE`; procesar la confirmación es CU-10 |
| CU09-E10 Pago sin respuesta | **No cumple** | `VENCIDA` y pago `RECHAZADO` "sin respuesta de la pasarela", pero **no se notifica** (T-09-11 y T-09-12) |
| CU09-E11 No repite | Cumple | Tras otro ciclo, reservas y pagos sin cambios |
| CU09-E12 Reloj adelantable | Cumple | La tarea venció la reserva 24 s después de adelantar |
| CU09-E13 Reloj del sistema | Cumple | `POST /demo/reloj/adelantar` responde 404 |
| CU09-E14 Falla el aviso | **No cumple** | El aviso todavía no existe |
| CU09-E15 "Aprobado" tardío | Sin validar | CU-10 |
| CU09-E16 "Pendiente" o "rechazado" tardío | Sin validar | CU-10 |
| CU09-E17 Reserva anulada | **No cumple** | Sigue `ANULADA` y el pago queda `RECHAZADO`, pero **no se notifica** |

## Validación arquitectónica

- **Regla de dependencia:** el `grep` sobre `nucleo/` no devuelve nada; `lint-imports`: 4 contratos cumplidos.
- **ADR-001:** `VencerReservas` en `nucleo/puertos/entrada/vencer_reservas.py`, implementado por `ServicioVencerReservas`; la tarea está en `adaptadores/entrada/tarea_vencimiento.py`.
- **ADR-006:** una transacción por reserva, bloqueos reserva y luego pago (`nucleo/aplicacion/vencer_reservas.py`, `_vencer_una`).
- **ADR-007:** `reloj.ahora()` una vez por ciclo; la consulta recibe la hora como parámetro; intervalo de 30 s (`tarea_vencimiento.py`).
- **ADR-005:** sin verificar: el aviso no está construido.
- **Convenciones:** `ruff check`, `ruff format --check` y `mypy src/backend` sin errores. Sin cambios en el frontend ni migraciones.

## Pendiente

Repetir E10, E14 y E17 cuando CU-08 entregue la mensajería conectada (T-08-18); `RepositorioCompradores.obtener` ya está en `main` (T-09-11 y T-09-12). Los pagos que se rechacen antes de eso no recibirán aviso.

## Registro de la corrida

```text
0003 (head)
[01:28:19] POST /reservas {'localidad_id': 1, 'cantidad': 4, 'documento': '5000000001', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 1, "localidad_id": 1, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /reservas {'localidad_id': 2, 'cantidad': 4, 'documento': '1000000002', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 2, "localidad_id": 2, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /reservas {'localidad_id': 3, 'cantidad': 4, 'documento': '1000000003', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 3, "localidad_id": 3, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /reservas {'localidad_id': 4, 'cantidad': 4, 'documento': '5000000004', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 4, "localidad_id": 4, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /reservas {'localidad_id': 5, 'cantidad': 4, 'documento': '5000000005', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 5, "localidad_id": 5, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /reservas {'localidad_id': 6, 'cantidad': 4, 'documento': '5000000006', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 6, "localidad_id": 6, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:38:18.584467-05:00", "avi
[01:28:19] POST /pagos {'reserva_id': 2} -> 200 {"reserva_id": 2, "estado": "rechazado", "referencia": "A-247f4c3ab632434da1ad01d4e7eb94d3", "motivo": "Fondos insuficientes"}
[01:28:19] POST /pagos {'reserva_id': 3} -> 200 {"reserva_id": 3, "estado": "pendiente", "referencia": "A-55445abb4b7b434d8e63e9fa7bcc6625", "motivo": null}
[01:28:19] POST /pagos {'reserva_id': 5} -> 200 {"reserva_id": 5, "estado": "aprobado", "referencia": "A-822d1f7e17e24dc8ac3f50c7e566c44b", "motivo": null}
[01:28:19] SQL: pagos INICIADO insertados para iniciado y anulada; reserva anulada puesta en ANULADA
[01:28:19] inicial estado {'basico': ('VIGENTE',), 'rechazado': ('VIGENTE', 'RECHAZADO', 'Fondos insuficientes'), 'pendiente': ('VIGENTE', 'PENDIENTE', None), 'iniciado': ('VIGENTE', 'INICIADO', None), 'pagada': ('CONFIRMADA', 'APROBADO', None), 'anulada': ('ANULADA', 'INICIADO', None)}
[01:28:19] inicial cupo {'basico': 6, 'rechazado': 6, 'pendiente': 6, 'iniciado': 6, 'pagada': 6, 'anulada': 10}
[01:28:19] POST /demo/reloj/adelantar {'segundos': 599} -> 200 {"ahora": "2026-12-08T20:38:17.584467-05:00"}
[01:28:19] espera 35 s (un ciclo)
[01:28:54] t0+9:59 estado {'basico': ('VIGENTE',), 'rechazado': ('VIGENTE', 'RECHAZADO', 'Fondos insuficientes'), 'pendiente': ('VIGENTE', 'PENDIENTE', None), 'iniciado': ('VIGENTE', 'INICIADO', None), 'pagada': ('CONFIRMADA', 'APROBADO', None), 'anulada': ('ANULADA', 'INICIADO', None)}
[01:28:54] t0+9:59 cupo {'basico': 6, 'rechazado': 6, 'pendiente': 6, 'iniciado': 6, 'pagada': 6, 'anulada': 10}
[01:28:54] POST /demo/reloj/adelantar {'segundos': 1} -> 200 {"ahora": "2026-12-08T20:38:18.584467-05:00"}
[01:28:54] t0+10:00 antes del ciclo estado {'basico': ('VIGENTE',), 'rechazado': ('VIGENTE', 'RECHAZADO', 'Fondos insuficientes'), 'pendiente': ('VIGENTE', 'PENDIENTE', None), 'iniciado': ('VIGENTE', 'INICIADO', None), 'pagada': ('CONFIRMADA', 'APROBADO', None), 'anulada': ('ANULADA', 'INICIADO', None)}
[01:28:54] t0+10:00 antes del ciclo cupo {'basico': 10, 'rechazado': 10, 'pendiente': 10, 'iniciado': 10, 'pagada': 6, 'anulada': 10}
[01:28:54] POST /pagos {'reserva_id': 1} -> 409 {"codigo": "ReservaVencida", "mensaje": "La reserva venció: pasaron sus 10 minutos."}
[01:28:54] pagos de basico: [(0,)]
[01:29:19] la tarea venció la reserva 24 s después
[01:29:21] tras el ciclo estado {'basico': ('VENCIDA',), 'rechazado': ('VENCIDA', 'RECHAZADO', 'Fondos insuficientes'), 'pendiente': ('VENCIDA', 'PENDIENTE', None), 'iniciado': ('VENCIDA', 'RECHAZADO', 'sin respuesta de la pasarela'), 'pagada': ('CONFIRMADA', 'APROBADO', None), 'anulada': ('ANULADA', 'RECHAZADO', 'sin respuesta de la pasarela')}
[01:29:21] tras el ciclo cupo {'basico': 10, 'rechazado': 10, 'pendiente': 10, 'iniciado': 10, 'pagada': 6, 'anulada': 10}
[01:29:21] espera 35 s (otro ciclo)
[01:29:56] sin cambios tras otro ciclo: True
[01:29:56] POST /reservas {'localidad_id': 1, 'cantidad': 4, 'documento': '5000000001', 'correo': 'v@example.com', 'celular': '3000000000'} -> 201 {"reserva_id": 7, "localidad_id": 1, "cantidad": 4, "precio_unitario": 10000, "con_descuento": false, "monto": 40000, "vence_en": "2026-12-08T20:48:18.584467-05:00", "avi
== log del backend (errores)
0
RELOJ=sistema, adelantar -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
```
