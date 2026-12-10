# Spec CU-06: Reservar boletas

Autor: Sergio Velásquez · Revisa: Mariana García · Equipo LasPalomas · Fecha: 27/11/2026, formato de la plantilla el 04/12/2026 · Estado: aprobada en [#84](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/84) por Mariana García, 04/12/2026 · Iteración 1

Formato de [prompts/1-especificar.md](../../prompts/1-especificar.md) ([estandares.md](../../docs/equipo/estandares.md), sección 8). Los escenarios conservan sus ID `CU06-Enn`, que son los criterios de aceptación del issue de CU-06 y las filas de [validacion.md](validacion.md).

```gherkin
# language: es
# Traza: CU-06, RN-02, RN-03, RN-04, RN-05, RN-09, RN-11, EAC-03, EAC-04, EAC-06, PA-02, PA-05, ADR-005, ADR-006, ADR-007
# Supuestos: S-05 (validado con el docente), S-10, S-13, S-14
Característica: CU-06 Reservar boletas
  Como comprador (estudiante, egresado o público general), que se identifica con documento, correo y celular sin contraseña
  quiero reservar de 1 a 4 boletas de una localidad
  para apartar mi cupo durante 10 minutos con la tarifa que me corresponde, sin que se supere el aforo

  # Datos de los ejemplos: la localidad cuesta 10.000 COP salvo que se diga otro precio.
  # Los compradores de prueba y el SIA simulado los carga el script de datos de demostración (TEC-07).

  Escenario: CU06-E01 Reserva de público general (flujo básico)
    Dado una localidad de un evento publicado con cupo 10
    Y un comprador que el SIA marca como "ninguno"
    Cuando reserva 2 boletas
    Entonces se crea una reserva vigente de 2 boletas por 20.000 COP
    Y la reserva vence 10 minutos después de su creación
    Y el cupo de la localidad baja a 8

  Escenario: CU06-E02 Descuento de estudiante
    Dado un comprador que el SIA marca como estudiante, sin boletas en el evento
    Cuando reserva 3 boletas
    Entonces el monto es 25.000 COP: una boleta a 5.000 y dos a 10.000

  Escenario: CU06-E03 Descuento de egresado
    Dado un comprador que el SIA marca como egresado
    Cuando reserva 1 boleta
    Entonces el monto es 7.000 COP

  Escenario: CU06-E04 Estudiante y egresado
    Dado un comprador que el SIA marca como ambos
    Cuando reserva 2 boletas
    Entonces el monto es 15.000 COP, con el mayor descuento (50 %) en una boleta

  Escenario: CU06-E05 Un solo descuento por evento
    Dado un estudiante con una reserva vigente con descuento en el evento
    Cuando reserva 1 boleta más en otra localidad del mismo evento
    Entonces la nueva reserva va a precio completo

  Escenario: CU06-E06 SIA sin respuesta (EAC-06)
    Dado el SIA simulado configurado para no responder ante el documento del comprador
    Cuando el comprador reserva 1 boleta
    Entonces se crea la reserva a precio completo
    Y el comprador ve el aviso de que no se pudo verificar su tipo de público
    Y el 100 % de las reservas en esta situación se crean sin error

  Escenario: CU06-E07 Documento no encontrado en el SIA
    Dado un documento que no está en el archivo del SIA simulado
    Cuando el comprador reserva 1 boleta
    Entonces se crea la reserva a precio completo con el mismo aviso

  Escenario: CU06-E08 Cantidad fuera de rango
    Dado una localidad con cupo
    Cuando se piden 0 boletas y luego 5 boletas
    Entonces ambas solicitudes se rechazan por cantidad inválida
    Y no se crea ninguna reserva

  Escenario: CU06-E09 Máximo de 4 boletas por evento
    Dado un comprador con 3 boletas en el evento: 2 en una reserva vigente y 1 pagada
    Cuando pide 2 boletas más
    Entonces se rechaza por superar el máximo de 4 por evento
    Cuando pide 1 boleta
    Entonces se acepta

  Escenario: CU06-E10 El máximo suma todas las localidades
    Dado un comprador con una reserva vigente de 4 boletas en la localidad A
    Cuando pide 1 boleta en la localidad B del mismo evento
    Entonces se rechaza por superar el máximo de 4 por evento

  Escenario: CU06-E11 Una reserva vencida no cuenta (EAC-04)
    Dado un comprador con una reserva de 4 boletas
    Y el reloj controlable activo
    Cuando se adelanta el reloj 10 minutos y pide 4 boletas
    Entonces se acepta, porque la reserva anterior venció y no cuenta ni para el máximo ni para el cupo

  Escenario: CU06-E12 Cupo insuficiente
    Dado una localidad con cupo 2
    Cuando el comprador pide 3 boletas
    Entonces se rechaza por cupo agotado
    Y el cupo sigue en 2

  Escenario: CU06-E13 Último cupo con compras simultáneas (EAC-03)
    Dado una localidad con cupo 1
    Cuando llegan 10 solicitudes simultáneas de 1 boleta de compradores distintos, y la prueba se repite 5 veces
    Entonces en cada repetición se crea exactamente 1 reserva
    Y 9 solicitudes reciben cupo agotado
    Y el cupo nunca es negativo (0 sobreventas en el 100 % de las repeticiones)

  Escenario: CU06-E14 Mismo comprador, dos localidades a la vez
    Dado un comprador sin boletas en el evento
    Cuando llegan al mismo tiempo dos solicitudes suyas de 3 boletas, en dos localidades del evento
    Entonces se acepta una
    Y la otra se rechaza por superar el máximo de 4 por evento

  Escenario: CU06-E15 Evento no disponible
    Dado un evento en borrador y otro cancelado
    Cuando se intenta reservar en una localidad de cada uno
    Entonces ambas solicitudes se rechazan porque el evento no está disponible para reservas

  Escenario: CU06-E16 Cierre de la venta (EAC-04)
    Dado un evento publicado
    Y el reloj controlable activo
    Cuando se adelanta el reloj hasta la hora de inicio y se intenta reservar
    Entonces se rechaza por venta cerrada

  Escenario: CU06-E17 Vencimiento a los 10 minutos (EAC-04)
    Dado una reserva creada en t0
    Y el reloj controlable activo
    Cuando se consulta el cupo de la localidad en t0 + 9:59
    Entonces la reserva cuenta en el cupo
    Cuando se consulta el cupo de la localidad en t0 + 10:00
    Entonces la reserva ya no cuenta en el cupo

  Escenario: CU06-E18 Redondeo al peso
    Dado una localidad con precio 15.005 COP y un comprador egresado
    Cuando reserva 1 boleta
    Entonces el monto es 10.504 COP (15.005 × 0,7 = 10.503,5, redondeado al peso hacia arriba)

  Escenario: CU06-E19 Datos incompletos
    Dado un comprador que no escribe su correo o su celular
    Cuando envía la reserva
    Entonces se rechaza con un error de validación que indica el dato faltante

  Escenario: CU06-E20 Localidad inexistente
    Dado un identificador de localidad que no existe
    Cuando se intenta reservar
    Entonces se rechaza con un error de localidad no encontrada
```

## Reglas que aplica

| RN | Cómo se aplica |
|---|---|
| RN-02 | Se rechaza la reserva si el evento está en borrador o cancelado |
| RN-03 | El cupo (aforo − boletas pagadas − boletas en reservas vigentes) se calcula con la localidad bloqueada |
| RN-04 | Se suman las boletas del comprador en todas las localidades del evento; si con la nueva reserva pasa de 4, se rechaza |
| RN-05 | `vence_en` = hora de creación + 10 minutos, con la hora del Reloj; una reserva vencida no cuenta para el cupo ni para el máximo |
| RN-09 | Si el comprador es estudiante o egresado y no tiene una boleta con descuento en el evento, una boleta lleva descuento (50 % o 30 %); las demás pagan precio completo |
| RN-11 | Se rechaza la reserva si la venta del evento está cerrada según el Reloj |

**Monto:** `precio × (1 − descuento) + precio × (cantidad − 1)` con descuento; `precio × cantidad` sin descuento (público general, SIA sin respuesta, documento no encontrado o descuento ya usado en el evento). Redondeado al peso.

## Fuera de alcance

- Pagar la reserva: CU-07.
- Marcar las reservas vencidas con la tarea periódica: CU-09. Aquí solo se usa la vigencia calculada con la hora del Reloj al consultar (opción V1 del [ADR-007](../../docs/adr/ADR-007-reloj-como-puerto.md)).
- Consultar después el estado de la reserva: CU-11.
- Que el comprador modifique o anule su reserva, o verificar su correo o celular: el enunciado no lo pide.
- Diseño visual: no se evalúa.

## Decisiones tomadas en la revisión

| ID | Tema | Decisión |
|---|---|---|
| P-01 | Mismo documento con otro correo o celular (PA-05) | Se actualizan con los de la última reserva |
| P-02 | Aviso cuando el documento no está en el SIA | S-05 trata igual "no responde" y "no encuentra": tarifa general con aviso |
| P-03 | Regla de redondeo (S-13) | Medio peso hacia arriba (CU06-E18) |
| P-04 | Cómo simula el SIA la falta de respuesta | El archivo de `SIA_DATOS` puede marcar un documento como "sin respuesta"; así CU06-E06 se demuestra sin cambiar el `.env` |
| P-05 | Consulta al SIA en cada reserva | Se consulta en cada reserva; el tipo de público no se guarda entre reservas |
| P-06 | Límite de los 10 minutos | Una reserva creada en t0 está vencida en t0 + 10:00 (límite inclusivo, EAC-04) |
| P-07 | Evento ya iniciado | Desaparece de la cartelera (P-01 de CU-05); esta spec además rechaza la reserva (RN-11) si llega una solicitud directa a la API |

No quedan marcas `[NECESITA ACLARACIÓN]`.
