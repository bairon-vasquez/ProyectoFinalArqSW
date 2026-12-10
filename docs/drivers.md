# Drivers de arquitectura: sistema de boletería para los eventos culturales de la universidad

Autor: Sergio Velásquez (gerente de desarrollo) · Equipo LasPalomas · 27/11/2026, actualizado el 09/12/2026

Los drivers salen del enunciado y de la [visión](vision.md). Los objetivos (OB), restricciones (RT), supuestos (S) y riesgos (R) usan los mismos números que allá.

## 1. Casos de uso

### 1.1 Reglas de negocio de referencia

Son las reglas del enunciado, sin cambios de fondo, numeradas para poder citarlas.

- **RN-01.** Un evento tiene nombre, fecha, hora de inicio, lugar y una o varias localidades, cada una con su aforo y su precio en pesos.
- **RN-02.** El evento se registra en borrador. Solo cuando se publica aparece en la cartelera y admite reservas, y desde ahí sus localidades no cambian.
- **RN-03.** Cupo disponible = aforo − boletas pagadas − boletas en reservas vigentes. Nunca se reserva ni se vende por encima.
- **RN-04.** El comprador se identifica con documento, correo y celular, sin contraseña. Máximo 4 boletas por evento, sumando reservas vigentes y pagadas.
- **RN-05.** Una reserva es de un evento y una localidad, con 1 a 4 boletas. Si el pago no se confirma en 10 minutos, aunque esté pendiente, vence y libera el cupo.
- **RN-06.** Un pago queda aprobado, rechazado o pendiente. Si lo rechazan, la reserva sigue vigente y se puede reintentar. Si está pendiente, no se puede volver a pagar esa reserva.
- **RN-07.** Si la confirmación llega con la reserva vencida, se confirma si todavía hay cupo. Si no lo hay, o llega después de la hora de inicio, se reembolsa y se avisa.
- **RN-08.** Al confirmarse el pago se emite una boleta por cupo, con código único, aleatorio y no consecutivo, y su QR. El comprador la recibe por notificación.
- **RN-09.** Tarifa según el SIA: 50 % estudiante, 30 % egresado, el mayor si es ambos. Solo para una boleta por evento, la del propio comprador.
- **RN-10.** Si se cancela un evento, sale de la cartelera, se anulan las reservas vigentes, se reembolsan las boletas pagadas por el mismo medio y se avisa a cada comprador.
- **RN-11.** Desde la hora de inicio no se aceptan reservas ni pagos para el evento.

### 1.2 Catálogo

Este catálogo se deja en tabla porque el enunciado pide la columna "Se especifica en".

| ID | Caso de uso | Actor | ¿Primario? | De dónde sale | Se especifica en |
|---|---|---|---|---|---|
| CU-01 | Registrar evento en borrador con sus localidades | Organizador | No | RN-01, RN-02. Base de todos los demás | [001](../specs/001-registrar-evento/spec.md) |
| CU-02 | Editar evento en borrador | Organizador | No | RN-02 y S-08: las localidades solo se bloquean al publicar | [002](../specs/002-editar-evento/spec.md) |
| CU-03 | Publicar evento | Organizador | No | RN-02: sin publicar no hay cartelera ni reservas | [003](../specs/003-publicar-evento/spec.md) |
| CU-04 | Cancelar evento | Organizador | **Sí** | RN-10, S-11. Anula reservas, reembolsa y avisa | [004](../specs/004-cancelar-evento/spec.md) |
| CU-05 | Consultar cartelera | Comprador | No | RN-02: solo eventos publicados y no cancelados, con cupo por localidad (RN-03) | [005](../specs/005-consultar-cartelera/spec.md) |
| CU-06 | Reservar boletas | Comprador (usa el SIA) | **Sí** | RN-03, RN-04, RN-05, RN-09, RN-11, S-05, S-10. Identifica al comprador, calcula la tarifa y aparta el cupo | [006](../specs/006-reservar-boletas/spec.md) |
| CU-07 | Pagar reserva | Comprador (usa la pasarela) | **Sí** | RN-06, RN-11. Aprobado, rechazado o pendiente | [007](../specs/007-pagar-reserva/spec.md) |
| CU-08 | Emitir y enviar boletas con QR | Sistema, al confirmarse el pago (usa la mensajería) | **Sí** | RN-08 | [008](../specs/008-emitir-boletas/spec.md) |
| CU-09 | Vencer reservas sin pago confirmado | Sistema, por el reloj | **Sí** | RN-05, RN-03: libera el cupo a los 10 minutos | [009](../specs/009-vencer-reservas/spec.md) |
| CU-10 | Procesar la confirmación de la pasarela | Pasarela de pago | **Sí** | RN-06, RN-07, RN-11, S-11, S-12. Incluye la confirmación tardía y el reembolso automático | [010](../specs/010-procesar-confirmacion/spec.md) |
| CU-11 | Consultar el estado de la reserva y del pago | Comprador | No | RN-06: quien tiene un pago pendiente necesita verlo | [011](../specs/011-consultar-estado-reserva/spec.md) |
| CU-12 | Acceder a la parte de administración | Organizador | No | S-03 y [ADR-008](adr/ADR-008-acceso-organizador.md): una clave de administración única en el `.env`; no hay organizador que cargar | [012](../specs/012-acceso-administracion/spec.md) |

### 1.3 Casos de uso primarios

Miramos cinco cosas: importancia para el negocio, complejidad técnica, frecuencia, riesgo y si depende de un atributo de calidad crítico.

**CU-06 Reservar boletas**
- Importancia: es el inicio de toda venta (OB-02).
- Complejidad: concurrencia sobre el cupo, límite de 4 por evento y tarifa con el SIA.
- Frecuencia: es lo que más hace el comprador.
- Riesgo: sobreventa (R-03).
- Atributo crítico: que el cupo sea correcto (EAC-03, OB-01).

**CU-07 Pagar reserva**
- Importancia: sin pago no hay venta electrónica (OB-02).
- Complejidad: tres resultados, bloqueo del reintento con pago pendiente y cierre de la venta.
- Frecuencia: una o más veces por reserva, si hay rechazos.
- Riesgo: doble pago (R-04).
- Atributo crítico: poder cambiar de pasarela (EAC-01, OB-03).

**CU-10 Procesar la confirmación**
- Importancia: decide si el comprador recibe boletas o su dinero.
- Complejidad: llega por fuera del flujo del comprador, quizá con la reserva vencida.
- Frecuencia: una por cada pago pendiente.
- Riesgo: confirmación tardía (R-04).
- Atributo crítico: tolerancia a fallos (EAC-05, OB-01, OB-04).

**CU-09 Vencer reservas**
- Importancia: sin vencimiento el cupo queda bloqueado (OB-04).
- Complejidad: depende del tiempo, que solo llega por el puerto Reloj (RT-04).
- Frecuencia: cada reserva que no se paga.
- Riesgo: R-03 y R-04.
- Atributo crítico: poder probarlo con el reloj controlable (EAC-04, OB-04).

**CU-08 Emitir y enviar boletas**
- Importancia: es lo que el comprador recibe (OB-02).
- Complejidad: código aleatorio no consecutivo, imagen QR y envío por mensajería.
- Frecuencia: una por cada pago confirmado.
- Riesgo: que la mensajería funcione distinto a lo supuesto (R-05).
- Atributo crítico: poder cambiar la mensajería y que el código no se pueda adivinar (EAC-02, EAC-07, OB-03).

**CU-04 Cancelar evento**
- Importancia: protege al comprador cuando el evento no se hace.
- Complejidad: reembolso masivo, anulación de reservas y aviso a cada comprador.
- Frecuencia: baja.
- Riesgo: toca pasarela y mensajería a la vez (R-05).
- Atributo crítico: modificabilidad (EAC-01, EAC-02) y consistencia (OB-01).

CU-01, CU-03 y CU-05 son imprescindibles pero no primarios: registran y consultan datos, sin concurrencia ni sistemas externos.

## 2. Escenarios de atributos de calidad

Usamos los atributos de ISO/IEC 25010. Las medidas que no salen del enunciado dicen *propuesta del equipo*.

### EAC-01. Mantenibilidad (modificabilidad): cambiar la pasarela de pago

- **Fuente:** la universidad decide cambiar de proveedor.
- **Estímulo:** se pide usar otra pasarela.
- **Artefacto:** adaptador de la pasarela, raíz de composición y `.env`.
- **Entorno:** en desarrollo, desde la versión v0.1.
- **Respuesta:** entre dos pasarelas ya hechas se cambia solo una variable del `.env`. Para una nueva se agrega un adaptador que cumpla el puerto de pago.
- **Medida:** cambio entre pasarelas existentes, **0 archivos de código** editados. Pasarela nueva, **0 archivos** del núcleo en `git diff`.

**En la práctica:** se cambia la variable de la pasarela, se reinicia y el pago funciona con la otra, sin editar código. Al agregar una pasarela nueva, en el `git diff` no aparece nada del dominio ni de los casos de uso.

**Traza:** OB-03, RT-05 · CU-07, CU-10, CU-04.

### EAC-02. Mantenibilidad (modificabilidad): cambiar el servicio de mensajería

- **Fuente:** la universidad.
- **Estímulo:** se pide usar otro servicio de mensajería.
- **Artefacto:** adaptador de mensajería, raíz de composición y `.env`.
- **Entorno:** en desarrollo, v1.0.
- **Respuesta:** las boletas con QR y los avisos de reembolso salen por el nuevo servicio.
- **Medida:** cambio entre servicios existentes, **0 archivos de código** editados. Servicio nuevo, **0 archivos** del núcleo en `git diff`.

**En la práctica:** se cambia la variable de mensajería y, tras un pago aprobado, las boletas salen por el otro servicio (en el simulado, a la consola o al archivo), sin tocar el núcleo.

**Traza:** OB-03, RT-05 · CU-08, CU-04, CU-10.

### EAC-03. Adecuación funcional (corrección funcional): integridad del cupo con reservas simultáneas

- **Fuente:** varios compradores.
- **Estímulo:** K reservas simultáneas sobre una localidad con cupo C, con K mayor que C.
- **Artefacto:** caso de uso de reserva y adaptador de persistencia.
- **Entorno:** operación normal, evento publicado y sin empezar.
- **Respuesta:** se aceptan reservas hasta agotar el cupo y las demás reciben "cupo agotado".
- **Medida:** reservadas + pagadas ≤ aforo en el **100 %** de las ejecuciones, con **0** sobreventas. La prueba usa C = 1 y K = 10, cinco veces (*propuesta del equipo*, porque el enunciado no da cifra: S-02).

**En la práctica:** diez compradores piden a la vez el último puesto. Uno lo consigue, nueve reciben "cupo agotado" y la base nunca muestra cupo negativo.

**Traza:** OB-01, R-03, S-02 · CU-06, CU-10.

### EAC-04. Mantenibilidad (capacidad de ser probado): vencimiento y cierre con reloj controlable

- **Fuente:** quien valida del equipo, o el docente en la demostración.
- **Estímulo:** se adelanta el reloj controlable.
- **Artefacto:** puerto Reloj, reloj controlable y casos de uso de reserva, pago y vencimiento.
- **Entorno:** demostración, con el reloj controlable elegido en el `.env`.
- **Respuesta:** la reserva vence y libera el cupo, y a la hora de inicio se rechazan reservas y pagos.
- **Medida:** una reserva creada en t0 sigue vigente en t0 + 9:59 y está vencida en t0 + 10:00. A la hora de inicio se rechaza el **100 %** de los intentos. Ninguna prueba espera más de 1 minuto real. El límite y el minuto son *propuesta del equipo*.

**En la práctica:** se crea una reserva, se adelanta el reloj 10 minutos y la cartelera muestra el cupo libre. Luego se adelanta hasta la hora de inicio y ya no deja reservar. Todo sin esperar.

**Traza:** OB-04, RT-04, S-14 · CU-09, CU-06, CU-07.

### EAC-05. Fiabilidad (tolerancia a fallos): pago pendiente y confirmación tardía

- **Fuente:** la pasarela de pago.
- **Estímulo:** responde "pendiente" y confirma cuando la reserva ya venció.
- **Artefacto:** casos de uso de pago y de confirmación, y adaptador de la pasarela.
- **Entorno:** operación normal, con la pasarela simulada respondiendo "pendiente".
- **Respuesta:** mientras está pendiente no deja pagar de nuevo. Cuando confirma tarde, se confirma si hay cupo; se reembolsa y avisa si no lo hay, si ya empezó el evento, si fue cancelado (S-11) o si el comprador pasaría de 4 boletas (S-12).
- **Medida:** **0** reservas pagadas dos veces. Los **5 de 5** casos de confirmación tardía (con cupo, sin cupo, tras la hora de inicio, evento cancelado y más de 4 boletas) dan el resultado esperado.

**En la práctica:** un pago queda pendiente y el sistema no deja pagar otra vez. La reserva vence, otra persona toma el cupo y después la pasarela aprueba el primer pago: el sistema lo reembolsa y avisa.

**Traza:** OB-01, OB-04, R-04 · CU-07, CU-10.

### EAC-06. Compatibilidad (interoperabilidad): SIA no disponible

- **Fuente:** el SIA.
- **Estímulo:** no responde o no encuentra el documento.
- **Artefacto:** adaptador del SIA y caso de uso de reserva.
- **Entorno:** operación normal, con el SIA simulado sin responder.
- **Respuesta:** se cobra la tarifa de público general y se avisa antes de pagar (S-05, validado con el docente).
- **Medida:** el **100 %** de las reservas sigue sin error y el aviso aparece en la pantalla de pago en el **100 %** de los casos.

**En la práctica:** un estudiante reserva cuando el SIA no responde. Ve el precio completo y un aviso de que no se pudo verificar su tipo de público, y decide si paga.

**Traza:** OB-05, R-05, S-05 · CU-06.

### EAC-07. Seguridad (integridad): códigos de boleta no predecibles

- **Fuente:** alguien que quiera falsificar una boleta.
- **Estímulo:** conoce un código válido e intenta deducir otro.
- **Artefacto:** generación de códigos al emitir boletas.
- **Entorno:** operación normal.
- **Respuesta:** cada código es único, aleatorio y no consecutivo (RN-08).
- **Medida:** en 100 boletas emitidas (*propuesta del equipo*), **0** códigos repetidos y **0** pares seguidos con códigos consecutivos.

**En la práctica:** después de emitir las boletas de demostración, una consulta a la tabla no encuentra códigos repetidos ni consecutivos.

**Traza:** OB-02 · CU-08.

## 3. Restricciones

Son las mismas de la [visión](vision.md). Aquí agregamos qué implica cada una. Todas vienen del docente; son técnicas salvo las que se indican.

- **RT-01.** Estilo hexagonal o Clean Architecture, justificado en un ADR que compare los dos frente a los drivers. Se propone en la semana 0 y se acepta en la iteración 1. Proponemos hexagonal en el [ADR-001](adr/ADR-001-estilo-arquitectonico.md).
  *Implica:* define las carpetas (núcleo, puertos y adaptadores) y la vista de desarrollo.
- **RT-02.** El núcleo (dominio y casos de uso) no depende de frameworks, base de datos, web ni proveedores. Solo habla por puertos y ningún archivo del núcleo importa un adaptador.
  *Implica:* FastAPI, Pydantic y SQLAlchemy quedan en los adaptadores ([ADR-002](adr/ADR-002-backend.md), [ADR-004](adr/ADR-004-base-de-datos.md)) y hace falta una raíz de composición fuera del núcleo.
- **RT-03.** Base de datos relacional, justificada en el ADR de persistencia.
  *Implica:* PostgreSQL ([ADR-004](adr/ADR-004-base-de-datos.md)) y puertos de repositorio en el núcleo.
- **RT-04.** El tiempo es un puerto, con un reloj del sistema y uno controlable.
  *Implica:* ningún caso de uso lee la hora directamente y hay dos relojes elegibles por `.env`.
- **RT-05.** La pasarela y la mensajería se cambian por configuración, sin editar código y sin que cambie ningún archivo del núcleo en Git.
  *Implica:* puertos de pago y notificación, y selección del adaptador por `.env`.
- **RT-06.** Interfaz web con pantallas de administración y de usuario sobre el mismo núcleo. Una API sola no basta.
  *Implica:* Angular con `admin/` y `comprador/` sobre una API REST ([ADR-003](adr/ADR-003-frontend.md)).
- **RT-07** (de proceso). Cada tecnología (backend, frontend, base de datos, pasarelas y persistencia) se justifica en un ADR.
  *Implica:* los ADR-001 a ADR-004 y los de integración y persistencia.
- **RT-08** (de proceso). SDD con agente de IA, cuatro archivos por caso de uso y revisión humana ([AGENTS](../AGENTS.md)).
  *Implica:* cada `plan.md` cita los ADR y los puertos y adaptadores que usa.
- **RT-09** (de proceso). Roles TSPi, tablero en GitHub Projects, pull requests revisados por otra persona y actas.
  *Implica:* la lista de verificación de cada pull request incluye la regla de dependencia.
- **RT-10** (de plazo). Semana 0 hasta el 27/11/2026; iteración 1 del 28/11 al 04/12 (v0.1); iteración 2 del 05/12 al 11/12 (v1.0). La v1.0 debe existir un día antes de la sustentación.
  *Implica:* limita cuánto se alcanza a construir (sección 5.4).
- **RT-11.** Clean Code y SOLID, script de datos de demostración y un README para instalar y ejecutar desde cero.
  *Implica:* puertos pequeños y separados, `docker-compose` y un script de datos con el SIA simulado.

## 4. Preocupaciones arquitectónicas

- **PA-01. Estructura general.** Elegir entre hexagonal y Clean, definir las carpetas y dónde va la raíz de composición. Es lo que más pesa en la nota (RT-01, RT-02). Se decide en el [ADR-001](adr/ADR-001-estilo-arquitectonico.md).
- **PA-02. Concurrencia sobre el cupo.** Cómo bloquear o restringir en la base, y cómo el caso de uso pide el cupo sin saber SQL. Sin esto hay sobreventa (OB-01, EAC-03). Se decide en el [ADR-006](adr/ADR-006-persistencia.md).
- **PA-03. Fallas con la pasarela.** Cómo es el puerto de pago, cómo llega la confirmación y cómo se evita el doble pago. Aquí se puede perder plata o cupo (R-04, EAC-05). Se decide en el [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md).
- **PA-04. Configuración de adaptadores.** Nombres de las variables del `.env`, cómo se elige cada adaptador y qué pasa si falta una variable. Permite comprobar el cambio sin editar código (RT-05, EAC-01, EAC-02).
- **PA-05. Comprador sin contraseña.** Qué dato lo identifica (S-10) y qué hacer si el mismo documento llega con otro correo o celular. Afecta el límite de 4 boletas (RN-04) y el descuento (RN-09).
- **PA-06. Comunicación entre Angular y la API.** Contrato OpenAPI, formato de los errores, CORS y entrega del QR. El frontend no tiene reglas y los errores deben llegar claros al comprador.
- **PA-07. Cuándo vencen las reservas.** Tarea periódica, revisión al consultar o ambas, y cómo funciona con el reloj controlable (OB-04, EAC-04). Opciones en el [ADR-007](adr/ADR-007-reloj-como-puerto.md).
- **PA-08. Acceso del organizador.** Algo mínimo para proteger la administración (S-03); sin eso cualquiera publica o cancela.
- **PA-09. Código de boleta y QR.** De dónde sale la aleatoriedad, cómo garantiza la base que no se repita y dónde se genera la imagen. La librería de QR no puede entrar al núcleo (RN-08, EAC-07, RT-02).

El ADR-005 resuelve PA-03 y PA-04, el ADR-006 PA-02 y el ADR-007 PA-07. El [ADR-008](adr/ADR-008-acceso-organizador.md) resuelve PA-08: una clave de administración única en el `.env`.

## 5. Matriz de priorización

La dificultad es la valoración técnica de Sergio. Las posiciones de la matriz salen de los puntajes de 5.1 y no de una estimación a ojo.

### 5.1 Criterios y puntajes

**Importancia:** un punto por cada sí. Es alta con 2 o más.
- I1: ¿es necesario para vender de punta a punta (OB-02)?
- I2: ¿sostiene otro objetivo (OB-01, OB-03, OB-04, OB-05)?
- I3: ¿sale de una regla del enunciado y no de un supuesto?
- I4: ¿el enunciado lo sugiere para la iteración 1?

**Dificultad:** un punto por cada sí. Es alta con 3 o más.
- D1: ¿compite por el cupo con otras operaciones?
- D2: ¿usa un sistema externo?
- D3: ¿depende del tiempo?
- D4: ¿lo dispara algo distinto del usuario o termina después?
- D5: ¿cambia varias entidades en una misma transacción?

**Puntajes:**
- **CU-01 Registrar evento:** importancia 3, alta (I1, I3, I4). Dificultad 0, baja. Cuadrante 2.
- **CU-02 Editar borrador:** importancia 0, baja. Dificultad 0, baja. Cuadrante 3.
- **CU-03 Publicar evento:** importancia 3, alta (I1, I3, I4). Dificultad 0, baja. Cuadrante 2.
- **CU-04 Cancelar evento:** importancia 2, alta (I2, I3). Dificultad 4, alta (D1, D2, D4, D5). Cuadrante 1.
- **CU-05 Consultar cartelera:** importancia 3, alta (I1, I3, I4). Dificultad 1, baja (D3). Cuadrante 2.
- **CU-06 Reservar boletas:** importancia 4, alta (I1 a I4). Dificultad 4, alta (D1, D2, D3, D5). Cuadrante 1.
- **CU-07 Pagar reserva:** importancia 4, alta (I1 a I4). Dificultad 4, alta (D2, D3, D4, D5). Cuadrante 1.
- **CU-08 Emitir y enviar boletas:** importancia 3, alta (I1, I2, I3). Dificultad 2, baja (D2, D4). Cuadrante 2.
- **CU-09 Vencer reservas:** importancia 2, alta (I2, I3). Dificultad 3, alta (D1, D3, D4). Cuadrante 1.
- **CU-10 Procesar confirmación:** importancia 2, alta (I2, I3). Dificultad 5, alta (D1 a D5). Cuadrante 1.
- **CU-11 Estado de la reserva:** importancia 0, baja. Dificultad 0, baja. Cuadrante 3.
- **CU-12 Acceso del organizador:** importancia 0, baja. Dificultad 0, baja. Cuadrante 3.

CU-08 antes estaba en el cuadrante 1 y pasó al 2: es importante pero no es difícil, porque no compite por el cupo, no depende del tiempo y el QR lo hace una librería en un adaptador. Sigue siendo primario, porque ser primario y la posición en la matriz se miden distinto.

### 5.2 Matriz

La posición se calcula así: x = 0,1 + 0,16 × dificultad; y = 0,2 + 0,175 × importancia. Los puntos que coinciden se corren un poco para que se lean.

```mermaid
quadrantChart
    title Prioridad de casos de uso
    x-axis "Dificultad baja" --> "Dificultad alta"
    y-axis "Importancia baja" --> "Importancia alta"
    quadrant-1 "1 Atender primero"
    quadrant-2 "2 Hacer ya"
    quadrant-3 "3 Si sobra tiempo"
    quadrant-4 "4 Cuestionar"
    CU-06 Reservar: [0.74, 0.9]
    CU-07 Pagar: [0.7, 0.86]
    CU-04 Cancelar: [0.74, 0.55]
    CU-09 Vencer: [0.58, 0.55]
    CU-10 Confirmacion: [0.9, 0.55]
    CU-08 Emitir boletas: [0.42, 0.72]
    CU-01 Registrar: [0.1, 0.72]
    CU-03 Publicar: [0.14, 0.68]
    CU-05 Cartelera: [0.26, 0.72]
    CU-02 Editar borrador: [0.1, 0.2]
    CU-11 Estado reserva: [0.14, 0.24]
    CU-12 Acceso admin: [0.18, 0.2]
    Sistemas reales: [0.85, 0.25]
    Prueba de carga: [0.75, 0.2]
```

### 5.3 Todos los drivers por cuadrante

Las restricciones no se priorizan porque aplican a todo. Los escenarios y preocupaciones van con el caso de uso que los necesita.

- **1. Atender primero** (importantes y difíciles): CU-06, CU-07, CU-10, CU-04, CU-09. Con ellos van EAC-01, EAC-03, EAC-04, EAC-05, EAC-06, PA-02, PA-03, PA-04 y PA-07.
- **2. Hacer ya** (importantes y fáciles): CU-01, CU-03, CU-05, CU-08. Con ellos van EAC-02, EAC-07, PA-01, PA-05, PA-06 y PA-09. PA-01, PA-05 y PA-06 se deciden en la semana 0 porque todo depende de ellas.
- **3. Si sobra tiempo** (poco importantes y fáciles): CU-11, CU-12, CU-02. Con ellos va PA-08.
- **4. Cuestionar** (poco importantes y difíciles): conectar pasarela, mensajería o SIA reales (fuera de alcance, S-06) y hacer pruebas de carga con compradores reales (sin cifra, S-02).

### 5.4 Orden del backlog según dependencias

Primero van las dependencias. Entre lo que ya se puede hacer, primero lo que completa la venta de punta a punta (OB-02) y luego lo más difícil, para enfrentar el riesgo pronto.

```mermaid
flowchart LR
    B0["Base: núcleo, puertos,<br/>reloj, .env, docker,<br/>datos de demostración"] --> CU01[CU-01] --> CU03[CU-03] --> CU05[CU-05] --> CU06[CU-06] --> CU07[CU-07] --> CU08[CU-08]
    CU06 --> CU09[CU-09]
    CU07 --> CU10[CU-10]
    CU09 --> CU10
    CU08 --> CU04[CU-04]
    CU10 --> CU04
    CU01 --> CU12[CU-12]
    CU07 --> CU11[CU-11]
    CU01 --> CU02[CU-02]
```

Las horas incluyen spec, plan, tareas, implementación y validación. Son una propuesta que Mariana ajusta. La iteración de cada ítem es el alcance que queremos; lo que cabe de verdad está en 5.5.

1. **Base transversal** (estructura, puertos, reloj, `.env`, docker y script de datos). Depende de ADR-001 a ADR-004. 4 h, acumulado 4. Iteración 1.
2. **CU-01 Registrar evento** (cuadrante 2). Depende de la base. 6 h, acumulado 10. Iteración 1.
3. **CU-03 Publicar evento** (cuadrante 2). Depende de CU-01. 2 h, acumulado 12. Iteración 1.
4. **CU-05 Consultar cartelera** (cuadrante 2). Depende de CU-03. 3 h, acumulado 15. Iteración 1.
5. **CU-06 Reservar boletas** (cuadrante 1). Depende de CU-05. 10 h, acumulado 25. Iteración 1.
6. **CU-07 Pagar reserva**, con dos pasarelas (cuadrante 1). Depende de CU-06. 8 h, acumulado 33. Iteración 1.
7. **CU-08 Emitir y enviar boletas** (cuadrante 2). Depende de CU-07. 6 h, acumulado 39. Iteración 2.
8. **CU-09 Vencer reservas** (cuadrante 1). Depende de CU-06. 4 h, acumulado 43. Iteración 2.
9. **CU-10 Procesar confirmación** (cuadrante 1). Depende de CU-07 y CU-09. 8 h, acumulado 51. Iteración 2.
10. **CU-04 Cancelar evento** (cuadrante 1). Depende de CU-08 y CU-10. 8 h, acumulado 59. Iteración 2.
11. **CU-12 Acceso del organizador** (cuadrante 3). Depende de CU-01. 4 h, acumulado 63. Iteración 2.
12. **CU-11 Estado de la reserva** (cuadrante 3). Depende de CU-07. 3 h, acumulado 66. Iteración 2.
13. **CU-02 Editar borrador** (cuadrante 3). Depende de CU-01. 3 h, acumulado 69. En la semana 0 quedaba fuera; se construyó en la iteración 2.

CU-05 va antes que CU-06 aunque sea del cuadrante 2, porque para reservar hay que elegir un evento en la cartelera. CU-08 va antes que CU-09 porque cierra la venta de punta a punta; como CU-09 solo depende de CU-06, se puede adelantar si sobra tiempo en la iteración 1.

### 5.5 Capacidad y lo que no alcanza

Esta sección es la estimación de la semana 0. Al final la capacidad fue mayor y se construyeron los doce casos de uso ([retrospectiva de la iteración 2](ceremonias/iteracion-02/retrospectiva.md)).

Trabajamos con dos escenarios de capacidad por iteración, para el equipo completo (ver [capacidad](equipo/capacidad-y-sub-issues.md)):

- **10 h**: es la capacidad realista (9,6 h redondeadas: 7 h por persona, menos 3 h de reuniones y 20 % de imprevistos).
- **21 h**: es el máximo, si las 7 h de cada uno se dedicaran por completo a construir.

Con las horas de 5.4:

- **Con 10 h por iteración** (20 h en total): la iteración 1 llega hasta CU-01 (10 h acumuladas, sin ningún margen). Entre las dos iteraciones se llega hasta CU-05 (15 h) y CU-06 no cabe. No habría reservas ni pagos, así que no se cumple la venta de punta a punta (OB-02).
- **Con 21 h por iteración** (42 h en total): la iteración 1 llega hasta CU-05 (15 h) y CU-06 ya no cabe en ella. Entre las dos se llega hasta CU-08 (39 h). Quedan fuera CU-09, CU-10, CU-04, CU-12, CU-11 y CU-02; tres son del cuadrante 1, así que no se cumplirían OB-04, RN-07 ni RN-10.

En ningún escenario cabe todo, y las tareas ya detalladas suman más que las horas de 5.4 (64 h frente a 29 h en los cinco casos de la iteración 1). Hay que priorizar y mostrar lo que quede por fuera. Todos los casos de uso, se construyan o no, quedan como issues en el tablero (RT-09).
