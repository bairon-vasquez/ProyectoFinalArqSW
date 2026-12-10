# Spec CU-12: Acceder a la parte de administración

Autora: Mariana García · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobada en [#194](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/194) por Bairon Vásquez, 08/12/2026 · Iteración 2 · Issue #33

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios tienen ID `CU12-Enn`. Ningún EAC de `drivers.md` traza a CU-12.

Fuentes: [drivers.md](../../docs/drivers.md) (CU-12, PA-08), [vision.md](../../docs/vision.md) (S-03), [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md) (secciones 5 a 7) y [priorizacion.md](../../docs/priorizacion.md) (DP-06).

```gherkin
# language: es
# Traza: CU-12, PA-08, RN-04, RT-02, RT-05, RT-11, ADR-003, ADR-008
# Supuestos: S-03, S-10
Característica: CU-12 Acceder a la parte de administración
  Como organizador
  quiero acceder a la parte de administración con la clave de administración
  para que no cualquiera pueda publicar o cancelar eventos

  # Datos de los ejemplos: el backend arrancó con CLAVE_ADMINISTRACION="clave-de-prueba-123" en el .env.
  # Es un valor de ejemplo, no una clave real. La clave viaja en la cabecera X-Clave-Administracion (D-04).
  # No hay cuentas, inicio de sesión ni entidad Organizador: el organizador es quien conoce la clave.

  Escenario: CU12-E01 Operación de administración con la clave válida (flujo básico)
    Dado un organizador que conoce la clave
    Cuando registra el evento "Concierto de gala" (15/12/2026, 19:00, "Auditorio Principal", localidad "General" con aforo 100 y precio 30000) enviando "clave-de-prueba-123" en la cabecera X-Clave-Administracion
    Entonces la API responde 201 con el evento en borrador, como en CU-01

  Esquema del escenario: CU12-E02 Solicitud sin la clave
    Dado el evento 1 en borrador
    Cuando se envía "<solicitud>" con datos válidos y sin la cabecera de la clave
    Entonces la API responde 401 con codigo "AccesoNoAutorizado" y mensaje "La clave de administración falta o no es correcta."
    Y no se crea ni cambia ningún evento
    Y la respuesta no muestra datos de eventos ni la clave

    Ejemplos:
      | solicitud                    |
      | POST /eventos                |
      | GET /eventos?estado=borrador |
      | POST /eventos/1/publicacion  |

  Esquema del escenario: CU12-E03 Solicitud con una clave que no coincide
    Dado el evento 1 en borrador
    Cuando se intenta publicarlo enviando "<clave>" en la cabecera
    Entonces la API responde 401 con el mismo codigo y mensaje que en CU12-E02
    Y el evento sigue en borrador

    Ejemplos:
      | clave                |
      | otra-clave           |
      | Xlave-de-prueba-123  |
      | clave-de-prueba-12X  |
      | clave-de-prueba      |
      | clave-de-prueba-1234 |

  Escenario: CU12-E04 La comparación de la clave es en tiempo constante
    Dado la verificación de la clave de administración
    Cuando se revisa cómo compara la clave recibida con la configurada
    Entonces usa una comparación en tiempo constante, que no termina antes por el primer carácter distinto

  Escenario: CU12-E05 Una ruta nueva de administración nace protegida
    Dado una ruta de prueba agregada a la parte de administración sin ninguna verificación propia
    Cuando se llama sin la clave
    Entonces la API responde 401
    Cuando se llama con la clave válida
    Entonces la ruta responde

  Escenario: CU12-E06 El comprador no necesita la clave
    Dado un evento publicado y un comprador sin la clave
    Cuando consulta la cartelera, reserva 1 boleta y paga la reserva
    Entonces ninguna de las tres solicitudes responde 401

  Escenario: CU12-E07 Cambiar la clave
    Dado el sistema funcionando con "clave-de-prueba-123"
    Cuando se cambia la clave en el .env por "clave-nueva-456789" y se reinicia el backend, sin editar código
    Entonces una solicitud de administración con "clave-de-prueba-123" recibe 401
    Y una solicitud con "clave-nueva-456789" se atiende

  Escenario: CU12-E08 El organizador usa la clave en las pantallas de administración
    Dado un organizador en la parte de administración de la interfaz web
    Cuando escribe la clave válida
    Entonces puede registrar un evento, ver los borradores y publicar uno
    Y la clave viaja en la cabecera de cada una de esas solicitudes
    Cuando recarga la página o pasa a otra pantalla de administración en la misma pestaña
    Entonces no tiene que escribirla otra vez
    Cuando elige "Olvidar clave", o cierra la pestaña y abre otra
    Entonces la pantalla vuelve a pedirla

  Escenario: CU12-E09 El organizador escribe una clave incorrecta
    Dado un organizador en la parte de administración de la interfaz web
    Cuando escribe "otra-clave" e intenta registrar un evento válido
    Entonces la pantalla muestra "La clave de administración falta o no es correcta."
    Y no se crea el evento
    Y la pantalla olvida la clave y la vuelve a pedir, sin borrar los datos del evento ya escritos

  Escenario: CU12-E10 Ninguna clave real queda en el repositorio
    Dado el repositorio con CU-12 integrado
    Cuando se revisan el .env.example y el README
    Entonces el .env.example incluye la variable de la clave sin un valor real
    Y el README explica cómo definir la clave y entrar a la administración, sin publicar ninguna clave real

  Esquema del escenario: CU12-E11 El backend no arranca sin una clave válida
    Dado un .env con <caso>
    Cuando se intenta arrancar el backend
    Entonces no arranca
    Y el error nombra CLAVE_ADMINISTRACION y dice qué se exige, sin mostrar el valor recibido

    Ejemplos:
      | caso                                                  |
      | la variable CLAVE_ADMINISTRACION ausente              |
      | la variable vacía                                     |
      | una clave de 15 caracteres                            |
      | una clave de 16 caracteres o más con un espacio       |
      | una clave de 16 caracteres o más con una tilde o "ñ"  |
      | el marcador sin reemplazar del .env.example           |
```

## Actores y precondiciones

| Elemento | Valor |
|---|---|
| Actor | Organizador de eventos |
| Precondición | La clave de administración está definida en el `.env` y el backend arrancó con ella |
| Entrada | La clave, escrita en la pantalla de `admin/` y enviada en una cabecera |
| Resultado | Las operaciones de administración solo se atienden con la clave válida; sin ella, 401 |
| Dependencias | CU-01 (integrado). Protege también la publicación (CU-03) y las rutas de administración que se agreguen después (CU-04) |

## Cómo se prueba

- **Automática:** CU12-E01 a E03, E05, E06, E07 y E11 contra la API.
- **Por revisión de código:** CU12-E04. El tiempo constante no se comprueba cronometrando solicitudes.
- **En la interfaz:** CU12-E08 y E09.
- **Por revisión de archivos:** CU12-E10.
- **Regla de dependencia:** los comandos de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) siguen sin resultados (RT-02).

## Fuera de alcance

- Cuentas, usuarios, inicio de sesión, tokens o sesión (alternativas A2 y A3, descartadas en el ADR-008).
- Varios organizadores con permisos distintos y saber quién hizo cada operación (S-03).
- Identificar al comprador con credenciales (RN-04, S-10).
- Las rutas que no son de administración, incluidas las de demostración.
- Cancelar eventos: CU-04.
- Cargar un organizador con el script de datos (S-03).
- Diseño visual: no se evalúa.

## Decisiones propuestas

Resuelven las dudas de la primera versión. Quedan sujetas a la revisión del pull request.

| ID | Tema | Decisión | Por qué |
|---|---|---|---|
| D-01 | Nombre de la variable | `CLAVE_ADMINISTRACION` | En español y con el término del ADR-008 |
| D-02 | Obligatoriedad | Obligatoria: es la séptima variable y sin ella el backend no arranca | Igual que las otras seis. Una clave opcional podría dejar la administración abierta sin que nadie lo note |
| D-03 | Valores válidos | Mínimo 16 caracteres ASCII visibles, sin espacios. El `.env.example` trae un marcador más corto, que no arranca | Evita claves triviales o la del ejemplo. Una cabecera HTTP no transporta bien tildes ni `ñ` |
| D-04 | Cabecera | `X-Clave-Administracion` | Una cabecera propia no se confunde con los esquemas de `Authorization` (Basic y token, descartados en el ADR-008) |
| D-05 | Respuesta 401 | `AccesoNoAutorizado`, igual si la clave falta o no coincide | Mismo formato de los demás errores, sin dar pistas |
| D-06 | Clave en la pantalla | Se guarda en el navegador solo mientras dure la pestaña, con la acción "Olvidar clave" | No obliga a escribirla en cada pantalla y no queda guardada al cerrar. No es una sesión en el backend |
| D-07 | Tras un rechazo | Muestra el mensaje, olvida la clave y la vuelve a pedir | Permite corregirla sin perder lo escrito |

## Efectos al implementar

- Cada integrante debe agregar `CLAVE_ADMINISTRACION` a su `.env`; sin ella el backend deja de arrancar.
- El `.env.example`, el README y la sección 6 de [arquitectura.md](../../docs/arquitectura.md) pasan de seis a siete variables.
- Las pruebas y los pasos de validación que llaman a las rutas de administración deben enviar la cabecera.
