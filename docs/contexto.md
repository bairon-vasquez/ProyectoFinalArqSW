# Contexto del sistema de boletería

Autor: Sergio Velásquez (gerente de desarrollo) · Equipo LasPalomas · 27/11/2026

Este documento muestra con quién habla el sistema. Sale del enunciado, la [visión](vision.md), los [drivers](drivers.md) y los [ADR](adr/). El glosario está en la [arquitectura](arquitectura.md).

## 1. Diagrama de contexto (C4, nivel 1)

```mermaid
---
title: Contexto del sistema de boletería (C4 nivel 1)
---
flowchart TB
    Comprador[" Comprador<br/>[Persona]<br/>Estudiante, egresado o público general.<br/>Sin contraseña: documento, correo y celular"]
    Organizador[" Organizador de eventos<br/>[Persona]<br/>Registra, publica y cancela eventos"]

    Sistema["Sistema de boletería<br/>[Sistema de software]<br/>Cartelera, reservas, pagos, boletas con QR<br/>y control del cupo"]

    Pasarela["Pasarela de pago<br/>[Sistema externo, simulado]"]
    SIA["SIA<br/>Sistema de Información Académica<br/>[Sistema externo, simulado]"]
    Mensajeria["Servicio de mensajería<br/>[Sistema externo, simulado]"]

    Comprador -->|"Consulta la cartelera, reserva,<br/>paga y consulta su reserva<br/>[web]"| Sistema
    Organizador -->|"Registra, publica y cancela eventos<br/>[web]"| Sistema
    Sistema -->|"Solicitud de pago y de reembolso<br/>[puerto PasarelaPago]"| Pasarela
    Pasarela -->|"Resultado del pago y<br/>notificación posterior"| Sistema
    Sistema -->|"Documento del comprador<br/>[puerto ConsultaSIA]"| SIA
    SIA -->|"Tipo de público"| Sistema
    Sistema -->|"Boletas con QR y avisos<br/>[puerto ServicioMensajeria]"| Mensajeria
    Mensajeria -->|"Entrega la notificación<br/>[correo o celular, S-07]"| Comprador

    subgraph Leyenda
        direction LR
        L1[" Persona"]
        L2["Sistema en construcción"]
        L3["Sistema externo"]
    end

    classDef persona fill:#08427b,color:#fff,stroke:#052e56
    classDef sistema fill:#1168bd,color:#fff,stroke:#0b4884
    classDef externo fill:#999,color:#fff,stroke:#6b6b6b
    class Comprador,Organizador,L1 persona
    class Sistema,L2 sistema
    class Pasarela,SIA,Mensajeria,L3 externo
```

Las flechas muestran quién inicia cada intercambio. Los tres sistemas externos son simulados (S-06), como los define el enunciado.

## 2. Catálogo de elementos

### Personas

**Comprador.** Consulta eventos, compra boletas y las recibe (enunciado, RN-04).
- Envía: documento, correo, celular, evento, localidad, cantidad (1 a 4) y la orden de pago.
- Recibe: la cartelera con el cupo, el precio con descuento o el aviso de tarifa general (S-05) y el estado de su reserva y su pago.

**Organizador de eventos.** Gestiona los eventos y sus localidades (enunciado, RN-01, RN-02, RN-10; acceso según S-03).
- Envía: nombre, fecha, hora de inicio, lugar, localidades (aforo y precio en pesos) y las órdenes de publicar o cancelar.
- Recibe: el evento con su estado.

### Sistema en construcción

**Sistema de boletería.** Aplica las reglas RN-01 a RN-11: cupo, reservas, pagos, tarifas, boletas, cancelación y cierre de la venta.

### Sistemas externos

**Pasarela de pago.** Cobra, avisa el resultado y reembolsa (RN-06, RN-07, RN-10, [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- Recibe: la solicitud de pago (reserva y monto) y la de reembolso (referencia del pago y monto).
- Envía: aprobado, rechazado o pendiente, con su referencia, y después la notificación de un pago que estaba pendiente.

**SIA.** Dice qué tipo de público es un documento (RN-09, [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- Recibe: el número de documento.
- Envía: estudiante, egresado, ambos o ninguno (S-04). Puede no responder (S-05).

**Servicio de mensajería.** Entrega las notificaciones al comprador (RN-07, RN-08, RN-10, [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- Recibe: las boletas con código y QR, el aviso de reembolso y el de cancelación del evento.
- Entrega: por correo o celular (S-07). El simulado escribe en la consola o en un archivo.

El tiempo no aparece como sistema externo porque es un puerto interno, el Reloj, con un adaptador del sistema y otro controlable ([ADR-007](adr/ADR-007-reloj-como-puerto.md)). La base de datos tampoco, porque es parte del sistema ([ADR-004](adr/ADR-004-base-de-datos.md)).

## 3. Justificación

- **Solo dos personas y tres sistemas externos.** Son los actores del enunciado, sin agregar otros (ver también los stakeholders de la [visión](vision.md)).
- **Cada sistema externo tiene su propio puerto**, con adaptadores simulados que se pueden cambiar. Responde a OB-03, RT-05, EAC-01, EAC-02 y S-06 ([ADR-001](adr/ADR-001-estilo-arquitectonico.md), [ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **La pasarela también inicia un intercambio**, porque notifica después. Responde a RN-06, RN-07, EAC-05 y PA-03 ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **Si el SIA no responde, la compra sigue.** Responde a RN-09, EAC-06 y S-05 ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).
- **Comprador y organizador usan pantallas web.** Responde a RT-06 ([ADR-003](adr/ADR-003-frontend.md)).
- **El comprador no tiene contraseña.** Responde a RN-04, PA-05 y S-10.

## 4. Comportamiento

Faltan las secuencias que recorren este contexto, previstas para la iteración 1:
- Compra completa (CU-05, CU-06, CU-07, CU-08).
- Pago pendiente con confirmación tardía (CU-07, CU-10).
- Cancelación de un evento (CU-04).
