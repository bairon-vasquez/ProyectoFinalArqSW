# Informe de pendientes

Equipo LasPalomas · Revisado el 04/12/2026 sobre `main` en `1bf3b9e`, con los issues y pull requests de GitHub.

## 1. Qué falló

- **Los prompts solo cubrían la iteración 1.** Salieron de los `tasks.md`, de la base técnica y de los entregables. CU-02, CU-04 y CU-08 a CU-12 no tienen spec, plan ni tareas, así que no había nada de dónde sacar sus prompts. Las [5 tareas de los casos de uso hechos](../../specs/) están integradas.
- **Varios issues quedaron abiertos a propósito.** Sus PR dicen `Refs` y no `Closes`: #45 (CU03-E04 no cumplía), #70 (falta revisar la validación de CU-07), #94 (el script duplicaba eventos) y #97 (faltan datos de la reunión).
- **Los issues padre no se cierran solos.** TEC-01 a TEC-08 y CU-01 a CU-07 siguen abiertos aunque sus sub-issues estén cerrados.
- **Una conversión de formato no se hizo.** CU-01 y CU-03 siguen sin el formato de la plantilla que pide la sección 8 de los [estándares](estandares.md). CU-05, CU-06 y CU-07 sí lo tienen.
- **La carga nunca cupo.** 40,25 h en la iteración 1 y 36 h en la 2, contra 9,6 h de capacidad.

## 2. Corregido en la rama `fix/cierre-iteracion-1`

Entra por pull request. Pasan Ruff, mypy e import-linter, y se probó contra un PostgreSQL temporal.

- CU03-E04: el dominio ya rechaza agregar, cambiar o quitar localidades de un evento publicado. Es núcleo: lo debe revisar Sergio. La [vista lógica](../vistas/01-logica.md) quedó actualizada.
- Error 500 con números fuera de rango (CU-01 O-01 y CU-03 O-03): ahora responde 422.
- CU-07 H-01: la consola muestra `Pasarela activa: …`.
- CU-07 H-02: las pasarelas se registran en un solo diccionario (falta además la importación).
- `opentelemetry-api` fijado en `requirements.txt`.
- `cargar_datos.py` ya no duplica eventos y deja uno en borrador (criterios de #94).
- T-01-01 y T-03-01 marcadas en sus `tasks.md`.
- README y guion de la demo al día.

## 3. Lo que falta y Claude no puede cerrar solo

### Necesita una decisión del equipo

- **Organizador en los datos de demostración** (TEC-07, #24). Resuelto en el ADR-008: no hay organizador que cargar; el acceso es una clave única en el `.env`.
- **CU-08 cambia la transacción del pago** (DT-06): Sergio ajusta el ADR-006. Si se usa la librería `qrcode`, el plan lo confirma contra los ADR.
- **Publicaciones simultáneas** (CU-03 O-02): bloquear el evento cambia el orden de bloqueos del ADR-006.
- **Qué se recorta.** Propuesta: construir CU-08, CU-09 y CU-10, luego CU-04; registrar CU-12, CU-11 y CU-02 como deuda en DT-05. El organizador de TEC-07 ya no queda pendiente (ADR-008), pero sin CU-12 la administración queda sin proteger (DP-06).

### Necesita a una persona

- Revisar los cinco `validacion.md` (todos "pendiente de revisión").
- Mariana: repetir CU03-E04 y cerrar #45; revalidar H-01 a H-03 de CU-07 y cerrar #70 con Bairon. CU03-E06 sigue sin poder validarse hasta CU-04.
- Cada autor: completar "la persona corrigió" en USO_IA (21 líneas vacías y 16 PR sin línea) y anotar horas reales (#99).
- Bairon: fecha, asistentes y horas en el [acta de la iteración 2](../ceremonias/iteracion-02/planeacion.md) (#97) y fecha en la de la iteración 1.
- Mariana: firmar las [normas](normas.md). Confirmar con el docente la doble asignación de [roles](roles.md).
- Falta el acta de revisión de la iteración 1, si no quedó en otro archivo: en la carpeta solo están planeación y retrospectiva.

### Lo puede hacer Claude cuando se autorice

- Etiqueta `v0.1`, después de integrar el PR de esa rama.
- Crear como issues con etiqueta `Mejora` las acciones de la [retrospectiva](../ceremonias/iteracion-01/retrospectiva.md). Hoy no existen y el enunciado las pide.
- Cerrar TEC-01 a TEC-06, TEC-08 y los casos de uso ya validados y revisados.
- Redactar las vistas de procesos y física (faltan en `docs/vistas/`), para que las revise Sergio.
- Convertir CU-01 y CU-03 al formato de la plantilla, si Mariana está de acuerdo (cambia tareas y sub-issues).

## 4. Lo que falta construir

En orden de dependencias. Ninguno tiene carpeta en `specs/`.

1. CU-08 Emitir y enviar boletas con QR (Bairon, #29). Incluye los adaptadores de mensajería y de QR, que hoy no existen: sin ellos no se demuestra el cambio de mensajería que pide el enunciado.
2. CU-09 Vencer reservas (Sergio, #30).
3. CU-10 Confirmación de la pasarela (Sergio, #31). Depende de CU-08 y CU-09.
4. CU-04 Cancelar evento (Mariana, #32). Depende de CU-08 y CU-10.
5. CU-12 Acceso del organizador (Mariana, #33), con la clave única del ADR-008.
6. CU-11 Estado de la reserva (Bairon, #34).
7. CU-02 Editar borrador (Mariana, #35). Puede usar los métodos de localidades que se agregaron al dominio.

Además: las secuencias de los primarios CU-04, CU-08, CU-09 y CU-10, la [arquitectura](../arquitectura.md) al día y la etiqueta `v1.0` un día antes de la sustentación.

## 5. Prompts para lo que falta

Una sesión nueva por fase. Cambie el número y el nombre: `008-emitir-boletas` (Bairon), `009-vencer-reservas` y `010-procesar-confirmacion` (Sergio), `004-cancelar-evento` y `012-acceso-administracion` (Mariana), `011-consultar-estado` (Bairon).

Fase 1, especificar:

```text
Haz pull de main y crea la rama docs/spec-CU-08.
Lee AGENTS.md y docs/arquitectura.md y resume en tres líneas las reglas que vas a respetar.
Ejecuta prompts/1-especificar.md para specs/008-emitir-boletas/ y detente al terminar.
No inventes requisitos: deja las dudas como [NECESITA ACLARACIÓN].
```

Fase 2, planear (después de resolver las dudas): la misma entrada, con `prompts/2-planear.md`. Si pide una decisión que no existe, primero se escribe el ADR.

Fase 3, descomponer: con `prompts/3-descomponer.md`, y agregando:

```text
Pon Responsable y Estimación en cada tarea, ninguna de más de 4 h.
Al final, lista los sub-issues que hay que crear en el tablero. No los crees sin mi confirmación.
```

Fase 4, implementar (una sesión por tarea):

```text
Haz pull de main y crea la rama feature/T-08-01-descripcion.
Lee AGENTS.md, docs/arquitectura.md y la spec, el plan y las tareas de specs/008-emitir-boletas/.
Antes de escribir código comprueba en main que lo que dice "Depende de" ya está integrado; si no, detente.
Ejecuta prompts/4-implementar.md para la tarea T-08-01 y detente.
```

Ojo: `T-08-01` ya se usó para la verificación de la regla de dependencia (#79). Antes de descomponer CU-08, el equipo debe decidir cómo evitar el ID repetido.

Fase 5, validar: con `prompts/5-validar.md`. En el PR use `Closes #` solo si todos los escenarios cumplen; si no, `Refs #` y anote qué falta.

## 6. Control para que no vuelva a faltar nada

Antes de dar por cubierta una iteración, compare el catálogo de los [drivers](../drivers.md) con las carpetas de `specs/` y con `gh issue list --state open`. Todo caso de uso seleccionado debe tener sus cuatro archivos o estar en DT-05.
