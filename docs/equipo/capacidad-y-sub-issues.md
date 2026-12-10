# Capacidad y sub-issues de la iteración 1

Autora: Mariana García (gerente de planeación; tarea M8) · Equipo LasPalomas · Fecha: 27/11/2026 · Actualizado el 04/12/2026 (E-06) · Estado: histórico, corresponde a la iteración 1. La capacidad vigente está en la [planeación de la iteración 2](../ceremonias/iteracion-02/planeacion.md)

Fuentes: los `tasks.md` de [CU-01](../../specs/001-registrar-evento/tasks.md), [CU-03](../../specs/003-publicar-evento/tasks.md), [CU-05](../../specs/005-consultar-cartelera/tasks.md), [CU-06](../../specs/006-reservar-boletas/tasks.md) y [CU-07](../../specs/007-pagar-reserva/tasks.md); el tablero del proyecto; [drivers](../drivers.md) (sección 5.4) y [priorización](../priorizacion.md) (DP-01, DP-04, DP-07). Las horas son las estimaciones ajustadas que tiene el tablero (consultado el 04/12/2026).

## 1. Capacidad

El equipo declaró **7 h disponibles por persona** esta semana (21 h en total). Fórmula: (horas disponibles − 3 h de reuniones) × (1 − 20 % de imprevistos). Los imprevistos se calculan sobre lo que queda después de las reuniones.

- Bairon Vásquez: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Sergio Velásquez: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Mariana García: 7 h disponibles, menos 3 h de reuniones = 4 h; menos 0,8 h de imprevistos = 3,2 h.
- Equipo: 21 h disponibles, menos 9 h de reuniones = 12 h; menos 2,4 h de imprevistos = 9,6 h.

Decisión del 2026-12-02: se descuentan 3 h de reunión por semana (una reunión semanal de 2 h y 1 h de seguimiento). Quedó así en las [normas](normas.md).

Se comparan dos escenarios para el equipo completo, por iteración: **10 h** (la capacidad realista, 9,6 h redondeadas) y **21 h** (el máximo, si las 7 h de cada uno se dedicaran solo a construir). CU-01, CU-03 y CU-05 suman 10,5 h: no caben en 10 h y sí en 21 h. CU-06 y CU-07 suman 21,75 h y no caben en ninguno junto con los anteriores.

## 2. Sub-issues

Todos pertenecen a la iteración 1. **Ninguna tarea supera 4 h** (la mayor es de 1,5 h). Los casos de uso tienen **64 tareas, 32,25 h**; con la base técnica (T-00), la verificación en cada PR (T-08) y los entregables (E) son **81 tareas, 40,25 h**.

| Integrante | Casos de uso | T-00, T-08 y E | Total |
|---|---|---|---|
| Sergio Velásquez | 11 h | 1,5 h | 12,5 h |
| Mariana García | 10,25 h | 2,75 h | 13 h |
| Bairon Vásquez | 11 h | 3,75 h | 14,75 h |
| **Equipo** | **32,25 h** | **8 h** | **40,25 h** |

### CU-01: 5 tareas, 4 h

- **T-01-01** (#36, 0,75 h, Sergio Velásquez): Crear el dominio `Evento` y `Localidad` con sus invariantes, excepción de validación y caso de uso `RegistrarEvento`.
- **T-01-02** (#37, 1 h, Mariana García): Implementar la persistencia: modelos, mapeadores, repositorio y migración de evento y localidad, con guardado en una unidad de trabajo.
- **T-01-03** (#38, 0,75 h, Mariana García): Crear el endpoint de registro, esquemas de entrada y salida, y traducción del error de validación a HTTP.
- **T-01-04** (#39, 1 h, Bairon Vásquez): Crear el formulario de registro en `admin/` con localidades dinámicas y cliente de la API.
- **T-01-05** (#40, 0,5 h, Mariana García): Validar los escenarios y llenar `validacion.md`.

### CU-03: 5 tareas, 2,75 h

- **T-03-01** (#41, 0,5 h, Sergio Velásquez): Implementar `Evento.publicar(ahora)` con sus comprobaciones, las excepciones de dominio y el caso de uso `PublicarEvento` (publicar y listar borradores).
- **T-03-02** (#42, 0,5 h, Mariana García): Implementar el repositorio: obtener un evento por identificador, guardar su estado y listar los borradores.
- **T-03-03** (#43, 0,5 h, Mariana García): Crear los endpoints de publicación y de la lista de borradores, esquemas y traducción de errores a HTTP.
- **T-03-04** (#44, 0,75 h, Bairon Vásquez): Crear la pantalla de borradores con la acción de publicar en `admin/` y cliente de la API.
- **T-03-05** (#45, 0,5 h, Mariana García): Validar los escenarios y llenar `validacion.md`.

### CU-05: 10 tareas, 3,75 h

- **T-05-01** (#46, 0,25 h, Sergio Velásquez): Definir el puerto de entrada `ConsultarCartelera` con sus DTO.
- **T-05-02** (#47, 0,25 h, Sergio Velásquez): Definir los métodos de repositorio de eventos publicados y `contar_boletas_ocupadas`.
- **T-05-03** (#102, 0,5 h, Sergio Velásquez): Implementar `ServicioConsultarCartelera`: hora del Reloj, venta abierta, cupo y orden.
- **T-05-04** (#103, 0,75 h, Mariana García): Implementar los repositorios de eventos publicados y conteos de cupo, sin bloqueos.
- **T-05-05** (#48, 0,25 h, Mariana García): Crear los esquemas de respuesta de la cartelera.
- **T-05-06** (#104, 0,25 h, Mariana García): Crear el endpoint de cartelera.
- **T-05-07** (#49, 0,25 h, Bairon Vásquez): Entregar `ServicioConsultarCartelera` a la API.
- **T-05-08** (#105, 0,25 h, Bairon Vásquez): Crear el cliente de la API para la cartelera.
- **T-05-09** (#106, 0,5 h, Bairon Vásquez): Crear el componente de cartelera, con el mensaje de lista vacía.
- **T-05-10** (#50, 0,5 h, Bairon Vásquez): Validar los escenarios y llenar `validacion.md`.

### CU-06: 21 tareas, 12 h

- **T-06-01** (#52, 0,25 h, Sergio Velásquez): Crear el dominio `Comprador` y `TipoPublico`.
- **T-06-02** (#107, 0,75 h, Sergio Velásquez): Agregar `Localidad.cupo_disponible`, `Evento.venta_abierta(ahora)` y estado `PUBLICADO`.
- **T-06-03** (#53, 1 h, Sergio Velásquez): Crear el dominio `Reserva`: cantidad de 1 a 4, vigencia, descuento y monto redondeado.
- **T-06-04** (#108, 0,25 h, Sergio Velásquez): Crear las excepciones de dominio de CU-06.
- **T-06-05** (#54, 0,25 h, Sergio Velásquez): Definir el puerto de salida `ConsultaSIA`.
- **T-06-06** (#109, 0,25 h, Sergio Velásquez): Definir los métodos de repositorio de la reserva.
- **T-06-07** (#110, 0,25 h, Sergio Velásquez): Definir el puerto de entrada `ReservarBoletas` con sus DTO.
- **T-06-08** (#55, 1,5 h, Sergio Velásquez): Implementar `ServicioReservarBoletas`: SIA, bloqueos, máximo de 4, cupo y aviso de tarifa.
- **T-06-09** (#56, 0,5 h, Mariana García): Crear los modelos de comprador y reserva.
- **T-06-10** (#111, 0,25 h, Mariana García): Crear la migración de comprador y reserva con el `CHECK` de 1 a 4 boletas.
- **T-06-11** (#112, 0,25 h, Mariana García): Implementar el mapeo dominio ↔ modelos de comprador y reserva.
- **T-06-12** (#113, 1 h, Mariana García): Implementar los repositorios con bloqueo (`with_for_update`) y conteos con `ahora`.
- **T-06-13** (#57, 0,75 h, Bairon Vásquez): Implementar el adaptador `SIASimulado`.
- **T-06-14** (#71, 0,25 h, Bairon Vásquez): Crear los datos del SIA simulado.
- **T-06-15** (#114, 0,25 h, Bairon Vásquez): Conectar `ConsultaSIA` según `SIA` y entregar `ServicioReservarBoletas` a la API.
- **T-06-16** (#58, 0,25 h, Mariana García): Crear los esquemas de la solicitud y la respuesta de reserva.
- **T-06-17** (#115, 0,25 h, Mariana García): Implementar la traducción de las excepciones de CU-06 a HTTP.
- **T-06-18** (#116, 0,5 h, Mariana García): Crear el endpoint de reserva.
- **T-06-19** (#59, 1,5 h, Bairon Vásquez): Crear el componente del formulario de reserva con el cliente de la API.
- **T-06-20** (#117, 0,25 h, Bairon Vásquez): Crear los compradores de prueba del SIA simulado y uno de público general.
- **T-06-21** (#61, 1,5 h, Sergio Velásquez): Validar los escenarios, incluida la concurrencia, y llenar `validacion.md`.

### CU-07: 23 tareas, 9,75 h

- **T-07-01** (#62, 0,25 h, Sergio Velásquez): Crear el dominio `Pago` con sus estados, `esta_activo()`, `SolicitudPago` y `ResultadoPago`.
- **T-07-02** (#118, 0,25 h, Sergio Velásquez): Agregar `Reserva.confirmar()`.
- **T-07-03** (#119, 0,25 h, Sergio Velásquez): Crear las excepciones de dominio del pago.
- **T-07-04** (#65, 0,25 h, Sergio Velásquez): Definir el puerto de salida `PasarelaPago` con `iniciar_pago`.
- **T-07-05** (#64, 0,25 h, Sergio Velásquez): Definir los métodos de repositorio del pago y bloqueo de la reserva.
- **T-07-06** (#63, 0,25 h, Sergio Velásquez): Definir el puerto de entrada `PagarReserva` con sus DTO.
- **T-07-07** (#120, 1,25 h, Sergio Velásquez): Implementar `ServicioPagarReserva`: validaciones, dos transacciones y resultado.
- **T-07-08** (#121, 0,25 h, Mariana García): Crear el modelo del pago.
- **T-07-09** (#122, 0,25 h, Mariana García): Crear la migración del pago con el índice único parcial.
- **T-07-10** (#123, 0,25 h, Mariana García): Implementar el mapeo dominio ↔ modelo del pago.
- **T-07-11** (#124, 0,5 h, Mariana García): Implementar el repositorio de pagos y bloqueos, y traducir el índice único a excepción.
- **T-07-12** (#125, 0,75 h, Bairon Vásquez): Implementar el adaptador `PasarelaSimuladaA`.
- **T-07-13** (#69, 0,25 h, Bairon Vásquez): Crear el archivo de respuestas de la pasarela A.
- **T-07-14** (#66, 0,5 h, Bairon Vásquez): Implementar el adaptador `PasarelaSimuladaB`: igual que A, con referencia `B-`.
- **T-07-15** (#126, 0,25 h, Bairon Vásquez): Crear el archivo de respuestas de la pasarela B, con los mismos documentos que A.
- **T-07-16** (#67, 0,25 h, Mariana García): Crear los esquemas de la solicitud y la respuesta del pago.
- **T-07-17** (#127, 0,25 h, Mariana García): Implementar la traducción de las excepciones del pago a HTTP.
- **T-07-18** (#128, 0,5 h, Mariana García): Crear el endpoint de pago.
- **T-07-19** (#129, 0,25 h, Bairon Vásquez): Conectar `PasarelaPago` según `PASARELA_PAGO` y entregar `ServicioPagarReserva` a la API.
- **T-07-20** (#68, 0,25 h, Bairon Vásquez): Crear el cliente de la API para pagar.
- **T-07-21** (#130, 1,25 h, Bairon Vásquez): Crear el componente de pago: resumen, resultado y errores.
- **T-07-22** (#131, 0,25 h, Bairon Vásquez): Crear los compradores de prueba con los documentos de los archivos de respuestas.
- **T-07-23** (#70, 1 h, Bairon Vásquez): Validar los escenarios y llenar `validacion.md`.

### Base técnica (T-00): 10 tareas, 4,5 h

- **T-00-01** (#85, 0,25 h, Sergio Velásquez): Crear la estructura hexagonal del backend.
- **T-00-02** (#86, 0,5 h, Sergio Velásquez): Definir los puertos de salida base y la excepción raíz.
- **T-00-03** (#87, 0,5 h, Bairon Vásquez): Crear arranque.py con la lectura del .env y la raíz de composición.
- **T-00-04** (#88, 0,5 h, Bairon Vásquez): Crear RelojSistema y RelojControlable.
- **T-00-05** (#89, 0,5 h, Mariana García): Configurar Docker Compose y Alembic.
- **T-00-06** (#90, 0,5 h, Mariana García): Crear el motor, la sesión y la UnidadDeTrabajo de SQLAlchemy.
- **T-00-07** (#91, 0,5 h, Mariana García): Crear la aplicación FastAPI base con CORS y traductor de errores.
- **T-00-08** (#92, 0,25 h, Mariana García): Crear las rutas_demo para adelantar el reloj.
- **T-00-09** (#93, 0,5 h, Bairon Vásquez): Crear el proyecto Angular base con admin/ y comprador/.
- **T-00-10** (#94, 0,5 h, Bairon Vásquez): Crear el script cargar_datos.py base con eventos de prueba.

### Verificación de la regla de dependencia (T-08): 1 tareas, 1 h

- **T-08-01** (#79, 1 h, Bairon Vásquez): Verificación automática de la regla de dependencia en cada PR.

### Entregables (E): 6 tareas, 2,5 h

- **E-01** (#95, 0,25 h, Sergio Velásquez): Aceptar ADR-001.
- **E-02** (#96, 0,5 h, Sergio Velásquez): Revisar y completar las secuencias de CU-06 y CU-07 en las vistas.
- **E-03** (#97, 0,25 h, Bairon Vásquez): Crear el acta de planeación de la iteración 2.
- **E-04** (#98, 0,5 h, Bairon Vásquez): Probar el README desde cero y preparar la demo.
- **E-05** (#99, 0,5 h, Mariana García): Crear el acta de retrospectiva de la iteración 1 y consolidar USO_IA.md.
- **E-06** (#100, 0,5 h, Mariana García): Actualizar estimaciones, iteraciones y tasks.md.

## 3. Carga frente a la capacidad

- **Sergio Velásquez:** carga de 12,5 h frente a 3,2 h de capacidad (−9,3 h, 3,9 veces la capacidad).
- **Mariana García:** carga de 13 h frente a 3,2 h de capacidad (−9,8 h, 4,1 veces la capacidad).
- **Bairon Vásquez:** carga de 14,75 h frente a 3,2 h de capacidad (−11,55 h, 4,6 veces la capacidad).
- **Equipo:** carga de 40,25 h frente a 9,6 h de capacidad (−30,65 h, 4,2 veces la capacidad).

**La carga supera la capacidad en las tres personas y en el total.**

## 4. Qué ítem sale

Con las reglas dadas (nunca el núcleo, CU-06 ni CU-07), **ningún recorte es suficiente**:

- CU-06 y CU-07 suman 21,75 h, 2,3 veces la capacidad del equipo (9,6 h). Con esos dos intocables, ya se supera.
- CU-01, CU-03 y CU-05 son los únicos ítems que podrían salir, y por el orden del backlog saldría primero CU-05, luego CU-03 y luego CU-01. Pero CU-06 depende de CU-05, CU-05 de CU-03 y CU-03 de CU-01 ([drivers](../drivers.md), sección 5.4). Quitarlos deja sin evento publicado ni cartelera a CU-06 y CU-07.

Por eso **no se propone sacar ningún ítem**: el problema es la capacidad, no el alcance. Las opciones son:

- **A. Dedicar las 7 h de cada uno a construir** (escenario de 21 h). Las reuniones y los imprevistos quedarían por fuera de esas horas. *Efecto:* no alcanza: 21 h frente a 40,25 h.
- **B. Horas necesarias con 3 h de reuniones.** Cada persona necesita disponibles: carga ÷ 0,8 + 3 h. *Efecto:* Sergio 18,6 h, Mariana 19,2 h, Bairon 21,4 h.
- **C. Mantener 7 h por persona.** *Efecto:* la iteración 1 no puede entregar todo. Hay que llevarlo al docente: es la pregunta 2 de [priorización](../priorizacion.md), sobre aceptar casos de uso sin construir y registrarlos como deuda técnica.
- **D. Reducir las estimaciones.** *Efecto:* ya se ajustaron en el tablero; los casos de uso suman 32,25 h frente a las 29 h de CU-01, 03, 05, 06 y 07 en [drivers](../drivers.md) (6 + 2 + 3 + 10 + 8), todavía 3,4 veces la capacidad.

## 5. Decisiones y pendientes

- **Decidido:** se mantienen las 7 h por persona; si alguien declara otras, se cambia el dato de la sección 1 y se recalcula.
- **Decidido:** se descuentan 3 h de reuniones (sección 1).
- **Hecho:** los issues técnicos quedaron descompuestos y estimados en las tareas T-00 y T-08.
- **Pendiente:** registrar las horas reales (ver la [retrospectiva](../ceremonias/iteracion-01/retrospectiva.md)).
