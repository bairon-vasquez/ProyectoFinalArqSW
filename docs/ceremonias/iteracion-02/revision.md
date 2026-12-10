# Acta de revisión de la iteración 2

Registra: Mariana García (planeación y calidad) · Equipo LasPalomas · Iteración 2, del 05/12 al 11/12/2026 (versión v1.0) · Estado: **aprobada** por el equipo el 09/12/2026.

Fuentes: la [planeación](planeacion.md), la [retrospectiva](retrospectiva.md), los `validacion.md` de [specs/](../../../specs/), el [guion de la demostración](../../demo.md), y `main` y los issues consultados el 09/12/2026, con `main` en `65f8841`.

## 1. Datos de la reunión

- **Fecha:** 09/12/2026, hacia las 10:00 p. m.
- **Asistentes:** Sergio Velásquez y Mariana García.
- **Versión revisada:** `main` en `65f8841`, antes de la etiqueta v1.0.

## 2. Qué se entregó

- **CU-02, Editar evento en borrador:** completo, con su pantalla.
- **CU-04, Cancelar evento:** anula las reservas, reembolsa los pagos y avisa a los compradores.
- **CU-08, Emitir y enviar boletas con QR:** completo, con mensajería por consola o por archivo.
- **CU-09, Vencer reservas:** libera el cupo a los 10 minutos.
- **CU-10, Procesar la confirmación de la pasarela:** incluye la confirmación tardía y el reembolso automático.
- **CU-11, Consultar el estado de la reserva y del pago:** completo, con su pantalla.
- **CU-12, Acceso a la administración:** con clave de administración.
- **Mejora visual del frontend:** navegación, estilos y resultados más claros ([spec](../../mejoras/mejora-visual-frontend/spec.md)).
- **Documentación:** arquitectura, vistas de procesos y física, secuencias, README y guion de la demostración.

Con los cinco de la iteración 1, los doce casos de uso del catálogo están construidos.

## 3. Resultado de las validaciones

Los 168 escenarios de los doce casos de uso cumplen, contando las revalidaciones.

| Caso de uso | Escenarios que cumplen |
|---|---|
| [CU-01](../../../specs/001-registrar-evento/validacion.md) | 10 de 10 |
| [CU-02](../../../specs/002-editar-evento/validacion.md) | 10 de 10 |
| [CU-03](../../../specs/003-publicar-evento/validacion.md) | 10 de 10 |
| [CU-04](../../../specs/004-cancelar-evento/validacion.md) | 21 de 21 |
| [CU-05](../../../specs/005-consultar-cartelera/validacion.md) | 9 de 9 |
| [CU-06](../../../specs/006-reservar-boletas/validacion.md) | 20 de 20 |
| [CU-07](../../../specs/007-pagar-reserva/validacion.md) | 12 de 12 |
| [CU-08](../../../specs/008-emitir-boletas/validacion.md) | 14 de 14 |
| [CU-09](../../../specs/009-vencer-reservas/validacion.md) | 17 de 17 |
| [CU-10](../../../specs/010-procesar-confirmacion/validacion.md) | 22 de 22 |
| [CU-11](../../../specs/011-consultar-estado-reserva/validacion.md) | 12 de 12 |
| [CU-12](../../../specs/012-acceso-administracion/validacion.md) | 11 de 11 |

La [mejora visual](../../mejoras/mejora-visual-frontend/validacion.md) cumple sus 10 escenarios. Su validación sigue en estado "pendiente de revisión"; las de CU-04 y CU-12 se revisaron el 09/12.

## 4. Objetivos de la planeación

- **Venta de punta a punta con emisión y envío de boletas (CU-08):** cumplido.
- **Vencimiento, confirmación tardía y cancelación (CU-09, CU-10 y CU-04):** cumplido.
- **Cerrar lo que quedaba de la iteración 1:** cumplido. CU03-E06 se validó, la publicación simultánea se corrigió y las validaciones se revisaron.
- **Casos de uso "si sobra tiempo" (CU-12, CU-11 y CU-02):** cumplido; no se recortó ninguno.
- **Entregar la v1.0 un día antes de la sustentación:** pendiente la etiqueta (#263).

### 4.1. Horas

Cerca de 66 h reales del equipo frente a 60 h estimadas. El detalle está en la [retrospectiva](retrospectiva.md#4-horas-estimadas-frente-a-reales).

### 4.2. Demostración

Se siguió el [guion](../../demo.md) en una copia limpia del repositorio, con una base de datos temporal. Muestra el objetivo OB-03: cambiar de proveedor sin tocar el código.

| Paso | Resultado |
|---|---|
| Comprar con `PASARELA_PAGO=simulada_a` | Pagos aprobados, con referencia `A-` |
| Cambiar en el `.env` a `simulada_b` y `MENSAJERIA=archivo`, y reiniciar el backend | Pago aprobado, con referencia `B-` |
| Revisar la notificación | Los códigos QR de las 2 boletas quedaron en `notificaciones/adjuntos/` |
| Comprobar el código con `git status` | Sin cambios |

## 5. Qué quedó abierto

Deuda técnica vigente ([arquitectura](../../arquitectura.md#9-riesgos-y-deuda-técnica)):

- **DT-01:** reembolso rechazado por la pasarela.
- **DT-02:** pago sin respuesta de la pasarela.
- **DT-03:** un proveedor nuevo obliga a editar `arranque.py`.
- **DT-04:** las reservas de una localidad se atienden una por una; no se probó con volumen.
- **DT-07:** las boletas que no llegan no se reenvían.
- **DT-08:** una cancelación interrumpida no se completa sola.

## 6. Comentarios de la revisión

No se anotaron comentarios durante la reunión.
