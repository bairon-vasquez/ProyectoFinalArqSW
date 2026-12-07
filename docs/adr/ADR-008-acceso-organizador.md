# ADR-008: Acceso del organizador a la administración

| Campo | Valor |
|---|---|
| Estado | Aceptado |
| Autor | Sergio Velásquez |
| Fecha | 06/12/2026 |
| Aprobación de arquitectura | Sergio Velásquez (gerente de desarrollo) (la revisión de Sergio se registra en el pull request que incorpora este ADR) |
| Relacionados | [ADR-001](ADR-001-estilo-arquitectonico.md) (estilo hexagonal), [ADR-002](ADR-002-backend.md) (backend), [ADR-003](ADR-003-frontend.md) (frontend; delegó aquí la autenticación del organizador), [ADR-005](ADR-005-integracion-pasarelas-mensajeria.md) (configuración por `.env`), [vision.md](../vision.md) (S-03), [drivers.md](../drivers.md) (PA-08, CU-12), [priorizacion.md](../priorizacion.md) (DP-06) |

## 1. Contexto

Hoy cualquiera que conozca la dirección de la API puede registrar y publicar eventos: las rutas de [`rutas_admin.py`](../../src/backend/adaptadores/entrada/api/rutas_admin.py) no piden ninguna credencial. Con CU-04 (cancelar) también podría anular reservas y disparar reembolsos. El [drivers.md](../drivers.md) lo recoge como **PA-08**: "algo mínimo para proteger la administración; sin eso cualquiera publica o cancela".

Lo que ya estaba fijado:

- **S-03 (antes de este ADR):** "hay al menos un organizador, cargado por el script. El mecanismo de acceso se decide en un ADR". La visión excluye "varios organizadores con permisos distintos": hay un solo rol, sin permisos por persona.
- **CU-12** (acceder a la parte de administración) está en prioridad C, "si sobra tiempo", con 4 h estimadas y dependencia de CU-01. **DP-06** dice que, si no se construye, se registra como deuda técnica.
- La [vista de desarrollo](../vistas/03-desarrollo.md) ya reserva `ServicioAccederAdministracion` y la ruta `rutas_admin.py` para CU-12, pero **no define** una entidad `Organizador`, un repositorio ni un puerto de credenciales.
- El comprador no tiene credenciales (RN-04, S-10). Este ADR solo trata la administración.
- El [ADR-003](ADR-003-frontend.md) fijó que el frontend no contiene reglas de negocio: la verificación vive en el backend.

Fuerzas que tensionan la decisión:

- **Mínimo suficiente.** El enunciado no pide autenticación y el diseño visual no se evalúa (RT-06). Cada pieza extra compite por horas con casos de uso de prioridad A y B.
- **La regla de dependencia** (RT-02). Una credencial no puede traer `fastapi`, `sqlalchemy` ni una librería de hash al núcleo.
- **Los secretos no se versionan.** El `.env` no va al repositorio; el script de datos sí, así que no puede contener una clave real.
- **Cambiar de mecanismo después** debería tocar adaptadores, no los casos de uso de CU-01 a CU-04.

## 2. Drivers relacionados

| ID | Por qué pesa |
|---|---|
| PA-08, S-03 | Proteger la administración |
| CU-12, DP-06 | Prioridad "si sobra tiempo": el costo debe ser pequeño |
| RT-02, RT-03 | El núcleo no importa adaptadores, FastAPI ni librerías de proveedores |
| RT-05 | La configuración sale del `.env` por la raíz de composición |
| RT-11 | El README debe dejar la administración lista para la demostración |
| RT-08, R-02 | Código escrito por un agente: la protección no puede depender de que cada ruta "se acuerde" de declararla |

## 3. Alternativas consideradas

### A0. No proteger y registrar la deuda

Las rutas de administración quedan abiertas y se anota como deuda técnica (DP-06). Es lo que ocurre hoy.

### A1. Clave de administración única en el `.env`

Una variable nueva con un secreto compartido. Las rutas de `rutas_admin.py` exigen una cabecera con esa clave y la comparan en tiempo constante. No hay inicio de sesión, ni tabla, ni organizador como entidad.

### A2. Usuario y clave guardados en la base, con credencial en cada solicitud

El organizador es una fila con usuario y clave con hash, cargada por el script. El frontend manda usuario y clave (autenticación HTTP Basic) en cada solicitud a `admin/`; el backend los verifica contra la base. Sin sesión ni token.

### A3. Usuario y clave en la base, con inicio de sesión y token firmado

Igual que A2 en el almacenamiento, pero con una ruta de inicio de sesión que devuelve un token firmado de vida corta; las demás rutas exigen ese token.

## 4. Comparación

Escala: **+** favorece el driver; **0** lo permite con trabajo adicional; **−** va en contra. Valoración del equipo para este proyecto, no una medición.

| Driver | A0. No proteger | A1. Clave en `.env` | A2. Usuario y clave en cada solicitud | A3. Inicio de sesión y token |
|---|---|---|---|---|
| PA-08: protege la administración | **−** No protege | **+** Protege las rutas | **+** Protege las rutas | **+** Protege las rutas |
| CU-12 / DP-06: costo pequeño | **+** Sin trabajo; queda como deuda | **+** Una variable, una cabecera y una dependencia en el router | **0** Tabla, migración, hash, repositorio y pantalla de acceso | **−** Todo lo de A2 más la firma y el vencimiento del token y la ruta de inicio de sesión |
| RT-02: el núcleo sin librerías externas | **+** Nada cambia | **+** Todo en el adaptador de entrada | **0** Requiere puertos para el hash o dejar la regla fuera del núcleo | **0** Igual que A2, más la firma de tokens |
| Los secretos no se versionan | **+** No hay secretos | **0** El `.env` ya lo cubre; una sola clave para todos | **0** Se guarda con hash; el script no puede contener la clave real | **0** Igual que A2, más la clave de firma en el `.env` |
| RT-11: script y README para la demostración | **+** Sin pasos nuevos | **+** Un paso: definir la clave | **0** El script carga al organizador y el README dice con qué clave entrar | **0** Igual que A2 |
| Exposición de la clave | **+** No existe | **−** Una sola para todo el equipo; si se filtra, se cambia en el `.env` y se reinicia | **−** Viaja en cada solicitud | **+** Solo viaja al iniciar sesión |
| Cambiar de mecanismo después | **+** Nada que migrar | **0** El router ya tiene el punto de enganche | **0** Pasar a A3 conserva tabla y hash | **+** Es el destino de A1 y A2 |

## 5. Decisión

Se adopta **A1: una clave de administración única en el `.env`**, verificada en el adaptador de entrada.

- **Cómo funciona.** El backend lee la clave del `.env` en `arranque.py` y la pasa al adaptador de entrada. Las rutas de administración reciben la clave en una cabecera; si falta o no coincide, la API responde 401. La comparación es en tiempo constante.
- **Dónde se protege.** La verificación se aplica **al router completo** de administración (una dependencia de FastAPI), de modo que una ruta nueva nazca protegida y no dependa de que cada una la declare (R-02).
- **Cómo se modela el organizador.** **No hay entidad `Organizador` ni tabla.** El organizador es quien conoce la clave. Por eso no hay organizador que cargar con el script de datos.
- **Qué cambia en S-03.** S-03 de [vision.md](../vision.md) se ajusta para decir esto mismo. **Ese ajuste da por cumplida la parte del organizador de TEC-07 (#24):** no hay organizador que cargar en `cargar_datos.py`.
- **Qué no cambia.** El núcleo, la persistencia, el orden de bloqueos del [ADR-006](ADR-006-persistencia.md) y el modelo del comprador. La visión sigue excluyendo varios organizadores con permisos distintos.

### Alternativas descartadas

| Alternativa | Motivo |
|---|---|
| **A0. No proteger** | Deja `POST /eventos` y la publicación abiertas en la demostración y no responde a PA-08. |
| **A2. Usuario y clave en la base, en cada solicitud** | Cuesta una tabla, una migración, el hash, un repositorio y una pantalla de acceso para un caso de uso de "si sobra tiempo"; además envía la clave en cada solicitud. |
| **A3. Inicio de sesión y token firmado** | Es la opción más costosa: suma a A2 la firma y el vencimiento del token. Ese trabajo se restaría a casos de uso de mayor prioridad. |
| **M2 y M3** (organizador como entidad de dominio o solo en la persistencia, de una versión previa de este análisis) | Solo tienen sentido con A2 o A3, que guardan credenciales en la base. Con A1 no hay organizador que modelar. |

## 6. Consecuencias

**Positivas**
- La administración deja de estar abierta con el menor cambio posible: una variable, una dependencia en el router y un paso en el README.
- El núcleo no cambia ni importa nada nuevo (RT-02).
- Todas las rutas de administración, presentes y futuras, quedan protegidas por el mismo punto de enganche.
- Pasar a A2 o A3 más adelante toca solo el adaptador de entrada y la persistencia.

**Negativas**
- **La clave es compartida:** no se sabe quién hizo cada operación y, si se filtra, se cambia en el `.env` y se reinicia el backend. Se acepta porque la visión excluye varios organizadores con permisos distintos.
- **La clave que escribe el organizador en la pantalla de `admin/` viaja en cada solicitud** y el sistema no tiene sesión: es adecuado para la demostración con simulados (S-06) y habría que revisarlo antes de un uso real.
- La variable nueva debe quedar en [`.env.example`](../../.env.example) y en el README sin ningún valor real. Su nombre y si es obligatoria se fijan en la spec de CU-12; hoy el `.env.example` lista seis variables obligatorias.
- `vision.md` (S-03) debe ajustarse, y quedan por revisar los documentos que hablan de un "organizador cargado por el script" (ver el pull request que incorpora este ADR).

**Pendiente, fuera de este ADR:** la prioridad de CU-12. Este ADR decide el mecanismo; si CU-12 se construye en la iteración 2 o se mantiene en "si sobra tiempo" lo decide la planeación (DP-06).

## 7. Verificación

- Una solicitud a una ruta de `rutas_admin.py` sin la clave o con una incorrecta recibe 401, y con la clave válida responde como hoy.
- Una ruta nueva agregada al router de administración queda protegida sin código adicional.
- La búsqueda de imports del [checklist](../equipo/checklist-revision.md) devuelve vacío para `fastapi` y `sqlalchemy` en `src/backend/nucleo/`.
- El README explica cómo definir la clave y entrar a la administración en la demostración, sin publicar ninguna clave real.
