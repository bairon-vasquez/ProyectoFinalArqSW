# Vista de desarrollo: estructura hexagonal

Autor: Sergio Velásquez (gerente de desarrollo) · Equipo LasPalomas · 27/11/2026

Esta vista dice dónde va cada cosa en el código y fija los nombres que los ADR dejaron como ejemplo. Sale de los ADR ([001](../adr/ADR-001-estilo-arquitectonico.md) a [007](../adr/ADR-007-reloj-como-puerto.md)), los [drivers](../drivers.md) y la [vista lógica](01-logica.md). El ADR-001 se aceptó el 03/12/2026, después de la clase de hexagonal, sin cambios de estilo.

## 1. Árbol de `src/`

```text
src/
├── backend/
│   ├── nucleo/                         # NÚCLEO: no importa nada de adaptadores/ ni librerías externas
│   │   ├── dominio/                    # entidades y reglas (vista lógica)
│   │   │   ├── evento.py               # Evento, Localidad, EstadoEvento
│   │   │   ├── comprador.py            # Comprador, TipoPublico
│   │   │   ├── reserva.py              # Reserva, Boleta, EstadoReserva, EstadoBoleta
│   │   │   ├── pago.py                 # Pago, EstadoPago, SolicitudPago, ResultadoPago, ResultadoReembolso
│   │   │   ├── notificacion.py         # Notificacion
│   │   │   └── excepciones.py          # excepciones de dominio (estándares, sección 5)
│   │   ├── aplicacion/                 # SERVICIOS: implementan los puertos de entrada, uno por archivo
│   │   │   ├── registrar_evento.py                 # CU-01  ServicioRegistrarEvento
│   │   │   ├── editar_evento.py                    # CU-02  ServicioEditarEvento
│   │   │   ├── publicar_evento.py                  # CU-03  ServicioPublicarEvento
│   │   │   ├── cancelar_evento.py                  # CU-04  ServicioCancelarEvento
│   │   │   ├── consultar_cartelera.py              # CU-05  ServicioConsultarCartelera
│   │   │   ├── reservar_boletas.py                 # CU-06  ServicioReservarBoletas
│   │   │   ├── pagar_reserva.py                    # CU-07  ServicioPagarReserva
│   │   │   ├── emitir_boletas.py                   # CU-08  ServicioEmitirBoletas
│   │   │   ├── vencer_reservas.py                  # CU-09  ServicioVencerReservas
│   │   │   ├── procesar_confirmacion_pago.py       # CU-10  ServicioProcesarConfirmacionPago
│   │   │   └── consultar_estado_reserva.py         # CU-11  ServicioConsultarEstadoReserva
│   │   └── puertos/
│   │       ├── entrada/                # PUERTOS DE ENTRADA: interfaz y DTO de cada caso de uso
│   │       │   └── (los mismos nombres de archivo de aplicacion/: RegistrarEvento, ReservarBoletas…)
│   │       └── salida/                 # PUERTOS DE SALIDA: interfaces que el núcleo necesita
│   │           ├── repositorios.py     # RepositorioEventos, RepositorioCompradores,
│   │           │                       # RepositorioReservas, RepositorioPagos, UnidadDeTrabajo
│   │           ├── pasarela_pago.py    # PasarelaPago
│   │           ├── servicio_mensajeria.py  # ServicioMensajeria
│   │           ├── consulta_sia.py     # ConsultaSIA
│   │           ├── reloj.py            # Reloj
│   │           └── generador_qr.py     # GeneradorQR
│   ├── adaptadores/
│   │   ├── entrada/
│   │   │   ├── tarea_vencimiento.py    # tarea periódica de CU-09 (ADR-007)
│   │   │   └── api/                    # FastAPI + Pydantic (ADR-002)
│   │   │       ├── aplicacion.py       # crea la aplicación FastAPI y configura CORS (CORS_ORIGEN)
│   │   │       ├── rutas_admin.py      # CU-01 a CU-04; exige la clave de administración (CU-12, ADR-008)
│   │   │       ├── rutas_comprador.py  # CU-05, CU-06, CU-07, CU-11
│   │   │       ├── rutas_notificaciones_pago.py  # CU-10 (ADR-005)
│   │   │       ├── rutas_demo.py       # adelantar el RelojControlable; solo con RELOJ=controlable (ADR-007)
│   │   │       ├── esquemas.py         # modelos Pydantic de la API
│   │   │       └── errores.py          # excepción de dominio -> código HTTP
│   │   └── salida/
│   │       ├── persistencia/           # SQLAlchemy + Alembic (ADR-006)
│   │       │   ├── modelos.py
│   │       │   ├── mapeadores.py
│   │       │   ├── repositorios_sql.py
│   │       │   ├── unidad_trabajo.py
│   │       │   └── migraciones/
│   │       ├── pasarelas/              # PasarelaSimuladaA, PasarelaSimuladaB (ADR-005)
│   │       ├── mensajeria/             # MensajeriaConsola, MensajeriaArchivo (ADR-005)
│   │       ├── sia/                    # SIASimulado y datos/sia.json (ADR-005)
│   │       ├── reloj/                  # RelojSistema, RelojControlable (ADR-007)
│   │       └── qr/                     # GeneradorQRImagen, con la librería qrcode (ADR-002, PA-09)
│   ├── scripts/                        # script de datos de demostración (RT-11, ADR-006)
│   └── arranque.py                     # raíz de composición: lee el .env, crea los servicios y conecta puertos y adaptadores
└── frontend/                           # Angular (ADR-003): cliente del adaptador de entrada
    └── src/app/
        ├── admin/                      # pantallas del organizador (carga diferida)
        ├── comprador/                  # pantallas del comprador (carga diferida)
        └── api/                        # cliente HTTP del contrato OpenAPI
```

Esta vista fija tres ubicaciones:
- **`arranque.py`** queda en `src/backend/`, fuera del núcleo y de los adaptadores. Resuelve un punto pendiente del ADR-001 y del ADR-005.
- **`adaptadores/salida/qr/`** se agrega porque la imagen del QR (RN-08) necesita una librería que no puede entrar al núcleo (RT-02, PA-09).
- **`rutas_demo.py`** es el endpoint para adelantar el reloj controlable (ADR-007).

## 2. Diagrama de componentes

```mermaid
---
title: Componentes del backend (hexagonal) y frontend
---
flowchart LR
    subgraph FE["src/frontend (Angular)"]
        Admin["admin/"]
        Comp["comprador/"]
    end

    subgraph IN["adaptadores/entrada/api (FastAPI)"]
        RAdmin["rutas_admin"]
        RComp["rutas_comprador"]
        RNotif["rutas_notificaciones_pago"]
        RDemo["rutas_demo<br/>(solo RELOJ=controlable)"]
    end

    subgraph NUC["nucleo"]
        subgraph CU["puertos de entrada"]
            CUadm(["RegistrarEvento · EditarEvento<br/>PublicarEvento · CancelarEvento"])
            CUcomp(["ConsultarCartelera · ReservarBoletas<br/>PagarReserva · ConsultarEstadoReserva"])
            CUsis(["EmitirBoletas · VencerReservas<br/>ProcesarConfirmacionPago"])
        end
        APP["aplicacion<br/>un servicio por caso de uso"]
        DOM["dominio<br/>Evento · Localidad · Comprador<br/>Reserva · Pago · Boleta"]
        subgraph PS["puertos de salida"]
            PRepo(["Repositorios + UnidadDeTrabajo"])
            PPas(["PasarelaPago"])
            PMen(["ServicioMensajeria"])
            PSIA(["ConsultaSIA"])
            PRel(["Reloj"])
            PQR(["GeneradorQR"])
        end
    end

    subgraph OUT["adaptadores/salida"]
        APer["persistencia<br/>SQLAlchemy"]
        APas["PasarelaSimuladaA<br/>PasarelaSimuladaB"]
        AMen["MensajeriaConsola<br/>MensajeriaArchivo"]
        ASIA["SIASimulado"]
        ARel["RelojSistema<br/>RelojControlable"]
        AQR["GeneradorQRImagen"]
    end

    DB[("PostgreSQL")]
    ARR["arranque.py<br/>lee el .env"]

    Admin -->|HTTP| RAdmin
    Comp -->|HTTP| RComp
    RAdmin --> CUadm
    RComp --> CUcomp
    RNotif --> CUsis
    RDemo -.-> ARel
    APP -.implementa.-> CU
    APP --> DOM
    APP --> PS
    APer -.implementa.-> PRepo
    APas -.implementa.-> PPas
    AMen -.implementa.-> PMen
    ASIA -.implementa.-> PSIA
    ARel -.implementa.-> PRel
    AQR -.implementa.-> PQR
    APer --> DB
    ARR -.ensambla.-> IN
    ARR -.ensambla.-> OUT
    ARR -.ensambla.-> APP

    subgraph LEY["Leyenda"]
        direction LR
        Lp(["Puerto (interfaz)"])
        La["Componente o adaptador"]
        Lx[" "] -->|"usa / llama"| Ly[" "]
        Lz[" "] -.->|"implementa / ensambla"| Lw[" "]
    end
```

Todas las flechas que cruzan la frontera del núcleo apuntan hacia él o hacia sus puertos. Ningún componente del núcleo apunta a un adaptador.

## 3. Catálogo de elementos

### Puertos de entrada (casos de uso)

Cada caso de uso tiene tres piezas:
- **El puerto de entrada**, una clase abstracta (`abc.ABC`) en `puertos/entrada/` con el nombre del caso de uso (`ReservarBoletas`) y sus DTO (clases `dataclass`).
- **El servicio** que lo implementa, en `aplicacion/` (`ServicioReservarBoletas`), con sus puertos de salida recibidos por el constructor.
- **El adaptador de entrada**, que solo conoce el puerto. `arranque.py` le entrega el servicio.

**Los llama `rutas_admin`:**
- `RegistrarEvento`, `EditarEvento` y `PublicarEvento` (CU-01 a CU-03). Usan los repositorios y `UnidadDeTrabajo`; los tres usan además `Reloj` para rechazar un evento ya iniciado.
- `CancelarEvento` (CU-04). Además usa `PasarelaPago` y `ServicioMensajeria`.

CU-12 (acceder a la administración) no tiene puerto de entrada ni servicio: `rutas_admin` verifica la clave de administración, que `arranque.py` lee del `.env` y le entrega ([ADR-008](../adr/ADR-008-acceso-organizador.md)). El núcleo no cambia.

**Los llama `rutas_comprador`:**
- `ConsultarCartelera` (CU-05). Usa los repositorios y `Reloj`.
- `ReservarBoletas` (CU-06). Usa los repositorios, `UnidadDeTrabajo`, `ConsultaSIA` y `Reloj`.
- `PagarReserva` (CU-07). Usa los repositorios, `UnidadDeTrabajo`, `PasarelaPago` y `Reloj`, e invoca el puerto `EmitirBoletas` si el pago se aprueba.
- `ConsultarEstadoReserva` (CU-11). Usa los repositorios y `Reloj`.

**Los dispara el propio sistema:**
- `EmitirBoletas` (CU-08), llamado por `PagarReserva` y `ProcesarConfirmacionPago`. Dentro de la transacción del pago solo crea las boletas con sus códigos, con los repositorios; el QR (`GeneradorQR`) y el envío (`ServicioMensajeria`) se disparan después de confirmar ([ADR-006](../adr/ADR-006-persistencia.md), DT-06). La forma exacta la fija el `plan.md` de CU-08.
- `VencerReservas` (CU-09), disparado por una tarea periódica cada 30 s (opción V3 del ADR-007), con su adaptador en `adaptadores/entrada/`. Usa los repositorios, `UnidadDeTrabajo` y `Reloj`, y `ServicioMensajeria` para avisar al comprador cuando vence una reserva con un pago `INICIADO` sin respuesta (DT-02).
- `ProcesarConfirmacionPago` (CU-10), llamado por `rutas_notificaciones_pago`. Usa los repositorios, `UnidadDeTrabajo`, `PasarelaPago`, `ServicioMensajeria` y `Reloj`.

### Puertos de salida y sus adaptadores

**Persistencia** (variable `DATABASE_URL`, [ADR-006](../adr/ADR-006-persistencia.md)). Los implementan `repositorios_sql` y `unidad_trabajo`.
- `RepositorioEventos`: guarda y lee eventos con sus localidades, y bloquea la localidad al reservar (RT-03, PA-02, EAC-03).
- `RepositorioCompradores`: guarda y lee compradores por documento, y bloquea al comprador (RN-04, S-10).
- `RepositorioReservas`: guarda y lee reservas con sus boletas, y cuenta las vigentes con la hora que recibe (RN-03, RN-05, RN-08).
- `RepositorioPagos`: guarda los intentos de pago y los busca por referencia (RN-06, EAC-05).
- `UnidadDeTrabajo`: marca dónde empieza y termina la transacción (EAC-03, EAC-05).

**Sistemas externos y servicios**
- `PasarelaPago`: inicia el pago, interpreta la notificación y reembolsa. Adaptadores `PasarelaSimuladaA` y `PasarelaSimuladaB`, variable `PASARELA_PAGO` (OB-03, EAC-01, [ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- `ServicioMensajeria`: envía boletas y avisos. Adaptadores `MensajeriaConsola` y `MensajeriaArchivo`, variable `MENSAJERIA` (OB-03, EAC-02, ADR-005).
- `ConsultaSIA`: dice el tipo de público de un documento. Adaptador `SIASimulado`, variables `SIA` y `SIA_DATOS` (RN-09, EAC-06, ADR-005).
- `Reloj`: da el instante actual en America/Bogota. Adaptadores `RelojSistema` y `RelojControlable`, variable `RELOJ` (RT-04, EAC-04, S-14, [ADR-007](../adr/ADR-007-reloj-como-puerto.md)).
- `GeneradorQR`: crea la imagen QR a partir del código de una boleta. Un solo adaptador, `GeneradorQRImagen`, sin variable (RN-08, PA-09, RT-02, [ADR-002](../adr/ADR-002-backend.md)).

### Otros componentes

- **`adaptadores/entrada/api`** convierte las peticiones HTTP en llamadas a los casos de uso y las excepciones de dominio en códigos HTTP. La inyección de dependencias de FastAPI solo se usa aquí (RT-06, [ADR-002](../adr/ADR-002-backend.md), [estándares](../equipo/estandares.md)).
- **`arranque.py`** lee el `.env`, valida los valores y conecta cada puerto con su adaptador. Si una variable falta o está mal, no arranca (RT-05, PA-04, [ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **`scripts/`** carga los datos de demostración por los mismos puertos que la API (RT-11, ADR-006).
- **`frontend/`** tiene las pantallas de las dos partes, sin reglas de negocio, y solo habla con la API (RT-06, [ADR-003](../adr/ADR-003-frontend.md)).

## 4. Regla de dependencia verificable

- **D1.** Nada en `nucleo/` importa `adaptadores/`, `fastapi`, `pydantic`, `sqlalchemy`, `alembic`, `psycopg` ni librerías de proveedores o de QR (`qrcode`, `png`). *Comando 1.*
- **D2.** Nada en `nucleo/` lee la hora del sistema (`datetime.now`, `datetime.utcnow`, `date.today`, `time.time`): la hora llega por el puerto `Reloj`. *Comando 1.*
- **D3.** `nucleo/dominio/` no importa `aplicacion/` ni `puertos/`. *Comando 2.*
- **D4.** `nucleo/puertos/` no importa `aplicacion/`. *Comando 3.*
- **D5.** `adaptadores/salida/` no importa `adaptadores/entrada/`. *Comando 4.*
- **D6.** Cambiar entre adaptadores que ya existen no cambia código, y agregar uno no cambia ningún archivo del núcleo (EAC-01, EAC-02). *Se verifica con* `git diff --name-only main -- src/backend/nucleo`, que debe salir vacío.
- **D7.** Angular no tiene reglas de negocio y solo usa la API. *Se revisa en el pull request* (ítem 3.4 de la [lista de verificación](../equipo/checklist-revision.md)).
- **D8.** Los adaptadores no importan `nucleo/aplicacion/`: solo conocen puertos. Solo `arranque.py` conoce los servicios. *Comando 5.*

Los cinco comandos deben salir vacíos:

```bash
# 1. D1 y D2: imports prohibidos y lectura de la hora en el núcleo
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*(adaptadores|fastapi|pydantic|sqlalchemy|alembic|psycopg|qrcode|png)\b|datetime\.(now|utcnow)|date\.today|time\.time\(" src/backend/nucleo

# 2. D3: el dominio no depende de la aplicación ni de los puertos
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*(aplicacion|puertos)\b" src/backend/nucleo/dominio

# 3. D4: los puertos no dependen de la aplicación
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*aplicacion\b" src/backend/nucleo/puertos

# 4. D5: los adaptadores de salida no dependen del de entrada
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*adaptadores\.entrada\b" src/backend/adaptadores/salida

# 5. D8: los adaptadores no dependen de los servicios
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*aplicacion\b" src/backend/adaptadores
```

Si se integra un proveedor con su propia librería, su nombre se agrega al comando 1 en el mismo pull request. Este comando cubre más que el de la [lista de verificación](../equipo/checklist-revision.md): suma `alembic`, `psycopg`, `qrcode`, `png` y las otras formas de leer la hora.

## 5. Justificación

- **Tres zonas** (`nucleo/`, `adaptadores/entrada/` y `adaptadores/salida/`) con una sola frontera (RT-01, RT-02, PA-01, R-02, [ADR-001](../adr/ADR-001-estilo-arquitectonico.md)).
- **Un puerto por sistema externo** y un adaptador por proveedor, elegido en el `.env` (OB-03, RT-05, EAC-01, EAC-02, PA-04, [ADR-005](../adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **`Reloj` como puerto** con dos adaptadores (RT-04, EAC-04, OB-04, [ADR-007](../adr/ADR-007-reloj-como-puerto.md)).
- **Repositorios y `UnidadDeTrabajo` como puertos**, con SQLAlchemy solo en `persistencia/` (RT-02, RT-03, PA-02, EAC-03, EAC-05, [ADR-004](../adr/ADR-004-base-de-datos.md), [ADR-006](../adr/ADR-006-persistencia.md)).
- **`GeneradorQR` como puerto** (RN-08, PA-09, RT-02, [ADR-002](../adr/ADR-002-backend.md)).
- **Puertos de entrada explícitos**, para que los adaptadores no dependan de los servicios (RT-02, [ADR-001](../adr/ADR-001-estilo-arquitectonico.md)).
- **Un archivo por caso de uso** en `puertos/entrada/` y en `aplicacion/`, con el mismo número del catálogo que las carpetas de `specs/` (RT-08).
- **Angular como proceso aparte**, con `admin/` y `comprador/` (RT-06, [ADR-003](../adr/ADR-003-frontend.md)).
- **Las excepciones de dominio se traducen a HTTP solo en `api/errores.py`** (RT-02, ADR-002, [estándares](../equipo/estandares.md)).

## 6. Comportamiento

Secuencias de los casos de uso primarios que recorren esta vista (adaptador de entrada, puerto de entrada, servicio, puertos de salida y sus adaptadores):
- [CU-06 Reservar boletas](secuencias/CU-06-reservar-boletas.md): `rutas_comprador`, `ReservarBoletas` y `ServicioReservarBoletas`, `ConsultaSIA` (`SIASimulado`), `Reloj` y la persistencia (`UnidadDeTrabajoSQLAlchemy`, `RepositorioCompradoresSQL`, `RepositorioEventosSQL`, `RepositorioReservasSQL`).
- [CU-07 Pagar reserva](secuencias/CU-07-pagar-reserva.md): `rutas_comprador`, `PagarReserva` y `ServicioPagarReserva`, `PasarelaPago` (`PasarelaSimuladaA` o `PasarelaSimuladaB`), `Reloj` y la persistencia (`UnidadDeTrabajoSQLAlchemy`, `RepositorioReservasSQL`, `RepositorioPagosSQL`).

- [CU-08 Emitir boletas](secuencias/CU-08-emitir-boletas.md): `ServicioEmitirBoletas`, `GeneradorQR` y `ServicioMensajeria`.
- [CU-09 Vencer reservas](secuencias/CU-09-vencer-reservas.md): `tarea_vencimiento`, `ServicioVencerReservas`, `Reloj`, la persistencia y `ServicioMensajeria`.
- [CU-10 Procesar la confirmación](secuencias/CU-10-procesar-confirmacion.md): `rutas_notificaciones_pago`, `ServicioProcesarConfirmacionPago`, `PasarelaPago`, `EmitirBoletas` y `ServicioMensajeria`.
- [CU-04 Cancelar evento](secuencias/CU-04-cancelar-evento.md): `rutas_admin`, `ServicioCancelarEvento`, `PasarelaPago` y `ServicioMensajeria`.
