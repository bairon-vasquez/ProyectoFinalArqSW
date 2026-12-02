# Decisiones del 2026-12-02 (cierre de la iteración 0)

Estado: propuestas aplicadas en los documentos; el equipo las ratifica en la reunión de decisiones. Si alguna cambia, se corrige en el documento de origen que cada fila enlaza.

| Decisión | Resultado | Documentos afectados |
|---|---|---|
| API del comprador | La construye Mariana García | `roles.md`, `tasks.md` de CU-05, 06 y 07, `backlog-issues.md` |
| Vencimiento de reservas | V3: tarea periódica cada 30 s más evaluación al consultar o pagar | ADR-007, vistas lógica y de desarrollo |
| Reloj controlable | Endpoint de demostración, solo con `RELOJ=controlable` | ADR-007, vista de desarrollo |
| `RELOJ` ausente | El backend no arranca; las seis variables del `.env` son obligatorias | ADR-007, `.env.example` |
| Puertos | `abc.ABC` | AGENTS.md, ADR-005, ADR-006 |
| Puertos de entrada | Explícitos en `puertos/entrada/`, implementados por servicios en `aplicacion/`; los de salida pasan a `puertos/salida/` | ADR-001, 005, 006 y 007, vista de desarrollo, AGENTS.md, `estandares.md`, lista de verificación, `arquitectura.md`, `plan.md` de CU-01, 03, 05, 06 y 07 |
| Estado `INICIADO` del pago | Aceptado | ADR-006, vista lógica |
| Reembolso rechazado | Gestión manual, registrado como DT-01 | ADR-005, `arquitectura.md` |
| Pago `INICIADO` sin resultado | No se resuelve automáticamente, DT-02 | ADR-006, `arquitectura.md` |
| Script de datos de demostración | Al repetirse, borra y recarga | ADR-006 |
| Versiones | Python 3.12, Node 22 LTS, Angular 21, PostgreSQL 17 | README, `docker-compose.yml`, ADR-003, ADR-004, `estandares.md` |
| Herramientas de calidad | Ruff, `mypy`, ESLint y Prettier | AGENTS.md, `estandares.md` |
| Criterios locales de los ADR | Se mantienen locales a cada ADR | ADR-002, 003, 004, 007 |
| Acceso del organizador (PA-08) | Lo decide un ADR-008 cuando CU-12 entre al alcance | `drivers.md`, `backlog-issues.md`, spec de CU-01 |
| Capacidad | 9,6 h por iteración del equipo completo con las 7 h declaradas; se analizan dos escenarios, 10 h y 21 h; se recalcula con horas reales | `drivers.md`, `priorizacion.md`, `capacidad-y-sub-issues.md`, acta |
| Reuniones | 3 h por semana: viernes 2 h y miércoles 1 h | `normas.md` |
| Revisión de spec y tasks de Bairon | Sergio Velásquez | `roles.md`, `tasks.md` |
| Decisiones de los spec | CU-01: sin eventos gratis, sin validar hora, borradores desde CU-03. CU-03: rechazar re-publicar, orden de bloqueos con evento. CU-05: evento iniciado sale de la cartelera. CU-06: datos de la última reserva. CU-07: sin boletas hasta CU-08, error de pasarela reintentable | specs 001, 003, 005, 006, 007 |
| Alcance de TEC | Sin carpeta `specs/`, solo tareas | `backlog-issues.md`, acta |

## Lo que sigue pendiente (depende de personas, no de diseño)

1. Firma de Sergio Velásquez en cada `plan.md` y revisión de ADR-002, 004, 006 y 007, y del cambio del ADR-001 (puertos de entrada), en un pull request.
2. Fecha en que el docente confirma los dobles roles (`roles.md`) y su respuesta sobre S-05, S-11 y S-12.
3. Fecha de la reunión de planeación y números de los issues en GitHub.
4. Horas reales de cada integrante: con las 7 h declaradas la carga de cerca de 64 h no cabe, y se ejecuta por prioridad.
5. Que cada cambio entre por pull request con revisor distinto del autor.
