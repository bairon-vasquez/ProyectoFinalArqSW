# Visión: sistema de boletería para los eventos culturales de la universidad

Autor: Bairon Vásquez · Custodio: Sergio Velásquez (gerente de desarrollo) · Equipo LasPalomas · 27/11/2026

Todos los requisitos salen del enunciado del proyecto final. Lo que el enunciado no dice lo anotamos como supuesto en la sección 6.

## 1. Problema u oportunidad

La universidad organiza conciertos, obras de teatro y conferencias para estudiantes, egresados y público general. Hoy las boletas se venden **en efectivo en una taquilla** y se controlan con **listas impresas**. Por eso hay filas largas, nadie tiene un dato confiable del cupo y se venden más boletas que cupos.

Queremos vender en línea, cobrar por medios electrónicos y que el sistema controle el cupo. Nosotros elegimos la pasarela de pago y el servicio de mensajería, pero ambos pueden cambiar después, así que debe ser posible cambiarlos sin tocar el dominio ni los casos de uso.

## 2. Objetivos de negocio

- **OB-01. Cero sobreventa.** Nunca se reserva ni se vende por encima del cupo (el aforo menos las boletas pagadas y las reservas vigentes), aunque varios compradores peleen por el último puesto. Falta definir cuántos compradores simultáneos (S-02). Se verifica en la v1.0, el 11/12/2026. *Atributos: consistencia y rendimiento.*
- **OB-02. Compra completa en línea.** El comprador consulta la cartelera, reserva de 1 a 4 boletas, paga y recibe sus boletas con QR. Se demuestra en la v1.0. *Atributos: exactitud funcional y usabilidad.*
- **OB-03. Proveedores intercambiables.** Cambiar de pasarela o de mensajería modifica **0 archivos** del dominio y de los casos de uso. Se demuestra con dos pasarelas en la v0.1, el 04/12/2026. *Atributos: modificabilidad e interoperabilidad.*
- **OB-04. El cupo se libera a tiempo.** Una reserva sin pago confirmado vence a los **10 minutos**, y desde la hora de inicio del evento no se aceptan reservas ni pagos. Se demuestra con el reloj controlable. *Atributos: corrección temporal y testabilidad.*
- **OB-05. Tarifas correctas.** El 100 % de las compras aplica el descuento según el SIA (50 % estudiante, 30 % egresado, el mayor si es ambos) a una sola boleta por evento. Las demás pagan completo. *Atributo: exactitud funcional.*

## 3. Alcance

### Administración (organizador)

El organizador registra un evento en borrador (nombre, fecha, hora de inicio, lugar y localidades con aforo y precio en pesos) y lo publica en la cartelera. Si lo cancela, el evento sale de la cartelera, se anulan las reservas vigentes, se reembolsan las boletas pagadas y se avisa a los compradores.

**No incluye:** cambiar las localidades de un evento ya publicado, reportes de ventas ni varios organizadores con permisos distintos (S-03).

### Usuario (comprador)

El comprador consulta la cartelera y reserva de 1 a 4 boletas de una localidad, con máximo 4 por evento. La reserva vence a los 10 minutos y la venta cierra a la hora de inicio. El pago puede quedar aprobado, rechazado o pendiente; si la confirmación llega tarde y no se puede cumplir, se reembolsa solo. El descuento sale del SIA, y las boletas llegan por notificación con un código único, aleatorio, no consecutivo y su QR.

**No incluye:** cuentas con contraseña, venta en taquilla, lectura del QR en la entrada ni reembolsos pedidos por el comprador.

### Para ambas partes

Una interfaz web sobre el mismo núcleo, base de datos relacional, un script con datos de demostración y un README.

**No incluye:** diseño visual, pruebas automatizadas ni conexión con sistemas reales (S-06).

## 4. Stakeholders

El poder y el interés son una estimación nuestra.

- **Comprador** (estudiante, egresado o público general). Quiere comprar sin contraseña, con el descuento correcto y recibir su QR. Le importan la usabilidad y la exactitud. *Poder bajo, interés alto.*
- **Organizador de eventos.** Quiere registrar, publicar y cancelar eventos sin sobreventa. Le importa la consistencia. *Poder medio, interés alto.*
- **Universidad.** Quiere cobro electrónico, sin filas ni sobreventa y poder cambiar de proveedor. Le importa la modificabilidad. *Poder alto, interés alto.*
- **Equipo LasPalomas** (Bairon Vásquez, Sergio Velásquez y Mariana García). Necesita un alcance que se pueda construir entre tres y un código fácil de cambiar. *Poder alto, interés alto.*
- **SIA** (sistema externo). Suponemos que solo se consulta por documento (S-04, S-05). Le importa la interoperabilidad. *Poder medio, interés bajo.*
- **Pasarela de pago** (sistema externo). Suponemos que maneja pagos pendientes y reembolsos (S-09). Le importa la interoperabilidad. *Poder medio, interés bajo.*
- **Servicio de mensajería** (sistema externo). Suponemos que entrega las boletas con QR por su canal (S-07). Le importa la interoperabilidad. *Poder medio, interés bajo.*

## 5. Restricciones

Las pone el docente y no se negocian. Las tecnologías concretas **no** son restricciones: las elegimos nosotros y las justificamos en los ADR.

- **RT-01.** Estilo hexagonal o Clean Architecture, justificado en un ADR que compare los dos frente a los drivers. Se propone en la semana 0 y se acepta en la iteración 1. Nosotros proponemos hexagonal en el [ADR-001](adr/ADR-001-estilo-arquitectonico.md).
- **RT-02.** El núcleo (dominio y casos de uso) no depende de frameworks, base de datos, web ni proveedores. Solo habla por puertos y ningún archivo del núcleo importa un adaptador.
- **RT-03.** Base de datos relacional, justificada en el ADR de persistencia.
- **RT-04.** El tiempo es un puerto, con un reloj del sistema y uno controlable.
- **RT-05.** La pasarela y la mensajería se cambian por configuración, sin editar código y sin que cambie ningún archivo del núcleo en el historial de Git.
- **RT-06.** Interfaz web con pantallas de administración y de usuario sobre el mismo núcleo. Una API sola no basta.
- **RT-07.** Cada tecnología (backend, frontend, base de datos, pasarelas y persistencia) se justifica en un ADR frente a los drivers.
- **RT-08.** Desarrollo con SDD y un agente de IA, cuatro archivos por caso de uso y revisión humana ([AGENTS](../AGENTS.md)).
- **RT-09.** Roles TSPi, tablero en GitHub Projects, pull requests revisados por alguien distinto del autor y actas de las ceremonias.
- **RT-10.** Semana 0 hasta el 27/11/2026; iteración 1 del 28/11 al 04/12 (v0.1); iteración 2 del 05/12 al 11/12 (v1.0). La v1.0 debe existir un día antes de la sustentación.
- **RT-11.** Clean Code y SOLID, script de datos de demostración y un README para instalar y ejecutar desde cero.

## 6. Supuestos y riesgos

### Supuestos

Todos se validan con el docente. S-05, S-11 y S-12 quedaron validados el 03/12/2026 con la decisión que el equipo había propuesto.

- **S-01. Volumen.** El sistema se dimensiona para una demostración.
- **S-02. Concurrencia.** Varios compradores compiten por el último cupo y nunca se supera. Falta definir cuántos.
- **S-03. Acceso del organizador.** No hay cuentas de organizador: la administración se protege con una clave única definida en el `.env` y compartida por quienes administran, y el script de datos no carga ningún organizador ([ADR-008](adr/ADR-008-acceso-organizador.md)).
- **S-04. Datos del SIA.** Con un documento, el SIA responde si es estudiante, egresado, ambos o ninguno. Nada más.
- **S-05. SIA sin respuesta** (o documento no encontrado). *Decisión validada con el docente (03/12/2026):* se cobra tarifa de público general y se avisa antes de pagar.
- **S-06. Sistemas externos.** Valen adaptadores simulados, como los define el enunciado.
- **S-07. Notificaciones.** El adaptador de mensajería decide si usa correo o celular.
- **S-08. Borrador.** El organizador puede editar un evento mientras esté en borrador.
- **S-09. Reembolso.** La pasarela permite reembolsar un pago aprobado.
- **S-10. Comprador.** El número de documento lo identifica para el máximo de 4 boletas y el descuento.
- **S-11. Pago pendiente de un evento cancelado.** *Decisión validada con el docente (03/12/2026):* si la confirmación llega después de cancelar, se reembolsa y se avisa.
- **S-12. Confirmación tardía con más de 4 boletas.** *Decisión validada con el docente (03/12/2026):* si confirmar deja al comprador con más de 4 en el evento, se reembolsa y se avisa.
- **S-13. Redondeo.** Los montos son pesos enteros, redondeados al peso.
- **S-14. Zona horaria.** El vencimiento y el cierre de venta usan la hora de America/Bogota, que entrega el puerto Reloj.

### Riesgos

- **R-01. No alcanzar con el tiempo.** Somos tres para cinco roles, la v0.1 es el 04/12 y la v1.0 el 11/12, y cada uno debe saber explicar su código. Afecta a OB-02. *Qué hacemos:* priorizar, tareas de máximo 4 horas y un área para cada uno ([roles](equipo/roles.md)).
- **R-02. Código que rompe la arquitectura**, nuestro o del agente. Afecta a OB-03. *Qué hacemos:* lista de verificación, pull request revisado por otro y cargar las instrucciones del agente en cada sesión.
- **R-03. Sobreventa por compras simultáneas.** Afecta a OB-01. *Qué hacemos:* probar la concurrencia en la validación y protegerla desde la persistencia.
- **R-04. Errores con pagos pendientes, doble pago o confirmaciones tardías.** Afecta a OB-01 y OB-04. *Qué hacemos:* un escenario por regla, usando el reloj controlable.
- **R-05. Que un sistema externo funcione distinto a lo que suponemos.** Afecta a OB-03 y OB-05. *Qué hacemos:* hablar con ellos solo por puertos y usar simulados (S-06).
- **R-07. Documentación que no coincide con el código.** Afecta a OB-03. *Qué hacemos:* Sergio la custodia, hay revisión cruzada y la [arquitectura](arquitectura.md) se actualiza en la iteración 2.
- **R-09. Que cambie el estilo después de la clase de hexagonal.** Afecta a OB-03. *Qué hacemos:* ajustar la vista de desarrollo. *Cerrado el 03/12/2026:* el ADR-001 se aceptó con arquitectura hexagonal, sin cambios.

R-06 (plazo) y R-08 (autoría) se unieron en R-01, y esos números no se vuelven a usar.
