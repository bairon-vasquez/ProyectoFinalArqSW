# ADR-009: Librería para generar la imagen QR de las boletas

| Campo | Valor |
|---|---|
| Estado | **Propuesto** (pendiente de aprobación) |
| Autor | Bairon Vásquez, redactado con el agente de IA |
| Fecha | 08/12/2026 |
| Aprobación de arquitectura | Pendiente: Sergio Velásquez (gerente de desarrollo) |
| Relacionados | [ADR-001](ADR-001-estilo-arquitectonico.md) (QR en `adaptadores/salida/qr/`), [ADR-002](ADR-002-backend.md) (backend), [ADR-006](ADR-006-persistencia.md) (el QR va después de confirmar), [spec de CU-08](../../specs/008-emitir-boletas/spec.md) |

## 1. Contexto

CU-08 necesita una imagen PNG con el QR del código de cada boleta (RN-08). Ya está decidido **dónde** se genera: en el adaptador `GeneradorQRImagen`, detrás del puerto `GeneradorQR`, para que la librería no entre al núcleo (RT-02, PA-09). El ADR-002 y la [vista de desarrollo](../vistas/03-desarrollo.md) nombran `qrcode`, pero no comparan opciones ni dicen con qué se escribe el PNG.

## 2. Alternativas consideradas

Las tres se instalaron con Python 3.12 en un entorno temporal el 08/12/2026. Ninguna necesita red para generar la imagen.

| Opción | Qué instala | Ventajas | Desventajas |
|---|---|---|---|
| **A.** `qrcode[png]` | `qrcode` 8.2, `pypng` 0.20220715.0 y `colorama` | Es la librería que ya nombran los documentos y la regla de dependencia; todo en Python puro | Tres paquetes; la versión de `pypng` es de 2022 |
| **B.** `qrcode[pil]` | `qrcode` 8.2, `pillow` 13.0.0 y `colorama` | Misma librería, con la vía más usada para imágenes | `pillow` es una librería de imágenes completa y compilada, mucho más de lo que se necesita |
| **C.** `segno` | `segno` 1.6.6 | Un solo paquete, sin dependencias, escribe PNG por sí sola | Obliga a cambiar el nombre de la librería en la vista de desarrollo, la regla de dependencia y los comandos de verificación |

En A y C se comprobó que generan un PNG válido para un código de 16 caracteres. B no se probó generando imágenes.

## 3. Decisión propuesta

**Opción A: `qrcode[png]`**, con las versiones fijadas en `requirements.txt`. Cumple lo que CU-08 necesita, evita `pillow` y no cambia lo que ya dicen los documentos. Si se prefiere la menor cantidad de paquetes, la opción C también sirve.

## 4. Consecuencias

- La librería solo se importa en `adaptadores/salida/qr/`. Cambiarla después toca ese archivo y `requirements.txt`; `arranque.py` no cambia.
- `png`, el módulo de `pypng`, se agrega a la lista de importaciones prohibidas en el núcleo, junto a `qrcode`.
- La aleatoriedad del código de boleta **no** necesita librería: sale del módulo `secrets` de Python (PA-09, [plan de CU-08](../../specs/008-emitir-boletas/plan.md)).

## 5. Verificación

- CU08-E04: el texto leído de un PNG generado es el código de la boleta.
- La búsqueda de importaciones de la [vista de desarrollo](../vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) no encuentra `qrcode` ni `png` en `src/backend/nucleo/`.
