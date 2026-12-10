# Tareas: mejora visual del frontend

Estado: implementadas. [Spec](spec.md) · [Plan](plan.md). Una tarea por commit. Total estimado: 4,5 h.

Lo mínimo que vale la pena son las tres primeras (1,5 h).

- [x] T-MV-01 La raíz redirige a la cartelera (0,25 h)
      Archivos: src/frontend/src/app/app.routes.ts
      Escenarios: MV-E01
      Depende de: ninguna

- [x] T-MV-02 Agrega el encabezado con la navegación (0,25 h)
      Archivos: src/frontend/src/app/app.ts, src/frontend/src/index.html
      Escenarios: MV-E02
      Depende de: ninguna

- [x] T-MV-03 Agrega los estilos globales (1 h)
      Archivos: src/frontend/src/styles.css
      Escenarios: MV-E02, MV-E07, MV-E08, MV-E09
      Depende de: T-MV-02

- [x] T-MV-04 Agrega la navegación de la administración (0,25 h)
      Archivos: src/frontend/src/app/admin/acceso-administracion/ (plantilla y componente)
      Escenarios: MV-E03
      Depende de: T-MV-03

- [x] T-MV-05 Muestra cada evento de la cartelera como un bloque (0,5 h)
      Archivos: src/frontend/src/app/comprador/consultar-cartelera/consultar-cartelera.html
      Escenarios: MV-E04
      Depende de: T-MV-03

- [x] T-MV-06 Nombra el evento y la localidad al reservar, y destaca el número de reserva (0,75 h)
      Archivos: src/frontend/src/app/comprador/reservar-boletas/ (plantilla y componente)
      Escenarios: MV-E05, MV-E06
      Depende de: T-MV-03

- [x] T-MV-07 Distingue los resultados del pago (0,25 h)
      Archivos: src/frontend/src/app/comprador/pagar-reserva/pagar-reserva.html
      Escenarios: MV-E07
      Depende de: T-MV-03

- [x] T-MV-08 Distingue los estados al consultar una reserva (0,25 h)
      Archivos: src/frontend/src/app/comprador/consultar-estado-reserva/consultar-estado-reserva.html
      Escenarios: MV-E07
      Depende de: T-MV-03

- [x] T-MV-09 Valida la mejora visual (1 h)
      Archivos: docs/mejoras/mejora-visual-frontend/validacion.md
      Escenarios: MV-E01 a MV-E10
      Depende de: T-MV-01 a T-MV-08
