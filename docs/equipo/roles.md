# Roles del equipo LasPalomas (modelo TSPi)

**Integrantes:** Bairon Vásquez, Sergio Velásquez y Mariana García

## 1. Asignación actual

- **Líder de equipo:** Bairon Vásquez.
- **Gerente de soporte:** Bairon Vásquez.
- **Gerente de desarrollo:** Sergio Velásquez.
- **Gerente de planeación:** Mariana García.
- **Gerente de calidad y proceso:** Mariana García.

No hay rotaciones previstas.

## 2. Justificación de la doble asignación

El enunciado piensa en equipos de 5, con un rol por persona. Si el equipo es más pequeño, alguien suma el rol de soporte, y eso debe quedar escrito aquí. Somos 3 para 5 roles, así que hay **dos dobles**:

- **Bairon:** líder y soporte. Es la doble que prevé el enunciado.
- **Mariana:** planeación y calidad.

**Sergio** queda solo como gerente de desarrollo. Así quien cuida la arquitectura no acumula otros roles, y sus planes y documentos los revisa otra persona (sección 4).

La doble de Mariana va más allá de lo que dice el enunciado, así que falta que el docente la confirme. La fecha de confirmación se anotará aquí.

## 3. Responsabilidades por rol y evidencia en el repositorio

Son las que fija el enunciado.

### Líder de equipo (Bairon)
- **Hace:** convoca las ceremonias y habla con el docente.
- **Evidencia:** actas de planeación y revisión en `docs/ceremonias/iteracion-01/` y `iteracion-02/`.

### Gerente de desarrollo (Sergio)
- **Hace:** cuida visión, drivers, ADR, vistas y arquitectura, y aprueba cada `plan.md` frente a la arquitectura.
- **Evidencia:** esos documentos y la aprobación de los `plan.md` en los pull requests.

### Gerente de planeación (Mariana)
- **Hace:** administra el tablero, la capacidad y la selección de ítems, y compara lo planeado con lo real en cada revisión.
- **Evidencia:** el tablero de GitHub Projects al día y la comparación en las actas de revisión.

### Gerente de calidad y proceso (Mariana)
- **Hace:** mantiene la lista de verificación, vigila la regla de dependencia en cada pull request, revisa los `validacion.md` y modera las retrospectivas.
- **Evidencia:** la [lista de verificación](checklist-revision.md), las revisiones de pull requests y de `validacion.md`, y las actas de retrospectiva.

### Gerente de soporte (Bairon)
- **Hace:** administra el repositorio, las ramas y los permisos, y mantiene el README, la configuración de adaptadores y el script de datos de demostración.
- **Evidencia:** `README.md`, ramas y permisos, el archivo `.env` de ejemplo y el script.

## 4. Revisión cruzada

- **`plan.md`:** Sergio los aprueba todos frente a la arquitectura.
- **Lo de Sergio** (`spec.md`, `plan.md`, `tasks.md` y `validacion.md`): lo revisa Mariana.
- **Lo de Mariana:** Sergio revisa `spec.md` y `validacion.md`, y Bairon revisa `tasks.md`.
- **Lo de Bairon** (`spec.md`, `tasks.md` y `validacion.md`): lo revisa Sergio. Mariana revisa además los `validacion.md`, por su rol de calidad.

Nadie aprueba su propio `plan.md`. Todo cambio entra por pull request y lo revisa alguien distinto del autor ([normas](normas.md)).

## 5. Áreas de desarrollo

- **Bairon:** frontend Angular y adaptadores de pasarela, mensajería, SIA y reloj.
- **Sergio:** núcleo (dominio, aplicación y puertos) y reglas de tiempo.
- **Mariana:** persistencia en PostgreSQL y API de administración y del comprador.

## 6. Historial de rotaciones

Todavía no hay rotaciones. Cada una se anota con fecha, rol, quién lo deja, quién lo toma y el motivo.
