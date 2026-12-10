# Validación CU-02: Editar evento en borrador

Ejecutó: Bairon Vásquez · Revisa: Mariana García · Estado: revisada por Mariana García, 09/12/2026 · Ejecutada el 2026-12-09 sobre `feature/CU-02-CU-11` en `0342377` (T-02-15)

Spec: [spec.md](spec.md). Formato de [prompts/5-validar.md](../../prompts/5-validar.md).

**Resumen:** los 10 escenarios **cumplen**. También queda cerrada la publicación simultánea (DT-09).

## Entorno

- Windows 11, Python 3.12, PostgreSQL 16 temporal fuera del repositorio, con `alembic upgrade head`.
- `RELOJ=controlable`, `MENSAJERIA=consola`.
- E01 a E09 por la API; E10 en Microsoft Edge (sin ventana).

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| CU02-E01 Cambiar los datos | Cumple | 200; en la base: "Gala de fin de año", 2027-06-21, 20:00, "Teatro", `BORRADOR`, con las mismas localidades |
| CU02-E02 Cambiar, agregar y quitar localidades | Cumple | Quedan solo "General" (150, 35000) y "VIP" (20, 90000) |
| CU02-E03 Datos inválidos | Cumple | Los 8 casos responden 422 `EventoInvalido` con el dato que falla, y el evento no cambia |
| CU02-E04 Publicado no se edita | Cumple | 409 "El evento no está en borrador: está publicado."; sin cambios |
| CU02-E05 Cancelado no se edita | Cumple | 409 "El evento no está en borrador: está cancelado." |
| CU02-E06 Inexistente | Cumple | 404 `EventoNoEncontrado` |
| CU02-E07 Sin la clave | Cumple | Sin clave y con clave incorrecta: 401; sin cambios |
| CU02-E08 Borrador vencido | Cumple | Publicarlo responde 422; tras editar la fecha (200) se publica (200) |
| CU02-E09 Editar y publicar a la vez | Cumple | 20 repeticiones: en 9 la edición entró antes (publicado con aforo 200) y en 11 se rechazó con 409 (publicado con aforo 100). Nunca otro resultado |
| CU02-E10 Desde la pantalla | Cumple | En `/admin/borradores`, "Editar evento 2" abre el formulario con los datos actuales; al guardar muestra "Cambios guardados: Obra corregida." y la lista muestra el nombre nuevo |

## Otros resultados

- **CU03-E04** (las localidades no cambian tras publicar): cumple, por CU02-E04.
- **DT-09:** 10 publicaciones simultáneas del mismo borrador, 5 veces: siempre una responde 200 y nueve 409. Antes respondían varias 200.

## Validación arquitectónica

- **Regla de dependencia:** cumple. import-linter mantiene los 4 contratos.
- **ADR-001:** `ServicioEditarEvento` (`nucleo/aplicacion/editar_evento.py:11`) implementa el puerto `EditarEvento` y solo `arranque.py:558` lo crea.
- **ADR-006:** editar (`editar_evento.py:27`) y publicar (`publicar_evento.py:32`) bloquean la fila del evento (E09).
- **ADR-007:** la fecha pasada se rechaza con la hora del puerto `Reloj` (E03, E08).
- **ADR-008:** la ruta nueva está en el router protegido (E07).
- **Convenciones:** `ruff check`, `ruff format --check`, `mypy`, `npm run lint` y `npm run build` pasan.
