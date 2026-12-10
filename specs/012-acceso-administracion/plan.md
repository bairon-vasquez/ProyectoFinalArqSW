# Plan: 012 Acceder a la parte de administración

Autora: Mariana García · Revisa: Sergio Velásquez · Equipo LasPalomas · Fecha: 08/12/2026 · Estado: aprobado en [#232](https://github.com/bairon-vasquez/ProyectoFinalArqSW/pull/232) por Sergio Velásquez, 08/12/2026 · Iteración 2 · Issue #33

Formato de [prompts/2-planear.md](../../prompts/2-planear.md). Spec: [spec.md](spec.md). Los detalles marcados como *propuesta* no los fija la spec ni un ADR: se confirman en la revisión.

## Decisiones que aplican

| Decisión o vista | Qué fija para este plan |
|---|---|
| [ADR-008](../../docs/adr/ADR-008-acceso-organizador.md) | Clave única en el `.env`; la lee `arranque.py` y la verifica el adaptador de entrada con una dependencia sobre todo el router de administración; 401; comparación en tiempo constante; sin entidad `Organizador` |
| [ADR-001](../../docs/adr/ADR-001-estilo-arquitectonico.md) | El núcleo no cambia: no hay dominio, puerto ni servicio nuevo |
| [ADR-002](../../docs/adr/ADR-002-lenguaje-y-framework-backend.md) | Dependencia de FastAPI; no entra ninguna librería nueva |
| [ADR-003](../../docs/adr/ADR-003-frontend.md) | La pantalla no decide si la clave es correcta: muestra lo que responde la API |
| [ADR-005](../../docs/adr/ADR-005-integracion-pasarelas-mensajeria.md) | `arranque.py` es el único que lee el entorno; con configuración incorrecta el backend no arranca |
| [Vista de desarrollo](../../docs/vistas/03-desarrollo.md) | `rutas_admin.py` exige la clave; pantallas en `admin/` y cliente HTTP en `api/` |
| Spec, D-01 a D-07 | `CLAVE_ADMINISTRACION`, obligatoria, 16 caracteres ASCII visibles o más, cabecera `X-Clave-Administracion`, `AccesoNoAutorizado`, clave solo mientras dure la pestaña |

## Componentes

### Backend (`src/backend/`)

- **`arranque.py`**
  - `CLAVE_ADMINISTRACION` entra en `VARIABLES` como séptima variable obligatoria.
  - La revisión exige 16 caracteres o más, todos entre `!` y `~` (ASCII visible). El mensaje de error nombra la variable y dice qué se exige, **sin el valor recibido** (CU12-E11).
  - `Configuracion.clave_administracion`, excluida del `repr` para que no aparezca en un registro o una traza (*propuesta*).
  - `crear_app` la entrega a `crear_aplicacion`.
- **`adaptadores/entrada/api/rutas_admin.py`**
  - Función nueva que recibe la clave y los routers de administración y los agrupa bajo **un router con la dependencia** (*propuesta*). Toda ruta de esos routers queda protegida sin declararlo (CU12-E05).
  - La dependencia lee la cabecera con `APIKeyHeader(auto_error=False)`, que además la muestra en `/docs`, y compara en bytes con `secrets.compare_digest` (CU12-E04). Si falta o no coincide, lanza `HTTPException(401)`.
  - El 401 se declara en el contrato OpenAPI con `EsquemaError`.
- **`adaptadores/entrada/api/errores.py`:** `ERRORES_HTTP[401] = ("AccesoNoAutorizado", "La clave de administración falta o no es correcta.")`.
- **`adaptadores/entrada/api/aplicacion.py`**
  - `crear_aplicacion` recibe `clave_administracion` e incluye los routers de CU-01 y CU-03 a través del router protegido.
  - Si se le entrega un servicio de administración sin clave, falla en vez de publicar la ruta abierta (*propuesta*).

CORS ya admite la cabecera (`allow_headers=["*"]`): no cambia. Las rutas del comprador y de demostración no se tocan (CU12-E06).

### Frontend (`src/frontend/src/app/`)

- **`api/clave-administracion.ts`** (*propuesta*): servicio que guarda la clave en `sessionStorage`, con `guardar` y `olvidar`. Está en `api/` para que el cliente HTTP no dependa de `admin/`.
- **`api/eventos-api.ts`:** las tres operaciones envían `X-Clave-Administracion`; ante un 401, olvida la clave y deja pasar el error. Se descarta un interceptor: tendría que distinguir por URL las rutas de administración.
- **`admin/acceso-administracion/`** (*propuesta*): componente contenedor de CU-12. Sin clave muestra el campo para escribirla; con clave, el botón "Olvidar clave". La pantalla activa queda **siempre montada**, así no se pierde lo escrito en el formulario (CU12-E09).
- **`admin/admin.routes.ts`:** las dos rutas pasan a ser hijas del contenedor.
- **`admin/publicar-evento/`:** carga los borradores cuando hay clave y no al construirse; sin clave no los pide ni muestra la lista (*propuesta*).
- **`admin/registrar-evento/`:** sin cambios; ya muestra el mensaje de la API.

### Configuración y documentos

- `.env.example`: la variable con el marcador `<clave>`, que no arranca (CU12-E10, D-03).
- `README.md`: cómo definir la clave y entrar a la administración, y la fila en "Configuración de adaptadores".
- `docs/arquitectura.md`, sección 6: la variable en la lista de las que lee `arranque.py`.

`scripts/cargar_datos.py` usa la misma configuración, así que también exigirá la variable. No cambia su código.

## Flujo

```mermaid
sequenceDiagram
    actor O as Organizador
    participant UI as admin/
    participant API as EventosApi
    participant R as rutas_admin
    participant P as Puerto de entrada

    Note over R: arranque.py leyó CLAVE_ADMINISTRACION y la entregó
    O->>UI: escribe la clave
    UI->>UI: la guarda en sessionStorage
    O->>UI: registra, lista o publica
    UI->>API: operación
    API->>R: solicitud con X-Clave-Administracion
    alt la clave falta o no coincide
        R-->>API: 401 AccesoNoAutorizado
        API->>API: olvida la clave
        API-->>UI: error
        UI-->>O: muestra el mensaje y pide la clave
    else la clave coincide
        R->>P: llama al caso de uso
        P-->>R: resultado
        R-->>API: 200 o 201
        API-->>UI: resultado
        UI-->>O: lo muestra
    end
```

La verificación ocurre antes de llamar al puerto: una solicitud rechazada no abre transacción ni cambia datos (CU12-E02, E03).

## Fuera de alcance

- Lo que excluye la [spec](spec.md#fuera-de-alcance): cuentas, sesión, permisos, comprador y diseño visual.
- La ruta de cancelación (CU-04): quedará protegida al agregarse al router de administración.
- Límite de intentos y bloqueo por claves erradas: ningún requisito lo pide.
- Enlaces de navegación entre las pantallas de administración.
