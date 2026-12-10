# Validación: mejora visual del frontend

Estado: pendiente de revisión · Ejecutada el 09/12/2026 sobre `feature/T-MV-mejora-visual` en `93cba53` (T-MV-09)

[Spec](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

**Resumen:** los 10 escenarios cumplen.

**Entorno:** compilación del frontend servida en `localhost:4300`, Microsoft Edge manejado por un script fuera del repositorio, backend de `main` con PostgreSQL 16 temporal, `RELOJ=controlable`, `PASARELA_PAGO=simulada_a` y `MENSAJERIA=consola`.

## Validación funcional

| Escenario | Resultado | Evidencia |
|---|---|---|
| MV-E01 La dirección raíz muestra la cartelera | Cumple | Al abrir `/` el navegador queda en `/comprador` con el título "Cartelera" |
| MV-E02 Navegación en todas las pantallas | Cumple | En las 14 pantallas recorridas hay tres enlaces y uno solo marcado como actual |
| MV-E03 Navegación de la administración | Cumple | "Registrar evento", "Borradores" y "Publicados"; en cada pantalla queda marcado el suyo |
| MV-E04 Cartelera legible | Cumple | 3 eventos en 3 bloques, con 6 botones "Reservar" |
| MV-E05 La reserva nombra el evento y la localidad | Cumple | Título "Reservar boletas: Concierto de la orquesta universitaria" y "Localidad General" |
| MV-E06 El comprador conserva el número de su reserva | Cumple | "Reserva 1 creada." a 21,6 px, con el enlace a "Consultar mi reserva" |
| MV-E07 Los resultados se distinguen | Cumple | Aprobado, rechazado, pendiente y reembolsado tienen fondos distintos y cada texto dice el resultado. El reembolsado de la pantalla de pago se probó con una respuesta simulada en el navegador |
| MV-E08 Se usa desde un celular | Cumple | Con 390 px de ancho, ninguna de las 14 pantallas supera ese ancho |
| MV-E09 Se usa con teclado | Cumple | Al recorrer con Tab todos los elementos se resaltan. Contraste mínimo medido: 7,01 a 1. La primera corrida encontró el campo de fecha sin resaltado y se corrigió |
| MV-E10 El comportamiento no cambia | Cumple | 10 de 10 flujos pasan haciendo clic: registrar, editar, publicar, comprar, consultar, reembolso y cancelar. `git diff` frente a `main` no toca `src/backend` ni `package.json` |

## Validación arquitectónica

- Regla de dependencia: no cambia ningún archivo de `src/backend/`.
- ADR-003: no se agregó ninguna biblioteca; todo es CSS propio.
- El frontend sigue sin reglas de negocio. La pantalla de reserva consulta la cartelera solo para mostrar los nombres.
- ADR-007: no se agregó ninguna cuenta regresiva con la hora del navegador.
- Lint, formato y compilación sin avisos.

## No se probó

- Otros navegadores distintos de Edge.
- Lector de pantalla.
