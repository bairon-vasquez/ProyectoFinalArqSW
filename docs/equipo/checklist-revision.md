# Lista de verificación de revisión de pull requests

Autora: Mariana García (gerente de calidad y proceso) · Equipo LasPalomas · 27/11/2026

Se usa en **cada pull request** ([normas](normas.md), [roles](roles.md)). El revisor marca lo que cumple; lo que no cumpla queda sin marcar y se explica en un comentario. Los grupos van en orden: si falla el grupo 1, no se sigue hasta corregirlo.

## 1. Regla de dependencia (primero)

El núcleo no depende de adaptadores, frameworks, base de datos ni proveedores (RT-02, RT-04, RT-05).

- [ ] **1.1** Ningún archivo de `src/backend/nucleo/` importa adaptadores.
- [ ] **1.2** Ningún archivo del núcleo importa `fastapi`, `pydantic` ni `sqlalchemy`.
- [ ] **1.3** Ningún archivo del núcleo llama a `datetime.now`: la hora llega por el puerto Reloj.
- [ ] **1.4** Ningún archivo del núcleo importa librerías de proveedores (pasarela, mensajería, SIA).
- [ ] **1.5** Ningún adaptador importa `nucleo/aplicacion/`: solo conoce puertos.
- [ ] **1.6** Los comandos de verificación salen vacíos.

```bash
grep -rnE "import (fastapi|sqlalchemy|pydantic)|from (fastapi|sqlalchemy|pydantic|adaptadores)|datetime.now" src/backend/nucleo
grep -rnE "^\s*(from|import)\s+[A-Za-z0-9_.]*aplicacion\b" src/backend/adaptadores
```

Los comandos no detectan librerías de proveedores (1.4): eso se revisa leyendo los imports.

## 2. Trazabilidad

- [ ] **2.1** La descripción tiene `Closes #` con el número del issue.
- [ ] **2.2** Cada commit lleva el ID de la tarea (`T-CC-NN`, ver [AGENTS](../../AGENTS.md)).
- [ ] **2.3** Hay una tarea por commit.
- [ ] **2.4** Si cambia el comportamiento, `spec.md` se actualiza en el mismo commit.

## 3. Arquitectura

- [ ] **3.1** El cambio respeta los [ADR](../adr/) vigentes.
- [ ] **3.2** Respeta la [vista de desarrollo](../vistas/03-desarrollo.md): cada cosa en su lugar.
- [ ] **3.3** No inventa componentes, puertos ni adaptadores. Si hace falta uno nuevo, el mismo pull request trae el ADR o el cambio de la vista.
- [ ] **3.4** Angular no tiene reglas de negocio: solo consume la API.

## 4. Clean Code y SOLID (RT-11)

- [ ] **4.1** Los nombres siguen el [glosario](../arquitectura.md#10-glosario).
- [ ] **4.2** Las funciones son cortas.
- [ ] **4.3** Cada clase y función tiene una sola responsabilidad.
- [ ] **4.4** No hay código muerto ni comentado.
- [ ] **4.5** No hay secretos en el código ni en el commit: las claves van en el `.env`.

## 5. Revisión

- [ ] **5.1** El revisor es distinto del autor.
- [ ] **5.2** Quien integra leyó y entendió lo que generó el agente de IA (RT-08).
- [ ] **5.3** Si el agente rompió la regla de dependencia o contradijo un ADR, se corrigió el código o se escribió un ADR nuevo.
