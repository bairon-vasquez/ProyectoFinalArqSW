# Sistema de boletería para los eventos culturales de la universidad

Sistema web para vender en línea boletas de conciertos, teatro y conferencias de la universidad, con cobro electrónico y control del cupo para evitar la sobreventa.
La pasarela de pago y el servicio de mensajería se cambian por configuración, sin modificar el dominio ni los casos de uso.

Proyecto final de Arquitectura de Soluciones de Software. Arquitectura hexagonal: backend en Python 3.12 + FastAPI, frontend en Angular y base de datos PostgreSQL.

## Integrantes y roles

Equipo **LasPalomas**. El detalle de las responsabilidades y la revisión cruzada está en [docs/equipo/roles.md](docs/equipo/roles.md).

| Integrante | Rol |
|---|---|
| Bairon Vásquez | Líder de equipo + Gerente de soporte |
| Sergio Velásquez | Gerente de desarrollo |
| Mariana García | Gerente de planeación + Gerente de calidad y proceso |

## Mapa de la documentación

| Documento | Contenido | Estado |
|---|---|---|
| [docs/vision.md](docs/vision.md) | Objetivos de negocio, alcance, stakeholders, restricciones, supuestos y riesgos | Disponible |
| [docs/drivers.md](docs/drivers.md) | Casos de uso, escenarios de calidad, restricciones, preocupaciones arquitectónicas y matriz de priorización | Disponible |
| [docs/priorizacion.md](docs/priorizacion.md) | Decisiones sobre el orden del backlog | Disponible |
| [docs/arquitectura.md](docs/arquitectura.md) | Documento de arquitectura completo, con la deuda técnica aceptada | Disponible |
| [docs/adr/](docs/adr/) | Decisiones de arquitectura (ADR-001 a ADR-009) | Disponible |
| [docs/vistas/](docs/vistas/) | Vistas 4+1: lógica, procesos, desarrollo, física y las secuencias de CU-04 y de CU-06 a CU-10 | Disponible |
| [specs/](specs/) | Una carpeta por caso de uso: `spec.md`, `plan.md`, `tasks.md` y `validacion.md` | CU-01 a CU-12 |
| [docs/demo.md](docs/demo.md) | Guion de la demostración del cambio de pasarela (OB-03) | Disponible |
| [docs/equipo/](docs/equipo/) | Normas, roles, estándares, lista de verificación de revisión y backlog | Disponible |

## Requisitos previos

| Herramienta | Versión |
|---|---|
| Python | 3.12 |
| Node.js | 22 LTS (22.12 o superior), con npm |
| Docker (con Docker Compose) | Versión reciente |
| Git | Versión reciente |

No hace falta instalar Angular CLI de forma global: se instala con las dependencias del frontend (paso 8).

## Instalación desde cero

Los comandos se ejecutan desde la raíz del repositorio, salvo que se indique otra carpeta.

### 1. Clonar el repositorio

```bash
git clone https://github.com/bairon-vasquez/ProyectoFinalArqSW.git
cd ProyectoFinalArqSW
```

### 2. Copiar `.env.example` a `.env`

PowerShell:

```powershell
Copy-Item .env.example .env
```

Bash:

```bash
cp .env.example .env
```

Edite `.env` y reemplace los marcadores `<usuario>`, `<clave>` y `<bd>` en `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` y `DATABASE_URL`. La URL de la base debe usar los mismos valores. El `.env` no se versiona. Cada variable se explica en [.env.example](.env.example).

Reemplace también el marcador de `CLAVE_ADMINISTRACION` por una clave propia: 16 caracteres o más, ASCII visibles, sin espacios, tildes ni `ñ`. Sin una clave válida, el backend y la carga de datos no arrancan. Puede generar una así:

```bash
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

### 3. Levantar PostgreSQL con Docker Compose

```bash
docker compose up -d
```

La base queda en `localhost:5432` con un volumen persistente. Se fija PostgreSQL 17 (`postgres:17` en `docker-compose.yml`, ADR-004).

La primera vez tarda unos segundos en estar lista. Repita este comando hasta que responda `accepting connections` antes de seguir:

```bash
docker compose exec postgres pg_isready -h localhost
```

#### Si ya tiene un PostgreSQL en el puerto 5432

Docker puede levantar el contenedor sin avisar, pero las conexiones llegan al otro PostgreSQL y el paso 5 falla con un error de autenticación de contraseña. Publique la base en otro puerto sin cambiar archivos del repositorio:

1. Cree el archivo `puerto.yml` en la carpeta que contiene el repositorio (fuera de él), con este contenido:

   ```yaml
   services:
     postgres:
       ports: !override
         - "15432:5432"
   ```

2. En `.env`, cambie `localhost:5432` por `localhost:15432` en `DATABASE_URL`.
3. Levante la base con los dos archivos, y use los mismos `-f` en los demás comandos `docker compose up` y `down`:

   ```bash
   docker compose -f docker-compose.yml -f ../puerto.yml up -d
   ```

### 4. Crear el entorno virtual e instalar las dependencias del backend

Compruebe primero la versión: `python --version` debe decir `Python 3.12`. Si muestra otra, use el ejecutable de Python 3.12 para crear el entorno.

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Bash (Linux o macOS):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 5. Aplicar las migraciones con Alembic

Alembic no lee el `.env`: antes hay que poner `DATABASE_URL` en la terminal. Queda definida solo en esa terminal y, mientras exista, tiene prioridad sobre el `.env`.

PowerShell:

```powershell
$env:DATABASE_URL = (Select-String -Path .env -Pattern '^DATABASE_URL=').Line.Substring(13)
alembic upgrade head
```

Bash:

```bash
export DATABASE_URL="$(grep '^DATABASE_URL=' .env | cut -d= -f2-)"
alembic upgrade head
```

### 6. Cargar los datos de demostración

PowerShell:

```powershell
$env:PYTHONPATH = "src/backend"
python -m scripts.cargar_datos
```

Bash:

```bash
PYTHONPATH=src/backend python -m scripts.cargar_datos
```

Carga tres eventos publicados, un evento en borrador y ocho compradores de prueba, y muestra lo que cargó. Los estudiantes y egresados del SIA simulado ya vienen en el archivo que indica `SIA_DATOS`. Para probar las tarifas, reserve con uno de estos documentos:

- **Estudiantes (50 %):** `2000000001`, `2000000006` y `2000000007`.
- **Egresados (30 %):** `2000000002`, `2000000008` y `2000000009`.
- **Estudiante y egresado (50 %):** `2000000003`.
- **Sin descuento:** `2000000004`.
- **El SIA no responde (tarifa general con aviso):** `2000000005`.

El descuento aplica a una sola boleta por evento.

Se puede repetir: los eventos que ya están no se duplican. Para empezar de nuevo, borre la base (se pierden todos sus datos) y repita los pasos 3, 5 y 6:

```bash
docker compose down -v
```

### 7. Ejecutar el backend (FastAPI con uvicorn)

Con el entorno virtual activado:

```bash
uvicorn arranque:crear_app --factory --app-dir src/backend
```

La API queda en `http://localhost:8000` y su documentación interactiva (OpenAPI) en `http://localhost:8000/docs`.

### 8. Instalar y ejecutar el frontend (Angular)

En otra terminal:

```bash
cd src/frontend
npm ci
npm start
```

Use `npm ci` y no `npm install`: con npm 10, `npm install` reescribe `package-lock.json` y el repositorio deja de estar limpio.

La aplicación se sirve en `http://localhost:4200`, el origen que permite `CORS_ORIGEN` en `.env`. La cartelera está en `http://localhost:4200/comprador` y la consulta del estado de una reserva, con su número y el documento del comprador, en `http://localhost:4200/comprador/estado`.

### Entrar a la administración

Las pantallas de administración están en `http://localhost:4200/admin` (registrar un evento), `http://localhost:4200/admin/borradores` (editar y publicar) y `http://localhost:4200/admin/publicados` (cancelar). Escriba la clave que puso en `CLAVE_ADMINISTRACION`. Se conserva mientras dure la pestaña; "Olvidar clave" la borra.

Las solicitudes directas a la API llevan la clave en la cabecera `X-Clave-Administracion`; en `http://localhost:8000/docs` se escribe con el botón "Authorize". Sin ella, o con otra, la API responde 401. Para cambiar la clave, edítela en `.env` y reinicie el backend.

## Configuración de adaptadores

La pasarela de pago, el servicio de mensajería, el SIA y el reloj se eligen con variables del archivo `.env`. Cambiar de adaptador es editar una variable y reiniciar el backend: no se edita código y ningún archivo del núcleo (dominio y casos de uso) cambia.

| Variable | Valores válidos | Activa |
|---|---|---|
| `PASARELA_PAGO` | `simulada_a`, `simulada_b` | Adaptador de pasarela de pago |
| `MENSAJERIA` | `consola`, `archivo` | Adaptador de mensajería |
| `SIA` | `simulado` | Adaptador del SIA |
| `SIA_DATOS` | Ruta de un archivo JSON | Datos del SIA simulado |
| `RELOJ` | `sistema`, `controlable` | Adaptador del reloj |
| `DATABASE_URL` | URL de PostgreSQL | Adaptador de persistencia |
| `CORS_ORIGEN` | Origen del frontend | Regla CORS de la API |
| `CLAVE_ADMINISTRACION` | 16 caracteres o más, ASCII visibles, sin espacios | Clave que exigen las rutas de administración |

### Demostración: cambiar la pasarela de pago sin tocar el código

Requisitos: instalación completa (secciones 1 a 8). El guion paso a paso, con los datos y los resultados esperados, está en [docs/demo.md](docs/demo.md).

1. Confirme que el repositorio está limpio:

   ```bash
   git status
   ```

   Debe decir `nothing to commit, working tree clean`. El `.env` no aparece porque `.gitignore` lo excluye.

2. En `.env` deje `PASARELA_PAGO=simulada_a` y ejecute el backend (paso 7 de la instalación).

3. Haga un pago de demostración desde la interfaz y anote la referencia que muestra: empieza por `A-` con `simulada_a` o por `B-` con `simulada_b` (ADR-005). Al arrancar, la consola muestra la línea `Pasarela activa: …` (ADR-005).

4. Detenga el backend, edite `.env` y cambie la línea:

   ```
   PASARELA_PAGO=simulada_b
   ```

5. Reinicie el backend con el mismo comando y repita el pago. Ahora lo procesa la otra pasarela.

6. Verifique que no cambió ningún archivo de código:

   ```bash
   git status
   git diff --stat
   ```

   `git status` debe decir de nuevo `nothing to commit, working tree clean` y `git diff --stat` no debe mostrar nada. Para comprobar el núcleo en particular:

   ```bash
   git diff --name-only HEAD -- src/backend/nucleo
   ```

   El resultado debe estar vacío.

### Cambiar la mensajería

Se cambia igual: edite `MENSAJERIA` en `.env` y reinicie el backend. El envío es simulado: no sale ningún correo ni mensaje de texto real.

- Con `consola`, cada notificación al comprador aparece en la terminal del backend, con el destinatario, el asunto, el texto y el número de imágenes adjuntas.
- Con `archivo`, las notificaciones se escriben en `notificaciones/notificaciones.log` y las imágenes de los códigos QR quedan en `notificaciones/adjuntos/`. La carpeta se crea en la raíz del repositorio y Git la ignora.

Para verlo, haga un pago que resulte aprobado y revise la terminal o la carpeta, según el valor elegido.

### Cambiar el reloj

Con `RELOJ=controlable`, el backend agrega la ruta `POST /demo/reloj/adelantar` (visible en `/docs`), que sirve para mostrar el vencimiento de una reserva sin esperar. Úselo solo en la demostración: permite cambiar la hora del sistema ([ADR-007](docs/adr/ADR-007-reloj-como-puerto.md)).

## Cómo contribuir

1. **Rama:** cree una rama por tarea a partir de `main` con el formato `feature/T-CC-NN-descripcion` (ID de la tarea y descripción corta en minúsculas, con guiones y sin tildes).
2. **Commit:** un commit por tarea, con el ID de la tarea al inicio del mensaje. Si cambia el comportamiento, actualice `spec.md` en el mismo commit.
3. **Pull request:** todo cambio entra por pull request, con la plantilla de [.github/pull_request_template.md](.github/pull_request_template.md) y con `Closes #` seguido del número del issue que resuelve.
4. **Revisión:** el pull request lo revisa una persona distinta del autor con la [lista de verificación de revisión](docs/equipo/checklist-revision.md). Ningún archivo del núcleo importa un adaptador.
5. **Reglas del equipo:** [docs/equipo/normas.md](docs/equipo/normas.md).

Formato de ramas y commits, formateo, nombres, estructura de carpetas, manejo de errores y contenido de `validacion.md`: [docs/equipo/estandares.md](docs/equipo/estandares.md).
