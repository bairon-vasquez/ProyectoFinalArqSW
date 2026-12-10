# language: es
# Traza: RT-06, OB-02, ADR-003
# Mejora sin caso de uso propio: el enunciado dice que el diseño visual no se evalúa.
# Por eso vive en docs/mejoras/ y no en specs/, que tiene una carpeta por caso de uso.
# Estado: implementada, pendiente de revisión.

Característica: Mejora visual del frontend
  Como comprador y como organizador
  quiero pantallas ordenadas, con navegación y mensajes claros
  para completar la compra y administrar los eventos sin escribir direcciones a mano.

  Escenario: MV-E01 La dirección raíz muestra la cartelera
    Dado el frontend en ejecución
    Cuando se abre "http://localhost:4200/"
    Entonces se muestra la cartelera

  Escenario: MV-E02 Navegación en todas las pantallas
    Dado cualquier pantalla del sistema
    Cuando se carga
    Entonces arriba hay enlaces a "Cartelera", "Consultar mi reserva" y "Administración"
    Y la sección actual se distingue de las demás

  Escenario: MV-E03 Navegación de la administración
    Dado el organizador en una pantalla de administración
    Cuando se carga
    Entonces ve enlaces a "Registrar evento", "Borradores" y "Publicados"

  Escenario: MV-E04 Cartelera legible
    Dado tres eventos publicados
    Cuando se abre la cartelera
    Entonces cada evento aparece en un bloque separado con nombre, fecha, lugar y localidades
    Y cada localidad muestra precio, cupo disponible y el botón "Reservar"

  Escenario: MV-E05 La reserva nombra el evento y la localidad
    Dado la localidad "General" del evento "Concierto de la orquesta universitaria"
    Cuando el comprador pulsa "Reservar" en ella
    Entonces la pantalla muestra "Concierto de la orquesta universitaria" y "General"
    Y no usa el número interno de la localidad como título

  Escenario: MV-E06 El comprador conserva el número de su reserva
    Dado una reserva recién creada
    Cuando se muestra su resumen
    Entonces el número de la reserva se ve destacado
    Y hay un texto que dice que sirve para consultarla en "Consultar mi reserva"

  Escenario: MV-E07 Los resultados se distinguen
    Dado una pantalla que muestra un resultado
    Cuando el pago queda aprobado, rechazado, pendiente o reembolsado
    Entonces cada caso tiene un recuadro distinto
    Y el texto del mensaje dice el resultado, sin depender solo del color

  Escenario: MV-E08 Se usa desde un celular
    Dado una ventana de 390 píxeles de ancho
    Cuando se recorre la compra completa
    Entonces ninguna pantalla necesita desplazamiento horizontal

  Escenario: MV-E09 Se usa con teclado
    Dado cualquier pantalla
    Cuando se recorre con la tecla Tab
    Entonces el elemento activo siempre se ve resaltado
    Y el texto tiene un contraste de al menos 4,5 a 1 con su fondo

  Escenario: MV-E10 El comportamiento no cambia
    Dado el guion de la demostración
    Cuando se ejecuta con las pantallas nuevas
    Entonces los textos de los mensajes, los nombres de los botones y las solicitudes que cambian datos son los mismos
    Y la única llamada nueva a la API es la consulta de la cartelera al abrir una reserva, para MV-E05
    Y no cambia ningún archivo de "src/backend"
    Y no se agrega ninguna dependencia en "package.json"
