# Validación CU-04: Cancelar evento

Ejecutó: Mariana García · Revisa: Bairon Vásquez · Estado: revisada por Bairon Vásquez, 09/12/2026 · Ejecutada el 2026-12-09 sobre `main` en `3669368` (T-04-24)

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md).

**Resumen:** los 21 escenarios **cumplen**. No se corrigió código.

**Repetición en la revisión (09/12/2026, `main` en `65f8841`):** Bairon Vásquez pidió al agente de IA repetir los escenarios en un clon limpio, con PostgreSQL 16 temporal. Los 21 volvieron a cumplir: E01 a E15 y E19 a E21 por la API con las dos pasarelas, E16 en Edge, y E17 y E18 cambiando solo la configuración.

## Entorno

- Windows 11, Python 3.12.5, clon limpio de `main`.
- PostgreSQL 17 temporal en un contenedor fuera del repositorio, con la base recreada con `alembic upgrade head`.
- `RELOJ=controlable`, `SIA=simulado`. E01 a E15 y E19 a E21 se ejecutaron por la API con `PASARELA_PAGO=simulada_a` y de nuevo con `simulada_b`.
- E16 en Microsoft Edge (sin ventana), con `npm start` y la API en `localhost:8000`.
- Dobles de prueba, en un script fuera del repositorio: una pasarela que rechaza o no responde un reembolso, que deja un pago pendiente o que retiene su respuesta; y una mensajería que falla. Las notificaciones se leyeron del registro del backend.

## Validación funcional

| Escenario | Resultado | Evidencia (igual con las dos pasarelas) |
|---|---|---|
| CU04-E01 Cancelar con reservas y boletas pagadas | Cumple | 200 `cancelado`. Dos reembolsos, 60000 y 30000, sobre las referencias de cada pago; pagos `REEMBOLSADO`, boletas `REEMBOLSADA`, reservas pagadas siguen `CONFIRMADA`; la vigente queda `ANULADA`. Un aviso por comprador, también al que tenía dos reservas; el de quien pagó dice monto y referencia |
| CU04-E02 Sale de la cartelera | Cumple | `GET /cartelera` no incluye el evento |
| CU04-E03 No admite reservas ni pagos | Cumple | Reservar: 409 `EventoNoDisponible`. Pagar la reserva anulada: 409 "El evento fue cancelado.", 0 llamadas a la pasarela y 0 pagos |
| CU04-E04 Un cancelado no se publica | Cumple | 409 "El evento no está en borrador: está cancelado."; sigue `CANCELADO` |
| CU04-E05 Sin reservas ni ventas | Cumple | 200 `cancelado`; 0 reembolsos y 0 avisos |
| CU04-E06 Ya cancelado | Cumple | 409 `EventoNoPublicado`, "este está cancelado"; sin reembolsos ni avisos nuevos |
| CU04-E07 Un borrador | Cumple | 409 `EventoNoPublicado`; sigue `BORRADOR` |
| CU04-E08 Evento inexistente | Cumple | 404 `EventoNoEncontrado` |
| CU04-E09 Sin la clave | Cumple | Sin clave y con clave incorrecta: 401; el evento sigue `PUBLICADO`, las reservas no cambian, 0 reembolsos y 0 avisos |
| CU04-E10 Pago pendiente confirmado después | Cumple | Al cancelar: reserva `ANULADA`, pago `PENDIENTE`, sin reembolso. `POST /notificaciones/pagos` "aprobado": `reembolsado`, un reembolso, segundo aviso y 0 boletas |
| CU04-E11 Reserva vencida con pago pendiente | Cumple | El aviso dice "Tienes un pago sin confirmar: si te cobraron, se te reembolsará."; al confirmar, `reembolsado` sin boletas |
| CU04-E12 La pasarela rechaza un reembolso | Cumple | Con un rechazo y una pasarela sin respuesta: el otro reembolso se hace; los dos fallidos quedan en el resumen, con pago `APROBADO` y boletas `EMITIDA`, sin reintento; su aviso pide contactar a la pasarela |
| CU04-E13 Falla el envío de un aviso | Cumple | 200 `cancelado`, 2 reembolsos hechos; los 3 documentos en `avisos_fallidos` y 3 fallos en el registro |
| CU04-E14 Confirmada sin boletas | Cumple | Boletas borradas con SQL: el pago queda `REEMBOLSADO` y se envía el aviso |
| CU04-E15 Reservar mientras se cancela | Cumple | 20 repeticiones por pasarela: siempre `CANCELADO` con 0 reservas vigentes; la reserva se rechazó (409) o entró antes y quedó anulada (201) |
| CU04-E16 Desde la pantalla | Cumple | En `/admin/publicados`: lista el evento, pide confirmar con "No se puede deshacer", "Volver" lo deja `PUBLICADO` y, al confirmar, muestra reservas anuladas 1, reembolsos hechos 2, fallidos 0 y avisos fallidos 0 |
| CU04-E17 Otra pasarela por configuración | Cumple | Mismos resultados con referencias `A-` y `B-`; `git diff --name-only HEAD` vacío |
| CU04-E18 Otra mensajería por configuración | Cumple | Con `consola`, los 3 avisos salen en la consola y ninguno en el archivo; con `archivo`, quedan los 3 en `notificaciones/notificaciones.log`; `git diff` vacío |
| CU04-E19 Evento ya iniciado | Cumple | 200 `cancelado`, reembolsos de 60000 y 30000, reserva vigente anulada y un aviso a cada uno |
| CU04-E20 Aprueba después de cancelar un pago iniciado | Cumple | La respuesta retenida llega tras cancelar: 200 `reembolsado`, reserva `ANULADA`, 0 boletas y aviso; sin error interno |
| CU04-E21 Pago iniciado sin respuesta | Cumple | Reloj +601 s: la tarea periódica deja el pago `RECHAZADO` "sin respuesta de la pasarela", la reserva sigue `ANULADA` y se envía el aviso de vencimiento |

## Validación arquitectónica

- **Regla de dependencia:** cumple. `nucleo/` no importa adaptadores, `fastapi`, `sqlalchemy` ni `pydantic`; import-linter mantiene los 4 contratos.
- **ADR-001:** `ServicioCancelarEvento` implementa el puerto `CancelarEvento` (`nucleo/aplicacion/cancelar_evento.py:58`) y solo `arranque.py:475` lo crea.
- **ADR-005:** el reembolso y los avisos salen por `PasarelaPago` y `ServicioMensajeria`; cambiar de adaptador no edita código (E17, E18).
- **ADR-006:** la primera transacción (`cancelar_evento.py:100`) no llama a sistemas externos; bloquea evento y localidades (`repositorios_sql.py:73`) y después las reservas (`repositorios_sql.py:267`).
- **ADR-007:** la vigencia se decide con el puerto `Reloj` (`cancelar_evento.py:119`).
- **ADR-008:** las rutas nuevas entran en el router protegido (`aplicacion.py:73` y `:77`); E09.
- **Convenciones:** `ruff check`, `ruff format --check`, `mypy` y `npm run lint` pasan.

## Observaciones

No cambian ningún resultado.

1. En E11 la reserva puede seguir `VIGENTE` en la base justo después de cancelar: su plazo ya pasó, así que no cuenta como vigente, y la tarea periódica de CU-09 la marca en su siguiente ciclo.
2. En E21 el comprador recibe dos avisos: el de la cancelación y, al cumplirse el plazo, el de CU-09, como dice la spec.
3. Siguen los límites aceptados en DT-08: si el backend se detiene a mitad de la cancelación, lo que falte no se completa solo. No se probó.
