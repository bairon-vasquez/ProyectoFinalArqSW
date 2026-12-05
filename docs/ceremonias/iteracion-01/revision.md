# Acta de revisión de la iteración 1

Registra: Bairon Vásquez (líder) · Equipo LasPalomas · Iteración 1, del 28/11 al 04/12/2026 (etiqueta v0.1) · Estado: **APROBADO**. la reunion se registra aca y se aprobo por el equipo.

Fuentes: la [planeación](planeacion.md), la [retrospectiva](retrospectiva.md), los `validacion.md` de [specs/](../../../specs/), el [guion de la demostración](../../demo.md), y `git log` de `main` y los issues de GitHub consultados el 04/12/2026, con `main` en `b0a5476`.

## 1. Datos de la reunión

- **Fecha:** 4/12/2026
- **Asistentes:** Sergio Velasquez Buitrago, Mariana Garcia Ramirez, Bairon Duvier Vasquez Ceballos
- **Versión revisada:** etiqueta v0.1, sobre `b0a5476`.

## 2. Qué se entregó

- **Base técnica:** raíz de composición y `.env`, puerto Reloj, persistencia en PostgreSQL, esqueleto de la API y de Angular, y script de datos de demostración.
- **CU-01, Registrar evento:** dominio, caso de uso, persistencia, API y formulario.
- **CU-03, Publicar evento:** dominio, caso de uso, persistencia, API y pantalla de borradores.
- **CU-05, Consultar cartelera:** completo, con su pantalla.
- **CU-06, Reservar boletas:** completo, con descuento por tipo de público y control del último cupo.
- **CU-07, Pagar reserva:** completo, con las dos pasarelas simuladas.
- **Verificación en cada pull request:** la regla de dependencia se revisa automáticamente.

Los cinco `tasks.md` no tienen casillas sin marcar.

## 3. Resultado de las validaciones

De 61 escenarios, 60 cumplen y 1 no está validado. Los cinco documentos siguen en estado "pendiente de revisión".

- [CU-01](../../../specs/001-registrar-evento/validacion.md): los 10 cumplen.
- [CU-03](../../../specs/003-publicar-evento/validacion.md): cumplen 9 de 10, contando la revalidación de CU03-E04. CU03-E06 no está validado porque depende de CU-04. Pasa a la siguiente iteracion.
- [CU-05](../../../specs/005-consultar-cartelera/validacion.md): los 9 cumplen.
- [CU-06](../../../specs/006-reservar-boletas/validacion.md): los 20 cumplen, incluida la concurrencia.
- [CU-07](../../../specs/007-pagar-reserva/validacion.md): los 12 cumplen con las dos pasarelas. En la revisión posterior se resolvieron dos hallazgos de arquitectura y se aceptó el tercero.

## 4. Objetivos de la planeación

- **Núcleo, evento, cartelera, reserva y pago con las dos pasarelas:** cumplido, con CU03-E06 sin validar.
- **ADR-001 aceptado:** cumplido.
- **Vistas y secuencias:** parcial. Faltan las vistas de procesos y física.
- **Demostración:** el [guion](../../demo.md) está escrito y probado. Su presentación en la revisión está por completar al cierre.
- **Retrospectiva:** escrita, en borrador y sin las horas reales.
- **Acta de planeación de la iteración 2:** escrita, en borrador.
- **Etiqueta v0.1:** cumplido.

## 5. Qué quedó abierto

- **CU-03 y su validación** (#25, #45): falta CU03-E06.
- **Configuración de adaptadores** (TEC-02, #19): la mensajería no tiene adaptador. Llega con CU-08.
- **Datos de demostración** (TEC-07, #24): no se carga un organizador. Depende de una decisión sobre el ADR-008.
- **Retrospectiva** (#99): faltan las horas reales.
- **Publicación simultánea:** varias solicitudes sobre el mismo borrador se responden como aceptadas (observación O-02 de CU-03).
- **Aforo fuera de rango:** el error 500 se corrigió, pero la validación de CU-01 no se ha repetido.

**Propuesta, por aprobar:** pasar estos asuntos a la iteración 2.

## 6. Comentarios de la revisión

Por completar al cierre.

## 7. Acuerdos

Propuestos, por aprobar en la reunión. Este borrador no registra acuerdos tomados.

1. Decidir si CU03-E06, #19 y #24 pasan a la iteración 2 y moverlos en el tablero. *Responsable: Equipo.*
2. Revisar los cinco `validacion.md`. *Responsable: el revisor que indica cada documento.*
3. Anotar las horas reales. *Responsable: cada integrante.*

## Puntos de esta acta por completar al cierre

1. Fecha, hora y asistentes de la reunión.
2. Presentación de la demostración y comentarios recibidos.
3. Acuerdos aprobados.
