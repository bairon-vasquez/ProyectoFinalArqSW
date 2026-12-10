# Tareas CU-08: Emitir y enviar boletas con QR

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Estado: aprobadas en [#251](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/251) por Mariana García, 08/12/2026 · Formato de [prompts/3-descomponer.md](../../prompts/3-descomponer.md)

**Numeración:** las tareas de CU-08 van de `T-08-02` en adelante, porque `T-08-01` es la verificación automática de la regla de dependencia (#79).

Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md). Cada tarea toca una sola clase o archivo, es un sub-issue de #29 de máximo 4 h y termina en un commit con su ID. Orden: de adentro hacia afuera. Estimaciones: propuesta del autor, que Mariana ajusta en la capacidad.

**Total:** 22 tareas, 9,25 h.

**Tareas que se integran en el mismo pull request**, porque por separado el backend no arranca:

- `T-08-04` y `T-08-11`: los métodos abstractos nuevos exigen su implementación.
- `T-08-07` y `T-08-19`: `ServicioPagarReserva` pide un argumento nuevo que entrega `arranque.py`.

## Núcleo: dominio

- [x] T-08-02 `Boleta`, `EstadoBoleta` y `generar_codigo()`
      Archivos: src/backend/nucleo/dominio/reserva.py
      Escenarios: CU08-E01, E08, E11
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-03 Excepciones `CodigoRepetido` y `EmisionFallida`
      Archivos: src/backend/nucleo/dominio/excepciones.py
      Escenarios: CU08-E08, E09
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Núcleo: puertos y aplicación

- [x] T-08-04 Métodos `agregar_boleta`, `listar_boletas` y `RepositorioCompradores.obtener`
      Archivos: src/backend/nucleo/puertos/salida/repositorios.py
      Escenarios: CU08-E01, E03, E08
      Depende de: T-08-02, T-08-03
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-05 Puerto de entrada `EmitirBoletas` con `emitir` y `enviar`
      Archivos: src/backend/nucleo/puertos/entrada/emitir_boletas.py
      Escenarios: CU08-E01, E03
      Depende de: T-08-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-06 `ServicioEmitirBoletas`: una boleta por cupo con hasta 3 intentos, y envío que nunca lanza
      Archivos: src/backend/nucleo/aplicacion/emitir_boletas.py
      Escenarios: CU08-E01 a E04, E08 a E11, E14
      Depende de: T-08-04, T-08-05
      Responsable: Bairon Vásquez · Estimación: 1,25 h
- [x] T-08-07 `ServicioPagarReserva` llama a `emitir` en la transacción 2 y a `enviar` después de confirmar
      Archivos: src/backend/nucleo/aplicacion/pagar_reserva.py
      Escenarios: CU08-E01, E05, E06, E07, E09, E10
      Depende de: T-08-05
      Responsable: Bairon Vásquez · Estimación: 0,5 h

## Adaptadores de salida: persistencia

- [x] T-08-08 Modelo de la boleta con `codigo` `UNIQUE`
      Archivos: src/backend/adaptadores/salida/persistencia/modelos.py
      Escenarios: CU08-E01, E08, E11
      Depende de: T-08-02
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-09 Migración `0004_boleta`
      Archivos: src/backend/adaptadores/salida/persistencia/migraciones/versiones/0004_boleta.py
      Escenarios: CU08-E01, E08
      Depende de: T-08-08
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-10 Mapeo entre `Boleta` y su modelo
      Archivos: src/backend/adaptadores/salida/persistencia/mapeadores.py
      Escenarios: CU08-E01
      Depende de: T-08-08
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-11 Repositorios: guardar la boleta en un punto de guardado, listarlas y leer al comprador
      Archivos: src/backend/adaptadores/salida/persistencia/repositorios_sql.py
      Escenarios: CU08-E01, E02, E03, E08, E09
      Depende de: T-08-04, T-08-09, T-08-10
      Responsable: Bairon Vásquez · Estimación: 0,75 h

## Dependencias y configuración del repositorio

- [x] T-08-12 Agregar `qrcode[png]` y `pypng` con versión fija (ADR-009)
      Archivos: requirements.txt
      Escenarios: CU08-E04
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-13 Prohibir `png` en el núcleo (D1, en Ruff e import-linter)
      Archivos: pyproject.toml
      Escenarios: CU08-E04
      Depende de: T-08-12
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-14 No versionar la carpeta `notificaciones/`
      Archivos: .gitignore
      Escenarios: CU08-E12
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Adaptadores de salida: mensajería y QR

- [x] T-08-15 `MensajeriaConsola`
      Archivos: src/backend/adaptadores/salida/mensajeria/mensajeria_consola.py
      Escenarios: CU08-E03, E12
      Depende de: ninguna
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-16 `MensajeriaArchivo`: registro y PNG adjuntos
      Archivos: src/backend/adaptadores/salida/mensajeria/mensajeria_archivo.py
      Escenarios: CU08-E03, E04, E12
      Depende de: T-08-14
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-08-17 `GeneradorQRImagen`
      Archivos: src/backend/adaptadores/salida/qr/generador_qr_imagen.py
      Escenarios: CU08-E04, E14
      Depende de: T-08-12
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Composición y API

- [x] T-08-18 **Cierra TEC-02 (#19):** conectar los adaptadores de mensajería (registro `MENSAJERIAS`) y de QR
      Archivos: src/backend/arranque.py
      Escenarios: CU08-E12, E13
      Depende de: T-08-15, T-08-16, T-08-17
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-08-19 Armar `ServicioEmitirBoletas` con la misma unidad de trabajo del pago
      Archivos: src/backend/arranque.py
      Escenarios: CU08-E01, E03, E09, E10
      Depende de: T-08-06, T-08-07, T-08-11, T-08-18
      Responsable: Bairon Vásquez · Estimación: 0,5 h
- [x] T-08-20 `EmisionFallida` responde 500 con su mensaje
      Archivos: src/backend/adaptadores/entrada/api/errores.py
      Escenarios: CU08-E09
      Depende de: T-08-03
      Responsable: Bairon Vásquez · Estimación: 0,25 h

## Documentos y validación

- [x] T-08-21 Cerrar la DT-06
      Archivos: docs/arquitectura.md
      Escenarios: CU08-E01
      Depende de: T-08-19
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-22 Actualizar la P-01 de CU-07: el pago aprobado ya emite boletas
      Archivos: specs/007-pagar-reserva/spec.md
      Escenarios: CU08-E01
      Depende de: T-08-19
      Responsable: Bairon Vásquez · Estimación: 0,25 h
- [x] T-08-23 Validación de CU-08
      Archivos: specs/008-emitir-boletas/validacion.md
      Escenarios: CU08-E01 a E14
      Depende de: T-08-02 a T-08-22
      Responsable: Bairon Vásquez · Estimación: 1,5 h
