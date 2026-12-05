# Guion de la demostración: cambiar de pasarela de pago sin tocar el código

Objetivo OB-03 de [vision.md](vision.md): cambiar de pasarela no modifica el dominio ni los casos de uso. Se muestra pasando de `PASARELA_PAGO=simulada_a` a `simulada_b` editando solo el `.env` ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).

Probado el 2026-12-04 sobre `main` en `aeca7bf`, en un clon limpio en Windows.

## Antes de empezar

1. Instalación completa según el [README](../README.md#instalación-desde-cero), con los datos de demostración cargados una sola vez.
2. `.env` con `PASARELA_PAGO=simulada_a`.
3. Dos terminales en la raíz del repositorio: una para el backend, con el entorno virtual activado, y otra para el frontend.

Cada comprador puede tener máximo 4 boletas por evento. El guion usa 1 boleta en cada compra con el documento `1000000001`, así que se puede repetir dos veces completas antes de [reiniciar los datos](#reiniciar-los-datos).

## Paso 1: el repositorio está limpio

```bash
git status
```

Debe decir `nothing to commit, working tree clean`. El `.env` no aparece porque no se versiona.

## Paso 2: arrancar con la pasarela A

Terminal 1:

```bash
uvicorn arranque:crear_app --factory --app-dir src/backend
```

Terminal 2:

```bash
cd src/frontend
npm start
```

## Paso 3: comprar una boleta

1. Abrir `http://localhost:4200/comprador`.
2. En "Concierto de la orquesta universitaria", localidad "General", pulsar **Reservar**.
3. Llenar el formulario y pulsar **Reservar**:

   | Campo | Valor |
   |---|---|
   | Cantidad de boletas | 1 |
   | Documento | 1000000001 |
   | Correo | demo@example.com |
   | Celular | 3000000001 |

4. Pulsar **Ir a pagar** y luego **Pagar**.

**Resultado esperado:** `Pago aprobado. Referencia: A-…`. La `A-` indica que cobró la pasarela A.

## Paso 4: cambiar de pasarela

1. Detener el backend en la terminal 1 (Ctrl+C). El frontend sigue corriendo.
2. Editar `.env` y cambiar solo esta línea:

   ```
   PASARELA_PAGO=simulada_b
   ```

3. Arrancar el backend con el mismo comando del paso 2.

## Paso 5: repetir la compra

Repetir el paso 3 con los mismos datos.

**Resultado esperado:** `Pago aprobado. Referencia: B-…`. Ahora cobró la pasarela B.

## Paso 6: demostrar que no cambió el código

```bash
git status
git diff --stat
git diff --name-only HEAD -- src/backend/nucleo
```

`git status` vuelve a decir `nothing to commit, working tree clean` y los otros dos comandos no muestran nada.

**Qué explicar:** el núcleo solo conoce el puerto `PasarelaPago`. `arranque.py` lee `PASARELA_PAGO` y conecta el adaptador correspondiente.

## Opcional

| Qué mostrar | Cómo | Resultado esperado |
|---|---|---|
| Pago rechazado | Paso 3 con el documento `1000000002` | `Pago rechazado: Fondos insuficientes` y aviso de que puede reintentar dentro del plazo |
| Pago pendiente | Paso 3 con el documento `1000000003` | `Pago pendiente: espere la respuesta de la pasarela antes de pagar de nuevo.` |
| Valor no válido | `PASARELA_PAGO=otra` y arrancar el backend | No arranca: `La variable PASARELA_PAGO tiene un valor no válido: 'otra'. Valores válidos: simulada_a, simulada_b.` Volver a un valor válido después |

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `Máximo 4 boletas por evento: ya tienes 4 y pides 1.` | El documento llegó al máximo en ese evento: usar otro evento o [reiniciar los datos](#reiniciar-los-datos) |
| Los eventos aparecen repetidos | El script de datos se ejecutó más de una vez: [reiniciar los datos](#reiniciar-los-datos) |
| La referencia no cambia de `A-` a `B-` | El backend no se reinició después de editar el `.env`, o la terminal tiene definida la variable `PASARELA_PAGO`, que tiene prioridad sobre el archivo |

## Reiniciar los datos

Borra la base y todos sus datos:

```bash
docker compose down -v
```

Después se repiten los pasos 3 (levantar la base), 5 (migraciones) y 6 (datos) del [README](../README.md#instalación-desde-cero). Si usa otro puerto para la base, agregue los mismos `-f` que indica el paso 3.

## Límites de esta demostración

- La línea `Pasarela activa: …` que describe el ADR-005 no aparece en la consola con este arranque; la pasarela se reconoce por el prefijo de la referencia.
- La mensajería no se puede demostrar todavía: sus adaptadores no están implementados.
- Se cambia entre dos pasarelas que ya existen. Agregar una nueva requiere un adaptador y cambios en `arranque.py`.
