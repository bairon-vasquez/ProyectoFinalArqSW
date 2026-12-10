# Priorización del backlog

Responsable: Bairon Vásquez (líder) · Equipo LasPalomas · 27/11/2026 · Estado: histórico, escrito con una capacidad de 9,6 h por iteración. La capacidad y la selección vigentes están en la [planeación de la iteración 2](ceremonias/iteracion-02/planeacion.md)

Sergio Velásquez propuso la matriz y el orden del backlog en los [drivers](drivers.md) (sección 5). Este documento no los reemplaza: recoge las decisiones del líder sobre ellos. Los identificadores son los de la [visión](vision.md) y los drivers.

## 1. Punto de partida

- **Casos de uso primarios:** CU-04, CU-06, CU-07, CU-08, CU-09 y CU-10.
- **Imprescindibles, aunque no primarios:** CU-01, CU-03 y CU-05.
- **Si sobra tiempo:** CU-12, CU-11 y CU-02.
- **Cuestionar (fuera de alcance):** sistemas reales de pago, mensajería y SIA (S-06) y pruebas de carga con compradores reales (S-02).
- **Horas propuestas para las dos iteraciones:** 69 h, repartidas así: base 4, CU-01 6, CU-03 2, CU-05 3, CU-06 10, CU-07 8, CU-08 6, CU-09 4, CU-10 8, CU-04 8, CU-12 4, CU-11 3 y CU-02 3. La gerente de planeación las ajusta.

## 2. Decisiones del líder

### DP-01. Capacidad por iteración

Se fija antes de cortar el backlog. El enunciado sugiere para la iteración 1 evento, cartelera, reserva y pago con las dos pasarelas; con las horas propuestas eso son 33 h, más de lo que tiene el equipo. Analizamos dos escenarios, 10 h y 21 h (sección 3). La cierra Mariana García.

*Estado:* **fijada en 9,6 h por iteración para el equipo completo** (7 h por persona, menos 3 h de reuniones y 20 % de imprevistos). Se recalcula si alguien declara más horas.

### DP-02. Orden de construcción

Se mantiene el orden de los drivers: base, CU-01, CU-03, CU-05, CU-06, CU-07, CU-08, CU-09, CU-10, CU-04, CU-12, CU-11 y CU-02. *Propuesta.*

### DP-03. CU-08 frente a CU-09

Con CU-09 el acumulado llega a 43 h, frente a 42 h en las dos iteraciones del escenario de 21 h (en el de 10 h no cabe ninguno). Una hora está dentro del margen de error, así que no decidimos por eso: Mariana vuelve a estimar los dos. CU-08 es lo que recibe el comprador (OB-02) y CU-09 demuestra el reloj como puerto (RT-04, EAC-04). *Propuesta.*

### DP-04. Orden de recorte

Si no alcanza, sale primero CU-04 (8 h, toca pasarela y mensajería), luego CU-10 y luego CU-09. Es un orden de recorte, no una renuncia: la confirmación tardía (RN-07) y la cancelación (RN-10) son reglas del enunciado y cuentan en el producto funcionando. *Propuesta.*

### DP-05. Lo recortado se registra

Lo que no se construya queda como issue en el tablero (RT-09) y como deuda técnica en la [arquitectura](arquitectura.md) (sección 9). *Propuesta.*

### DP-06. Acceso del organizador (CU-12)

Se queda en "si sobra tiempo". Sin él cualquiera puede publicar o cancelar eventos (PA-08); si no se construye, se registra como deuda técnica (S-03). *Propuesta.*

### DP-07. Base transversal de 4 h

Incluye estructura, puertos, reloj, `.env`, docker y script de demostración. Parece poco frente a las 6 h de CU-01. Mariana la vuelve a estimar. *Pendiente.*

## 3. Escenarios de capacidad

Usamos las horas acumuladas de los drivers: base 4, CU-01 10, CU-03 12, CU-05 15, CU-06 25, CU-07 33, CU-08 39, CU-09 43, CU-10 51, CU-04 59, CU-12 63, CU-11 66 y CU-02 69. Los escenarios son por iteración y para el equipo completo.

### 10 h: la capacidad realista

Son las 9,6 h redondeadas, 20 h entre las dos iteraciones.
- La iteración 1 llega hasta CU-01 (10 h), sin margen.
- Entre las dos se llega hasta CU-05 (15 h).
- De CU-06 en adelante no alcanza: no habría reservas ni pagos y no se cumple OB-02.

### 21 h: el máximo

Supone que las 7 h de cada uno se dedican solo a construir, 42 h entre las dos.
- La iteración 1 llega hasta CU-05 (15 h).
- Entre las dos se llega hasta CU-08 (39 h).
- Quedan fuera CU-09, CU-10, CU-04, CU-12, CU-11 y CU-02. **Tres de ellos son primarios**, y no se cumplirían OB-04, RN-07 ni RN-10.

En ningún escenario caben todos los casos de uso primarios. Hay que revisar las estimaciones o la capacidad antes de la planeación de la iteración 1.

## 4. Preguntas para el docente

Las lleva el líder.

1. ¿Se confirma la importancia de los casos de uso primarios propuesta en los [drivers](drivers.md) (secciones 1.3 y 5)?
2. Si la capacidad no alcanza, ¿se acepta dejar sin construir algún caso de uso, registrado como deuda técnica?

## 5. Pendientes que bloquean la priorización

- Confirmar las horas reales de cada integrante (DP-01). *Mariana García.*
- Volver a estimar CU-08, CU-09 y la base transversal (DP-03, DP-07). *Mariana García.*
- Ajustar la matriz de los drivers con estas decisiones. *Sergio Velásquez.*
- Crear en el tablero un issue por cada caso de uso, también los recortados. *Mariana García.*
- Respuesta del docente a las preguntas de la sección 4. *Bairon Vásquez.*
