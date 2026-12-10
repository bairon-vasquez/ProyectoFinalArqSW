# Spec CU-02: Editar evento en borrador

Autor: Bairon Vásquez · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 09/12/2026 · Estado: aprobada en [#276](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/276) por Sergio Velásquez, 09/12/2026 · Iteración 2 · Issue #35

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md). Los escenarios tienen ID `CU02-Enn`.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-02, RN-01, RN-02), [vision.md](../../docs/vision.md) (S-08, S-13), [vista lógica](../../docs/vistas/01-logica.md), [ADR-006](../../docs/adr/ADR-006-persistencia.md), [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md) y las specs de [CU-01](../001-registrar-evento/spec.md), [CU-03](../003-publicar-evento/spec.md) y [CU-12](../012-acceso-administracion/spec.md).

```gherkin
# language: es
# Traza: CU-02, RN-01, RN-02, RN-11, RT-06, ADR-006, ADR-008
# Supuestos: S-08, S-13
Característica: CU-02 Editar evento en borrador
  Como organizador
  quiero editar un evento mientras está en borrador
  para corregirlo antes de publicarlo

  # Datos de los ejemplos: el evento "Concierto de gala" en borrador, el 20/06/2027 a las 19:00 en
  # "Auditorio", con las localidades "General" (aforo 100, precio 30000) y "Preferencial"
  # (aforo 40, precio 60000). Las solicitudes de administración llevan la clave, con la cabecera y
  # el error 401 de la spec de CU-12.

  Escenario: CU02-E01 Cambiar los datos del evento (flujo básico)
    Dado el evento de los datos de ejemplo
    Cuando el organizador cambia el nombre a "Gala de fin de año", la fecha al 21/06/2027, la hora a las 20:00 y el lugar a "Teatro"
    Entonces el evento queda con esos datos y sigue en borrador
    Y sus localidades no cambian

  Escenario: CU02-E02 Cambiar, agregar y quitar localidades (S-08)
    Dado el evento de los datos de ejemplo
    Cuando el organizador cambia "General" a aforo 150 y precio 35000, quita "Preferencial" y agrega "VIP" (aforo 20, precio 90000)
    Entonces el evento queda solo con "General" (150, 35000) y "VIP" (20, 90000)

  Esquema del escenario: CU02-E03 Datos inválidos (RN-01)
    Dado el evento de los datos de ejemplo
    Cuando el organizador intenta guardarlo <cambio>
    Entonces se rechaza con un error que dice qué falla
    Y el evento queda como estaba

    Ejemplos:
      | cambio                                       |
      | con el nombre vacío                          |
      | con el lugar vacío                           |
      | sin localidades                              |
      | con una localidad sin nombre                 |
      | con dos localidades llamadas "General"       |
      | con una localidad de aforo 0                 |
      | con una localidad de precio 0                |
      | con una fecha y hora de inicio que ya pasaron |

  Escenario: CU02-E04 Un evento publicado no se edita (RN-02)
    Dado el evento ya publicado
    Cuando el organizador intenta cambiar el aforo de "General" a 200
    Entonces se rechaza porque el evento no está en borrador
    Y el evento y sus localidades quedan como estaban

  Escenario: CU02-E05 Un evento cancelado no se edita
    Dado el evento cancelado
    Cuando el organizador intenta cambiarle el nombre
    Entonces se rechaza porque el evento no está en borrador

  Escenario: CU02-E06 Evento inexistente
    Dado un identificador de evento que no existe
    Cuando el organizador intenta editarlo
    Entonces se rechaza con un error de evento no encontrado
    Y no cambia nada

  Esquema del escenario: CU02-E07 Editar sin la clave de administración (ADR-008)
    Dado el evento de los datos de ejemplo
    Cuando se intenta editarlo <condición>
    Entonces la API responde 401
    Y el evento queda como estaba

    Ejemplos:
      | condición                |
      | sin la clave             |
      | con una clave incorrecta |

  Escenario: CU02-E08 Un borrador cuya fecha ya pasó se puede corregir
    Dado un borrador cuya fecha y hora de inicio ya pasaron
    Cuando el organizador le pone una fecha futura
    Entonces el cambio se guarda
    Y el evento se puede publicar

  Escenario: CU02-E09 Editar y publicar a la vez (RN-02, ADR-006)
    Dado el evento de los datos de ejemplo
    Cuando a la vez el organizador lo publica y otra solicitud le cambia el aforo de "General" a 200
    Entonces el evento queda publicado
    Y o el cambio entró antes de publicar, con aforo 200, o se rechazó y el aforo sigue en 100
    Y nunca cambian las localidades después de publicado

  Escenario: CU02-E10 El organizador edita desde la pantalla de administración (RT-06)
    Dado un organizador en la parte de administración, con la clave válida
    Cuando abre la lista de borradores y elige editar "Concierto de gala"
    Entonces la pantalla muestra un formulario con sus datos y localidades actuales
    Cuando cambia el nombre y guarda
    Entonces la pantalla muestra que se guardó, con el nombre nuevo
```

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Organizador de eventos |
| Precondición | Existe un evento en borrador y el organizador conoce la clave de administración |
| Entrada | El evento, todos sus datos como deben quedar y la clave |
| Resultado | El borrador queda con los datos nuevos |
| Dependencias | CU-01 (el borrador), CU-03 (la lista de borradores y la publicación) y CU-12 (la clave) |

## Cómo se prueba

- **Automática:** CU02-E01 a E09, contra la API.
- **En la interfaz:** CU02-E10.
- **CU03-E04** queda validado con CU02-E04.

## Cambios que esto exige en otros casos de uso

- **CU-03:** publicar debe bloquear la fila del evento, para que CU02-E09 se cumpla ([ADR-006](../../docs/adr/ADR-006-persistencia.md)). Hoy no lo hace (DT-09, issue #257).

## Fuera de alcance

- Editar un evento publicado o cancelado (RN-02).
- Eliminar un borrador.
- Guardar un historial de cambios.

## Decisiones

| ID | Tema | Decisión | Por qué |
|---|---|---|---|
| D-01 | Qué se edita | Nombre, fecha, hora, lugar y localidades (Bairon Vásquez, 09/12/2026) | S-08 permite editar el borrador y la vista lógica no pone límites |
| D-02 | Validaciones | Las mismas del registro (CU-01) | Un borrador editado debe cumplir lo mismo que uno nuevo |
| D-03 | Cómo se envían los cambios | El evento completo, como debe quedar; las localidades reemplazan a las anteriores | Un borrador no tiene reservas, así que reemplazarlas no afecta a nadie |
| D-04 | Elegir el evento | Desde la lista de borradores de CU-03 | Ya existe |
