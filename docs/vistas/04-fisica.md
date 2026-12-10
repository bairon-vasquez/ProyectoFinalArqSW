# Vista física

Dónde se ejecuta cada parte y cómo se conectan. El proyecto se instala y se demuestra en **un solo equipo**; no hay un despliegue de producción definido. Los pasos de instalación están en el [README](../../README.md).

## 1. Despliegue

```mermaid
flowchart LR
    subgraph EQ["Equipo de desarrollo o de la demostración"]
        NAV["Navegador"]
        NG["Servidor de Angular<br/>npm start<br/>puerto 4200"]
        subgraph BE["Proceso Python 3.12: uvicorn, puerto 8000"]
            API["API y tarea de vencimiento"]
            SIM["Adaptadores simulados<br/>pasarela A o B · SIA · mensajería · QR"]
            API --> SIM
        end
        subgraph DOC["Contenedor Docker"]
            PG[("PostgreSQL 17<br/>puerto 5432")]
        end
        VOL[("Volumen postgres_datos")]
        ENV[".env"]
        ARCH["notificaciones/<br/>(solo con MENSAJERIA=archivo)"]
    end
    NAV -- "descarga la aplicación" --> NG
    NAV -- "HTTP / JSON, CORS" --> API
    API -- "postgresql+psycopg" --> PG
    PG --- VOL
    ENV -. "se lee al arrancar" .-> API
    SIM -. "escribe" .-> ARCH
```

## 2. Nodos

| Nodo | Qué ejecuta | Cómo se levanta |
|---|---|---|
| Navegador | La aplicación Angular | Abrir `http://localhost:4200` |
| Servidor de Angular | Sirve los archivos del frontend; no tiene reglas de negocio ([ADR-003](../adr/ADR-003-frontend.md)) | `npm start` en `src/frontend/` |
| Backend | API FastAPI, tarea de vencimiento, núcleo y adaptadores | `uvicorn arranque:crear_app --factory --app-dir src/backend` |
| Base de datos | PostgreSQL 17 ([ADR-004](../adr/ADR-004-base-de-datos.md)) | `docker compose up -d`; las tablas, con `alembic upgrade head` |

## 3. Conexiones

| De | A | Protocolo | Configuración |
|---|---|---|---|
| Navegador | Backend | HTTP con JSON | La URL de la API está en `src/frontend/src/environments/environment.ts`; el backend solo acepta el origen de `CORS_ORIGEN` |
| Backend | PostgreSQL | TCP, puerto 5432 | `DATABASE_URL` |
| Pasarela | Backend | `POST /notificaciones/pagos` | Sin autenticación (R-13) |
| Organizador | Backend | HTTP con la cabecera `X-Clave-Administracion` | `CLAVE_ADMINISTRACION` ([ADR-008](../adr/ADR-008-acceso-organizador.md)) |

## 4. Sistemas externos

Ninguno es un nodo aparte: se simulan dentro del proceso del backend, detrás de su puerto. Un proveedor real sería otro adaptador que se conecta por la red, sin cambiar el núcleo ([ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md)).

| Sistema | Adaptador actual | Se elige con |
|---|---|---|
| Pasarela de pago | Simulada A o B; responde según un archivo JSON | `PASARELA_PAGO` |
| Mensajería | Consola, o archivos en `notificaciones/` | `MENSAJERIA` |
| SIA | Simulado, con un archivo JSON | `SIA` y `SIA_DATOS` |
| Generador de QR | Librería local ([ADR-009](../adr/ADR-009-libreria-qr.md)) | No se elige |
| Reloj | Del sistema, o controlable para la demostración | `RELOJ` |

## 5. Límites de este despliegue

- Un solo proceso del backend (ver [vista de procesos](02-procesos.md#1-procesos-e-hilos)).
- No hay HTTPS, réplicas ni copias de respaldo de la base: el alcance es la demostración (S-01).
