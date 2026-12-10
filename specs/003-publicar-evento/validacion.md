# Validación CU-03: Publicar evento

Autora: Mariana García · Revisa: Sergio Velásquez · Estado: revisada por Sergio Velásquez, 08/12/2026 · Ejecutada el 2026-12-04 sobre `main` en `e091b33` (T-03-05)

Spec: [spec.md](spec.md). Formato según la sección 7 de [estandares.md](../../docs/equipo/estandares.md): un escenario por fila, sin omitir ninguno. Un escenario sin evidencia cuenta como no validado.

**Resumen:** de los 10 escenarios, **8 cumplen**, **1 no cumple** (CU03-E04) y **1 queda no validado** (CU03-E06). No se corrigió código.

**Revalidación posterior (2026-12-04, `7befefc`):** CU03-E04 ahora **cumple** y O-03 está resuelta; CU03-E06 sigue no validado. Ver [Revalidación](#revalidación-de-cu03-e04-y-de-o-03-2026-12-04-7befefc).

**Estado actual (09/12/2026):** los 10 escenarios cumplen. CU03-E06 se validó cuando se integró CU-04. Ver [Revalidación de CU03-E06](#revalidación-de-cu03-e06-con-cu-04-integrado-2026-12-09-3669368-t-03-06).

## Entorno y arranque

- Windows 11, Python 3.12.5 en un entorno nuevo instalado desde `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, Pydantic 2.14.4, opentelemetry-api 1.46.1), Node 24.22.1 y npm 12.2.1.
- Clon nuevo del repositorio en una carpeta temporal.
- PostgreSQL 17 con el `docker-compose.yml` del repositorio, en un proyecto y un volumen nuevos (`t0305`), publicado en el **puerto 15432** porque el 5432 estaba ocupado.
- `.env` copiado de `.env.example`; solo se cambiaron las credenciales, el puerto de la base (15432) y `RELOJ=controlable`.

Comandos, en Git Bash, desde la raíz del clon (pasos del README):

```bash
git clone https://github.com/bairon-vasquez/ProyectoFinalArqSW.git
cd ProyectoFinalArqSW
cp .env.example .env            # y se editaron los valores indicados arriba
# ../puerto.yml (fuera del repositorio), como indica el README:
#   services:
#     postgres:
#       ports: !override
#         - "15432:5432"
docker compose -p t0305 -f docker-compose.yml -f ../puerto.yml up -d
docker compose -p t0305 -f docker-compose.yml -f ../puerto.yml exec -T postgres pg_isready -h localhost
python -m venv .venv            # con el ejecutable de Python 3.12
.venv/Scripts/python -m pip install -r requirements.txt
export DATABASE_URL="$(grep '^DATABASE_URL=' .env | cut -d= -f2-)"
.venv/Scripts/alembic upgrade head       # 0001, 0002, 0003
.venv/Scripts/uvicorn arranque:crear_app --factory --app-dir src/backend
PYTHONPATH=src/backend .venv/Scripts/python -m scripts.cargar_datos   # después de los escenarios
cd src/frontend && npm ci && npm start
```

Diferencias con el README: `-p t0305` para no reutilizar el proyecto ni el volumen de desarrollo; los datos de demostración (paso 6) se cargaron **después** de los escenarios, porque E02 exige que no haya otro evento publicado. Los borradores se registraron con `POST /eventos`.

## Validación funcional

Se usaron la API y las pantallas `/admin/borradores`, `/comprador` y `/comprador/reservar/1` (Edge sin ventana, manejado por el protocolo DevTools con un script temporal fuera del repositorio). Las horas son las del equipo (America/Bogota); el detalle está en el [anexo](#anexo-registro-de-la-corrida). Con `RELOJ=controlable` la hora de la aplicación queda congelada al arrancar y solo cambia con `POST /demo/reloj/adelantar`.

| Escenario | Resultado (cumple / no cumple, obtenido frente a esperado) | Evidencia (consola, base y pantalla, 2026-12-04) |
|---|---|---|
| CU03-E01 Publicar un borrador | **Cumple.** Esperado: queda publicado, con las dos localidades sin cambios. Obtenido: 200, `publicado`; "General" (100, 30000) y "Preferencial" (40, 60000) iguales en la respuesta y la base | 20:30:54-57. Pantalla: "Evento 1, Concierto de gala: publicado." |
| CU03-E02 El evento publicado aparece en la cartelera | **Cumple.** Esperado: "General" (30.000, cupo 100) y "Preferencial" (60.000, cupo 40). Obtenido: exactamente eso, con ese evento como único publicado | 20:30:57-58. `GET /cartelera` y pantalla `/comprador` |
| CU03-E03 El evento publicado admite reservas | **Cumple.** Esperado: antes de publicar se rechaza por evento no disponible; después se crea la reserva de 2 en "General". Obtenido antes: 409 `EventoNoDisponible`, sin reservas en la base. Después: 201, reserva 1 de 2 boletas, 60000, `VIGENTE` (con el aviso de tarifa general de CU-06); el cupo baja a 98 | 20:30:50-54 y 20:30:58-31:01. API y pantalla antes; pantalla después |
| CU03-E04 Las localidades no se modifican tras publicar | **No cumple.** Esperado (spec P-05): el contrato no ofrece ninguna operación que modifique localidades **y el dominio rechaza el cambio al intentarlo directamente**. Obtenido: el contrato no ofrece ninguna (`PUT`, `PATCH` y `POST …/localidades` dan 404), pero el dominio **no rechaza nada**: sobre el evento 1 publicado, `evento.localidades[0].aforo = 200` y agregar "VIP" se ejecutan sin excepción. La base no cambia, porque `actualizar` solo guarda el estado. Ver O-01 | 20:31:07-09. Salida de [la prueba del dominio](#prueba-del-dominio-para-e04) y filas antes y después |
| CU03-E05 Publicar un evento ya publicado | **Cumple.** Esperado: error de que no está en borrador; sigue publicado y sin cambios. Obtenido: 409 `EventoNoEnBorrador`, "El evento no está en borrador: está publicado.", por la API (evento 1) y en la pantalla con una lista desactualizada (evento 2); la base no cambia. Con publicaciones simultáneas no ocurre lo mismo, ver O-02 | 20:31:02-06 |
| CU03-E06 Un evento cancelado no se publica | **No validado.** Causa: CU-04 (cancelar) no existe, así que el sistema no puede producir un evento cancelado (spec P-06). Evidencia adicional, que **no prueba la cancelación del sistema** ni cambia este resultado: en la base temporal se ejecutó `update evento set estado = 'CANCELADO' where id = 4` y la publicación se rechazó con 409 "El evento no está en borrador: está cancelado."; siguió cancelado | 20:31:09-11 |
| CU03-E07 Evento inexistente | **Cumple.** Esperado: error de evento no encontrado, sin crear ni cambiar nada. Obtenido: 404 `EventoNoEncontrado`, "No existe el evento 999999."; estados y conteos iguales antes y después | 20:31:06-07. API (la pantalla no permite elegir un evento inexistente) |
| CU03-E08 El estado se guarda | **Cumple.** Esperado: tras reiniciar, sigue publicado con sus dos localidades. Obtenido: se terminó el proceso (la API dejó de responder), se arrancó otro y la consulta devuelve las mismas filas, `PUBLICADO` | 20:31:15-19. "E08 filas iguales tras reiniciar: true" |
| CU03-E09 El organizador elige entre sus borradores | **Cumple.** Esperado: se ven los dos borradores y no el publicado. Obtenido: con 1 publicado y 2 borradores, la API y la pantalla muestran solo "Recital de piano" y "Obra de teatro". Con los datos de demostración, ningún publicado ni el cancelado aparece | 20:31:01-02 y 20:31:19-21 |
| CU03-E10 Borrador cuya fecha ya pasó (hora simulada: `2026-12-05T19:00:00.412566-05:00`) | **Cumple.** Esperado: con un borrador del 05/12/2026 a las 19:00, al adelantar el reloj a esa hora se rechaza y sigue en borrador. Obtenido: antes, a las `2026-12-04T20:30:49.412566-05:00`, estaba en la lista; tras adelantar 80951 s, 422 `EventoInvalido`, "La fecha y hora de inicio ya pasaron.", por la API y en pantalla; sigue `BORRADOR` | 20:31:11-15. `POST /demo/reloj/adelantar`, API, pantalla y base |

## Validación arquitectónica

| Verificación | Resultado | Evidencia (2026-12-04, `e091b33`) |
|---|---|---|
| Regla de dependencia | **Cumple** | Los 5 comandos de la sección 4 de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md#4-regla-de-dependencia-verificable) dan 0 líneas; `git diff --name-only HEAD -- src/backend/nucleo` vacío; `lint-imports` (desde el entorno de desarrollo sobre el clon): 4 contratos cumplidos, 0 rotos |
| ADR-001 (hexagonal) | **Cumple** | Puerto `PublicarEvento` en `nucleo/puertos/entrada/publicar_evento.py:33`; `ServicioPublicarEvento` en `nucleo/aplicacion/publicar_evento.py:15`; solo `arranque.py:261` lo crea (uno por solicitud) y `arranque.py:326` lo entrega a la API |
| ADR-002 (FastAPI) | **Cumple** | Rutas en `rutas_admin.py:55` y `:62`; `EsquemaEventoPublicado` en `esquemas.py:140`; errores traducidos solo en `errores.py:36-39` |
| ADR-003 (Angular) | **Cumple** | `publicar-evento.ts:11`: la pantalla no decide qué se publica; muestra la lista y los mensajes de la API (E05 y E10) |
| ADR-006 (persistencia) | **Cumple** | El caso de uso confirma una vez (`aplicacion/publicar_evento.py:36`); `obtener` no bloquea (`repositorios_sql.py:70`) y `actualizar` solo cambia el estado (`:76`), como dice el plan. Ver O-02 |
| ADR-007 (reloj) | **Cumple** | La hora se pide al puerto una vez por publicación (`aplicacion/publicar_evento.py:29`) y llega a `Evento.publicar(ahora)`; E10 |
| Plan, sección 3: localidades inmutables en el dominio | **No cumple** | El plan dice que, una vez publicado, las operaciones que agregan, quitan o cambian localidades lanzan una excepción de dominio. En `dominio/evento.py` no hay tales operaciones: `Localidad` (`:17`) es un `dataclass` modificable y `Evento.localidades` (`:42`) una lista |
| Convenciones de AGENTS.md | **Cumple** | `ruff check`, `ruff format --check` y `mypy src/backend` sin errores (53 archivos); ningún identificador de Python con caracteres no ASCII; sin `typing.Protocol`; `npm run lint`, `npm run build` y `prettier --check --end-of-line auto` sin errores |

Errores de la corrida: ningún error de JavaScript. El único 500 del registro del servidor es el de O-03.

## Observaciones

| ID | Observación |
|---|---|
| O-01 | **Hace fallar CU03-E04.** El dominio no protege las localidades de un evento publicado. Hoy ninguna ruta ni repositorio permite cambiarlas, así que no se puede lograr desde la API; la protección falta en el dominio (T-03-01) |
| O-02 | Fuera de los escenarios, contra P-02: con 10 publicaciones simultáneas del mismo borrador, en 4 de 5 repeticiones 5 respondieron 200 y 5 respondieron 409; en la otra, 1 y 9. El estado final es `publicado`. La publicación no bloquea la fila del evento (plan, O-01) |
| O-03 | `POST /eventos/99999999999/publicacion` responde **500** `ErrorInterno` (`NumericValueOutOfRange`) en lugar de 404. No muestra detalles internos |
| O-04 | TEC-07 (#24) sigue abierto: `cargar_datos.py` no carga ningún organizador ni eventos en borrador. Ningún escenario necesita un organizador y los borradores se registraron por la API |
| O-05 | T-03-01 está integrada (`b72bdc4`) pero sin marcar en `tasks.md` |

## Anexo: registro de la corrida

### Prueba del dominio para E04

Script temporal, fuera del repositorio, ejecutado desde la raíz del clon contra la base temporal:

```python
"""CU03-E04: intenta cambiar las localidades de un evento publicado directamente en el dominio."""
import sys
sys.path.insert(0, "src/backend")
import arranque
from adaptadores.salida.persistencia.repositorios_sql import RepositorioEventosSQL
from adaptadores.salida.persistencia.unidad_trabajo import UnidadDeTrabajoSQLAlchemy, crear_fabrica_sesiones, crear_motor
from nucleo.dominio.evento import Localidad
conf = arranque.cargar_configuracion()
unidad = UnidadDeTrabajoSQLAlchemy(crear_fabrica_sesiones(crear_motor(conf.url_base_datos)))
repo = RepositorioEventosSQL(unidad)
with unidad:
    evento = repo.obtener(1)
    print("evento 1:", evento.estado.name, [(l.nombre, l.aforo) for l in evento.localidades])
    for texto, accion in (("evento.localidades[0].aforo = 200", lambda: setattr(evento.localidades[0], "aforo", 200)),
                          ("evento.localidades.append(Localidad('VIP', 10, 90000))", lambda: evento.localidades.append(Localidad("VIP", 10, 90000)))):
        try:
            accion(); print(texto, "-> SIN excepción")
        except Exception as e:
            print(texto, "->", type(e).__name__, e)
    print("evento en memoria:", evento.estado.name, [(l.nombre, l.aforo) for l in evento.localidades])
    repo.actualizar(evento); unidad.confirmar()
    print("actualizar + confirmar ejecutados")
```

### Registro de la corrida

`PANTALLA pide` es lo que mandó Angular; `SQL:` muestra cada sentencia ejecutada con `psql` en la base temporal y su resultado. Los registros de las rutas de la API aparecen con su método.

```text
[20:30:49] backend arriba, pid 14652
[20:30:49] == base vacía
[20:30:49] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => |0|0
[20:30:49] == precondición: borrador "Concierto de gala"
[20:30:49] POST /eventos {"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":100,"precio":30000},{"nombre":"Preferencial","aforo":40,"precio":60000}]} -> 201 {"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]}
[20:30:50] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|BORRADOR|1|General|100|30000 ; 1|Concierto de gala|BORRADOR|2|Preferencial|40|60000
[20:30:50] == E03, antes de publicar
[20:30:50] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:BORRADOR|2|0
[20:30:50] POST /reservas {"localidad_id":1,"cantidad":2,"documento":"3000000999","correo":"validacion@example.com","celular":"3000000999"} -> 409 {"codigo":"EventoNoDisponible","mensaje":"El evento no está disponible para reservas."}
[20:30:53] E03-antes PANTALLA pide POST /reservas {"localidad_id":1,"cantidad":2,"documento":"3000000999","correo":"validacion@example.com","celular":"3000000999"} -> 409 {"codigo":"EventoNoDisponible","mensaje":"El evento no está disponible para reservas."}
[20:30:53] E03-antes PANTALLA muestra: Reservar boletas, localidad 1 | Cantidad de boletas | Documento | Correo | Celular | Reservar | El evento no está disponible para reservas.
[20:30:54] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:BORRADOR|2|0
[20:30:54] sin cambios: true
[20:30:54] == E01
[20:30:54] E01 PANTALLA /admin/borradores: Eventos en borrador | Evento 1: Concierto de gala | 15/12/2026, 7:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 100 $ 30.000 | Preferencial 40 $ 60.000 | Publicar evento 1
[20:30:56] E01 PANTALLA pide POST /eventos/1/publicacion  -> 200 {"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"publicado","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]}
[20:30:56] E01 PANTALLA pide GET /eventos?estado=borrador  -> 200 []
[20:30:56] E01 PANTALLA muestra: Eventos en borrador | Evento 1, Concierto de gala: publicado. | No hay eventos en borrador.
[20:30:57] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:30:57] == E02
[20:30:57] GET /cartelera  -> 200 [{"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","localidades":[{"id":1,"nombre":"General","precio":30000,"cupo_disponible":100},{"id":2,"nombre":"Preferencial","precio":60000,"cupo_disponible":40}]}]
[20:30:58] E02 PANTALLA /comprador: Cartelera | Concierto de gala | 15/12/2026, 7:00 p. m. · Auditorio Principal | Localidad Precio Cupo disponible Reserva | General $ 30.000 100 Reservar | Preferencial $ 60.000 40 Reservar
[20:30:58] == E03, después de publicar
[20:31:01] E03-despues PANTALLA pide POST /reservas {"localidad_id":1,"cantidad":2,"documento":"3000000999","correo":"validacion@example.com","celular":"3000000999"} -> 201 {"reserva_id":1,"localidad_id":1,"cantidad":2,"precio_unitario":30000,"con_descuento":false,"monto":60000,"vence_en":"2026-12-04T20:40:48.412566-05:00","aviso_tarifa_general":true}
[20:31:01] E03-despues PANTALLA muestra: Reservar boletas, localidad 1 | Reserva 1 creada. | No se pudo verificar su tipo de público: se aplicó la tarifa general. | Localidad | 1 | Cantidad | 2 | Precio unitario | $ 30.000 | Boleta con descuento | No | Monto total | $ 60.000 | La reserva vence | 04/12/2026, 8:40 p. m. | Ir a pagar
[20:31:01] SQL: select r.id, r.localidad_id, r.cantidad, r.monto, r.estado from reserva r => 1|1|2|60000|VIGENTE
[20:31:01] GET /cartelera  -> 200 [{"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","localidades":[{"id":1,"nombre":"General","precio":30000,"cupo_disponible":98},{"id":2,"nombre":"Preferencial","precio":60000,"cupo_disponible":40}]}]
[20:31:01] == E09: dos borradores y uno publicado
[20:31:01] POST /eventos {"nombre":"Recital de piano","fecha":"2026-12-18","hora_inicio":"18:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":30,"precio":15000}]} -> 201 {"id":2,"nombre":"Recital de piano","fecha":"2026-12-18","hora_inicio":"18:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":30,"precio":15000,"id":3}]}
[20:31:01] POST /eventos {"nombre":"Obra de teatro","fecha":"2026-12-22","hora_inicio":"20:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":60,"precio":25000}]} -> 201 {"id":3,"nombre":"Obra de teatro","fecha":"2026-12-22","hora_inicio":"20:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":60,"precio":25000,"id":4}]}
[20:31:02] SQL: select id, nombre, estado from evento order by id => 1|Concierto de gala|PUBLICADO ; 2|Recital de piano|BORRADOR ; 3|Obra de teatro|BORRADOR
[20:31:02] GET /eventos?estado=borrador  -> 200 [{"id":2,"nombre":"Recital de piano","fecha":"2026-12-18","hora_inicio":"18:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":30,"precio":15000,"id":3}]},{"id":3,"nombre":"Obra de teatro","fecha":"2026-12-22","hora_inicio":"20:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":60,"precio":25000,"id":4}]}]
[20:31:02] E09 PANTALLA /admin/borradores: Eventos en borrador | Evento 2: Recital de piano | 18/12/2026, 6:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 30 $ 15.000 | Publicar evento 2 | Evento 3: Obra de teatro | 22/12/2026, 8:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 60 $ 25.000 | Publicar evento 3
[20:31:02] == E05: publicar otra vez (API)
[20:31:03] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:BORRADOR,3:BORRADOR|4|1
[20:31:03] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:31:03] POST /eventos/1/publicacion  -> 409 {"codigo":"EventoNoEnBorrador","mensaje":"El evento no está en borrador: está publicado."}
[20:31:03] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:BORRADOR,3:BORRADOR|4|1
[20:31:03] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:31:03] sin cambios: true
[20:31:03] == E05: publicar desde una lista desactualizada (pantalla)
[20:31:04] E05 PANTALLA /admin/borradores: Eventos en borrador | Evento 2: Recital de piano | 18/12/2026, 6:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 30 $ 15.000 | Publicar evento 2 | Evento 3: Obra de teatro | 22/12/2026, 8:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 60 $ 25.000 | Publicar evento 3
[20:31:04] POST /eventos/2/publicacion  -> 200 {"id":2,"nombre":"Recital de piano","fecha":"2026-12-18","hora_inicio":"18:00:00","lugar":"Auditorio Principal","estado":"publicado","localidades":[{"nombre":"General","aforo":30,"precio":15000,"id":3}]}
[20:31:04] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR|4|1
[20:31:06] E05 PANTALLA pide POST /eventos/2/publicacion  -> 409 {"codigo":"EventoNoEnBorrador","mensaje":"El evento no está en borrador: está publicado."}
[20:31:06] E05 PANTALLA muestra: Eventos en borrador | El evento no está en borrador: está publicado. | Evento 2: Recital de piano | 18/12/2026, 6:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 30 $ 15.000 | Publicar evento 2 | Evento 3: Obra de teatro | 22/12/2026, 8:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 60 $ 25.000 | Publicar evento 3
[20:31:06] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR|4|1
[20:31:06] sin cambios tras el clic: true
[20:31:06] == E07
[20:31:07] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR|4|1
[20:31:07] POST /eventos/999999/publicacion  -> 404 {"codigo":"EventoNoEncontrado","mensaje":"No existe el evento 999999."}
[20:31:07] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR|4|1
[20:31:07] sin cambios: true
[20:31:07] == E04: contrato OpenAPI
[20:31:07] openapi /eventos POST,GET
[20:31:07] openapi /eventos/{evento_id}/publicacion POST
[20:31:07] openapi /cartelera GET
[20:31:07] openapi /reservas POST
[20:31:07] openapi /pagos POST
[20:31:07] openapi /demo/reloj/adelantar POST
[20:31:07] PUT /eventos/1 {"aforo":200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[20:31:07] PATCH /eventos/1 {"aforo":200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[20:31:07] POST /eventos/1/localidades {"aforo":200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[20:31:07] == E04: dominio
[20:31:07] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
evento 1: PUBLICADO [('General', 100), ('Preferencial', 40)]
evento.localidades[0].aforo = 200 -> SIN excepción
evento.localidades.append(Localidad('VIP', 10, 90000)) -> SIN excepción
evento en memoria: PUBLICADO [('General', 200), ('Preferencial', 40), ('VIP', 10)]
actualizar + confirmar ejecutados
[20:31:09] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:31:09] E04 filas en la base sin cambios: true
[20:31:09] == E06 (evidencia adicional con SQL)
[20:31:09] POST /eventos {"nombre":"Evento a cancelar","fecha":"2026-12-28","hora_inicio":"19:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":20,"precio":10000}]} -> 201 {"id":4,"nombre":"Evento a cancelar","fecha":"2026-12-28","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":20,"precio":10000,"id":5}]}
[20:31:09] POST /eventos/4/publicacion  -> 200 {"id":4,"nombre":"Evento a cancelar","fecha":"2026-12-28","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"publicado","localidades":[{"nombre":"General","aforo":20,"precio":10000,"id":5}]}
[20:31:09] SQL: update evento set estado = 'CANCELADO' where id = 4 => UPDATE 1
[20:31:10] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR,4:CANCELADO|5|1
[20:31:10] POST /eventos/4/publicacion  -> 409 {"codigo":"EventoNoEnBorrador","mensaje":"El evento no está en borrador: está cancelado."}
[20:31:10] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR,4:CANCELADO|5|1
[20:31:10] sin cambios: true
[20:31:11] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 4 order by e.id, l.id => 4|Evento a cancelar|CANCELADO|5|General|20|10000
[20:31:11] == E10
[20:31:11] POST /eventos {"nombre":"Evento que vence","fecha":"2026-12-05","hora_inicio":"19:00","lugar":"Auditorio Principal","localidades":[{"nombre":"General","aforo":50,"precio":20000}]} -> 201 {"id":5,"nombre":"Evento que vence","fecha":"2026-12-05","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":50,"precio":20000,"id":6}]}
[20:31:11] POST /demo/reloj/adelantar {"segundos":1} -> 200 {"ahora":"2026-12-04T20:30:49.412566-05:00"}
[20:31:11] hora simulada antes: 2026-12-04T20:30:49.412566-05:00
[20:31:12] E10 PANTALLA /admin/borradores: Eventos en borrador | Evento 3: Obra de teatro | 22/12/2026, 8:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 60 $ 25.000 | Publicar evento 3 | Evento 5: Evento que vence | 05/12/2026, 7:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 50 $ 20.000 | Publicar evento 5
[20:31:12] POST /demo/reloj/adelantar {"segundos":80951} -> 200 {"ahora":"2026-12-05T19:00:00.412566-05:00"}
[20:31:12] hora simulada: 2026-12-05T19:00:00.412566-05:00
[20:31:12] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR,4:CANCELADO,5:BORRADOR|6|1
[20:31:13] POST /eventos/5/publicacion  -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:31:15] E10 PANTALLA pide POST /eventos/5/publicacion  -> 422 {"codigo":"EventoInvalido","mensaje":"La fecha y hora de inicio ya pasaron."}
[20:31:15] E10 PANTALLA muestra: Eventos en borrador | La fecha y hora de inicio ya pasaron. | Evento 3: Obra de teatro | 22/12/2026, 8:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 60 $ 25.000 | Publicar evento 3 | Evento 5: Evento que vence | 05/12/2026, 7:00 p. m. · Auditorio Principal | Localidad Aforo Precio | General 50 $ 20.000 | Publicar evento 5
[20:31:15] SQL: select (select string_agg(id || ':' || estado, ',' order by id) from evento), (select count(*) from localidad), (select count(*) from reserva) => 1:PUBLICADO,2:PUBLICADO,3:BORRADOR,4:CANCELADO,5:BORRADOR|6|1
[20:31:15] sin cambios: true
[20:31:15] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 5 order by e.id, l.id => 5|Evento que vence|BORRADOR|6|General|50|20000
[20:31:15] GET /eventos?estado=borrador  -> 200 [{"id":3,"nombre":"Obra de teatro","fecha":"2026-12-22","hora_inicio":"20:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":60,"precio":25000,"id":4}]},{"id":5,"nombre":"Evento que vence","fecha":"2026-12-05","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":50,"precio":20000,"id":6}]}]
[20:31:15] == E08
[20:31:16] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:31:16] backend detenido: la API no responde
[20:31:19] backend arriba, pid 16180
[20:31:19] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[20:31:19] E08 filas iguales tras reiniciar: true
[20:31:19] GET /cartelera  -> 200 [{"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","localidades":[{"id":1,"nombre":"General","precio":30000,"cupo_disponible":98},{"id":2,"nombre":"Preferencial","precio":60000,"cupo_disponible":40}]},{"id":2,"nombre":"Recital de piano","fecha":"2026-12-18","hora_inicio":"18:00:00","lugar":"Auditorio Principal","localidades":[{"id":3,"nombre":"General","precio":15000,"cupo_disponible":30}]}]
[20:31:19] == datos de demostración (README, paso 6)
[6] Concierto de la orquesta universitaria | PUBLICADO | 2027-01-03 | General (100, $30000), Preferencial (40, $60000)
[7] Obra del grupo de teatro | PUBLICADO | 2027-01-18 | Platea (80, $25000), Balcón (30, $15005)
[8] Conferencia de arte y ciudad | PUBLICADO | 2027-02-02 | General (120, $20000), Primera fila (20, $35000)
Comprador 1000000001 | pago.aprobado@example.com | 3000000001
Comprador 1000000002 | pago.rechazado@example.com | 3000000002
Comprador 1000000003 | pago.pendiente@example.com | 3000000003
Comprador 2000000001 | estudiante@example.com | 3000000011
Comprador 2000000002 | egresado@example.com | 3000000012
Comprador 2000000003 | estudiante.egresado@example.com | 3000000013
Comprador 2000000004 | publico.general@example.com | 3000000014
Comprador 2000000005 | sin.respuesta@example.com | 3000000015
[20:31:21] SQL: select id, estado from evento order by id => 1|PUBLICADO ; 2|PUBLICADO ; 3|BORRADOR ; 4|CANCELADO ; 5|BORRADOR ; 6|PUBLICADO ; 7|PUBLICADO ; 8|PUBLICADO
[20:31:21] GET /eventos?estado=borrador  -> 200 [{"id":3,"nombre":"Obra de teatro","fecha":"2026-12-22","hora_inicio":"20:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":60,"precio":25000,"id":4}]},{"id":5,"nombre":"Evento que vence","fecha":"2026-12-05","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":50,"precio":20000,"id":6}]}]
[20:31:21] == fuera de la spec: identificador mayor que el entero de PostgreSQL
[20:31:21] POST /eventos/99999999999/publicacion  -> 500 {"codigo":"ErrorInterno","mensaje":"Ocurrió un error interno. Intente de nuevo."}
[20:31:21] == fuera de la spec: 10 publicaciones simultáneas del mismo borrador, 5 repeticiones
[20:31:22] repetición 1 evento 9 códigos: 200 409 409 409 409 409 409 409 409 409
[20:31:22] repetición 2 evento 10 códigos: 409 409 200 200 200 200 409 409 409 200
[20:31:22] repetición 3 evento 11 códigos: 200 200 200 200 409 409 409 409 409 200
[20:31:22] repetición 4 evento 12 códigos: 200 200 200 200 409 409 200 409 409 409
[20:31:22] repetición 5 evento 13 códigos: 409 200 200 200 200 409 409 409 409 200
[20:31:22] errores de JavaScript: 0
```

## Revalidación de CU03-E04 y de O-03 (2026-12-04, `7befefc`)

Autora: Mariana García. Se repitió **solo CU03-E04** y se revisó la observación O-03, después de las correcciones de los PR #178 y #179. Lo registrado sobre `e091b33` se conserva sin cambios. No se corrigió código.

**Entorno:** clon nuevo en una carpeta temporal; Windows 11, Python 3.12.5 con `requirements.txt` (FastAPI 0.165.1, uvicorn 0.55.0, SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9, Pydantic 2.14.4, opentelemetry-api 1.46.1). Backend arrancado con los pasos del [README](../../README.md#instalación-desde-cero), con PostgreSQL en un proyecto y un volumen nuevos (`-p t0306`) en el puerto 15432, porque el 5432 estaba ocupado. En `.env` solo se cambiaron las credenciales, el puerto de la base y `RELOJ=controlable`. No se usó el frontend: P-05 pide comprobar el contrato y el dominio.

| Escenario u observación | Resultado | Obtenido frente a esperado | Evidencia (2026-12-04) |
|---|---|---|---|
| CU03-E04 Las localidades no se modifican tras publicar | **Cumple** | Esperado (spec P-05): el contrato no ofrece operaciones que cambien localidades y el dominio rechaza el cambio al intentarlo directamente. Obtenido: el OpenAPI no tiene ninguna (`PUT`, `PATCH`, `DELETE` y `POST` sobre el evento y sus localidades dan 404). Sobre el evento publicado leído del repositorio, `cambiar_localidad`, `agregar_localidad`, `quitar_localidad` y reasignar `evento.localidades` (con otra tupla, con una lista vacía y con `+=`) lanzan `EventoNoEnBorrador`; asignar `aforo` lanza `FrozenInstanceError`; `append` y asignar por posición lanzan `AttributeError`. En todos, las localidades quedan igual, y las filas de la base no cambian. Como control, en un borrador las operaciones sí se permiten | 21:12:41-42 en el [registro](#registro-de-la-revalidación) |
| O-03 Identificador fuera de rango | **Resuelta** | Antes respondía 500. Ahora `99999999999` y `2147483648` dan 422 `SolicitudInvalida`; `2147483647`, el mayor admitido, y `999999` dan 404; `0` y `-1` dan 422. El OpenAPI declara el rango de 1 a 2147483647. Ningún 500 en el registro del servidor y ningún estado cambió | 21:12:42 |

**Límite observado, fuera del escenario:** `evento.estado` sigue siendo asignable. Si el código cambia a mano el estado de un evento publicado a `BORRADOR`, después puede reemplazar sus localidades (probado en memoria; la base no cambió). Ninguna ruta ni caso de uso hace esa asignación. CU03-E04 pide rechazar cambios de localidades en un evento publicado, no proteger el estado.

**Estado de los escenarios con esta revalidación:** 9 cumplen y CU03-E06 sigue **no validado** hasta que exista CU-04. Los demás escenarios no se repitieron. Con esto quedan atendidas O-01 y O-03; las demás observaciones no se revisaron.

**Arquitectura:** el punto "Plan, sección 3: localidades inmutables en el dominio", registrado como no cumplido, ahora **cumple**: `Localidad` es inmutable (`dominio/evento.py:18-19`) y `Evento` rechaza los cambios fuera de borrador (`:52`, `:61-82`). En `7befefc`, el comando de dependencia sobre `nucleo/` da 0 líneas, `lint-imports` 4 contratos cumplidos, y `ruff check`, `ruff format --check` y `mypy src/backend` pasan sin errores.

### Registro de la revalidación

Salida de un script temporal, fuera del repositorio. `SQL:` muestra cada sentencia ejecutada con `psql` en la base temporal.

```text
[2026-12-04 21:12:41] == precondición: evento de CU03-E01 publicado
[2026-12-04 21:12:41] POST /eventos {"nombre": "Concierto de gala", "fecha": "2026-12-15", "hora_inicio": "19:00", "lugar": "Auditorio Principal", "localidades": [{"nombre": "General", "aforo": 100, "precio": 30000}, {"nombre": "Preferencial", "aforo": 40, "precio": 60000}]} -> 201 {"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]}
[2026-12-04 21:12:41] POST /eventos/1/publicacion  -> 200 {"id":1,"nombre":"Concierto de gala","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"publicado","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":1},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":2}]}
[2026-12-04 21:12:41] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[2026-12-04 21:12:41] == E04: contrato OpenAPI
[2026-12-04 21:12:41] openapi /eventos POST,GET
[2026-12-04 21:12:41] openapi /eventos/{evento_id}/publicacion POST
[2026-12-04 21:12:41] openapi /cartelera GET
[2026-12-04 21:12:41] openapi /reservas POST
[2026-12-04 21:12:41] openapi /pagos POST
[2026-12-04 21:12:41] openapi /demo/reloj/adelantar POST
[2026-12-04 21:12:41] PUT /eventos/1 {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] PATCH /eventos/1 {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] DELETE /eventos/1 {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] POST /eventos/1/localidades {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] PUT /eventos/1/localidades/1 {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] DELETE /eventos/1/localidades/1 {"aforo": 200} -> 404 {"codigo":"RecursoNoEncontrado","mensaje":"El recurso pedido no existe."}
[2026-12-04 21:12:41] == E04: dominio directo, sobre el evento publicado leído del repositorio
[2026-12-04 21:12:41] antes: PUBLICADO [('General', 100, 30000), ('Preferencial', 40, 60000)]
[2026-12-04 21:12:41] evento.cambiar_localidad('General', Localidad('General', 200, 30000)) -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:41] evento.agregar_localidad(VIP) -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:41] evento.quitar_localidad('Preferencial') -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades[0].aforo = 200 -> FrozenInstanceError: cannot assign to field 'aforo' | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades.append(VIP) -> AttributeError: 'tuple' object has no attribute 'append' | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades[0] = VIP -> AttributeError: 'tuple' object has no attribute '__setitem__' | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades = (VIP,) -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades = [] -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:41] evento.localidades += (VIP,) -> EventoNoEnBorrador: El evento no está en borrador: está publicado. | localidades sin cambios: True
[2026-12-04 21:12:42] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[2026-12-04 21:12:42] filas sin cambios: True
[2026-12-04 21:12:42] == control: en un borrador las mismas operaciones sí se permiten (en memoria, sin guardar)
[2026-12-04 21:12:42] POST /eventos {"nombre": "Borrador de control", "fecha": "2026-12-15", "hora_inicio": "19:00", "lugar": "Auditorio Principal", "localidades": [{"nombre": "General", "aforo": 100, "precio": 30000}, {"nombre": "Preferencial", "aforo": 40, "precio": 60000}]} -> 201 {"id":2,"nombre":"Borrador de control","fecha":"2026-12-15","hora_inicio":"19:00:00","lugar":"Auditorio Principal","estado":"borrador","localidades":[{"nombre":"General","aforo":100,"precio":30000,"id":3},{"nombre":"Preferencial","aforo":40,"precio":60000,"id":4}]}
[2026-12-04 21:12:42] cambiar: BORRADOR [('General', 200, 30000), ('Preferencial', 40, 60000)]
[2026-12-04 21:12:42] agregar: BORRADOR [('General', 200, 30000), ('Preferencial', 40, 60000), ('VIP', 10, 90000)]
[2026-12-04 21:12:42] quitar: BORRADOR [('General', 200, 30000), ('Preferencial', 40, 60000)]
[2026-12-04 21:12:42] reemplazar: BORRADOR [('VIP', 10, 90000)]
[2026-12-04 21:12:42] == límite fuera del escenario: cambiar el estado a mano y después las localidades (en memoria)
[2026-12-04 21:12:42] evento.estado = BORRADOR y reemplazar -> SIN excepción | BORRADOR [('VIP', 10, 90000)]
[2026-12-04 21:12:42] SQL: select e.id, e.nombre, e.estado, l.id, l.nombre, l.aforo, l.precio from evento e join localidad l on l.evento_id = e.id where e.id = 1 order by e.id, l.id => 1|Concierto de gala|PUBLICADO|1|General|100|30000 ; 1|Concierto de gala|PUBLICADO|2|Preferencial|40|60000
[2026-12-04 21:12:42] filas sin cambios: True
[2026-12-04 21:12:42] == O-03: identificador fuera de rango
[2026-12-04 21:12:42] SQL: select string_agg(id || ':' || estado, ',' order by id) from evento => 1:PUBLICADO,2:BORRADOR
[2026-12-04 21:12:42] POST /eventos/99999999999/publicacion  -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: path.evento_id."}
[2026-12-04 21:12:42] POST /eventos/2147483648/publicacion  -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: path.evento_id."}
[2026-12-04 21:12:42] POST /eventos/2147483647/publicacion  -> 404 {"codigo":"EventoNoEncontrado","mensaje":"No existe el evento 2147483647."}
[2026-12-04 21:12:42] POST /eventos/999999/publicacion  -> 404 {"codigo":"EventoNoEncontrado","mensaje":"No existe el evento 999999."}
[2026-12-04 21:12:42] POST /eventos/0/publicacion  -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: path.evento_id."}
[2026-12-04 21:12:42] POST /eventos/-1/publicacion  -> 422 {"codigo":"SolicitudInvalida","mensaje":"La solicitud no es válida. Revise: path.evento_id."}
[2026-12-04 21:12:42] SQL: select string_agg(id || ':' || estado, ',' order by id) from evento => 1:PUBLICADO,2:BORRADOR
[2026-12-04 21:12:42] estados sin cambios: True
[2026-12-04 21:12:42] parámetro en el OpenAPI: {"type": "integer", "maximum": 2147483647, "minimum": 1, "title": "Evento Id"}
```

## Revalidación de CU03-E06 con CU-04 integrado (2026-12-09, `3669368`, T-03-06)

Ejecutó: Mariana García · Revisa: Bairon Vásquez · Estado: revisada por Bairon Vásquez, 09/12/2026. En la revisión se repitió el escenario sobre `65f8841` con las dos pasarelas, con el mismo resultado.

CU-04 ya existe, así que el evento cancelado lo produce el sistema y no una actualización con SQL. Los resultados anteriores no se modifican.

**Entorno:** clon limpio de `main`, PostgreSQL 17 temporal fuera del repositorio, por la API, con `PASARELA_PAGO=simulada_a` y de nuevo con `simulada_b`.

| Escenario | Resultado | Evidencia (igual en las dos corridas) |
|---|---|---|
| CU03-E06 Un evento cancelado no se publica | **Cumple** | Evento publicado con ventas, cancelado con `POST /eventos/{id}/cancelacion` (200). Después, `POST /eventos/{id}/publicacion` responde 409 `EventoNoEnBorrador`, "El evento no está en borrador: está cancelado.", y el evento sigue `CANCELADO` |

**Estado de CU-03 con esta revalidación:** los 10 escenarios cumplen. La publicación simultánea (O-02) no se revisó aquí: es T-03-07.
