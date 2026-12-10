# Guion de la demostración: cambiar de pasarela y de mensajería sin tocar el código

Objetivo OB-03 de la [visión](vision.md): cambiar de proveedor no modifica el dominio ni los casos de uso. Se muestra pasando de `PASARELA_PAGO=simulada_a` a `simulada_b` editando solo el `.env` ([ADR-005](adr/ADR-005-integracion-pasarelas-mensajeria.md)).

La pasarela se probó el 2026-12-04 sobre `main` en `aeca7bf`, y la pasarela y la mensajería el 2026-12-09 sobre `5e973fe`, en un clon limpio en Windows.

## Antes de empezar

1. Instalación completa según el [README](../README.md#instalación-desde-cero), con los datos de demostración cargados una sola vez.
2. `.env` con `PASARELA_PAGO=simulada_a`.
3. Dos terminales en la raíz del repositorio: una para el backend, con el entorno virtual activado, y otra para el frontend.

Cada comprador puede tener máximo 4 boletas por evento. El guion hace tres compras de 1 boleta con el documento `1000000001` (pasos 3, 5 y 7), así que se puede hacer completo una vez antes de [reiniciar los datos](#reiniciar-los-datos).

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

   - Cantidad de boletas: `1`
   - Documento: `1000000001`
   - Correo: `demo@example.com`
   - Celular: `3000000001`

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

## Paso 7: cambiar la mensajería

1. Detener el backend.
2. En `.env`, cambiar solo esta línea:

   ```
   MENSAJERIA=archivo
   ```

3. Arrancar el backend. La consola dice `Mensajería activa: archivo`.
4. Repetir el paso 3.

**Resultado esperado:** la notificación ya no sale en la consola. Queda en `notificaciones/notificaciones.log`, con los códigos de las boletas, y la imagen QR de cada una en `notificaciones/adjuntos/`. Abrir una imagen y leerla con el celular muestra el código.

`git status` sigue sin mostrar cambios: Git ignora la carpeta `notificaciones/`.

**Qué explicar:** el núcleo solo conoce el puerto `ServicioMensajeria`. Cambia el adaptador, no los casos de uso.

## Opcional

- **Pago rechazado:** repetir el paso 3 con el documento `1000000002`. Se ve `Pago rechazado: Fondos insuficientes` y el aviso de que puede reintentar dentro del plazo.
- **Pago pendiente:** repetir el paso 3 con el documento `1000000003`. Se ve `Pago pendiente: espere la respuesta de la pasarela antes de pagar de nuevo.`
- **Valor no válido:** poner `PASARELA_PAGO=otra` y arrancar el backend. No arranca y muestra `La variable PASARELA_PAGO tiene un valor no válido: 'otra'. Valores válidos: simulada_a, simulada_b.` Después hay que volver a un valor válido.

## Si algo falla

- **`Máximo 4 boletas por evento: ya tienes 4 y pides 1.`** El documento llegó al máximo en ese evento: usar otro evento o [reiniciar los datos](#reiniciar-los-datos).
- **Los eventos aparecen repetidos.** El script de datos se ejecutó más de una vez: [reiniciar los datos](#reiniciar-los-datos).
- **La referencia no cambia de `A-` a `B-`.** El backend no se reinició después de editar el `.env`, o la terminal tiene definida la variable `PASARELA_PAGO`, que tiene prioridad sobre el archivo.

## Reiniciar los datos

Borra la base y todos sus datos:

```bash
docker compose down -v
```

Después se repiten los pasos 3 (levantar la base), 5 (migraciones) y 6 (datos) del [README](../README.md#instalación-desde-cero). Si usa otro puerto para la base, agregue los mismos `-f` que indica el paso 3.

## Límites de esta demostración

- La pasarela activa se ve en la línea `Pasarela activa: …` de la consola al arrancar (ADR-005) y en el prefijo de la referencia.
- Las pasarelas y la mensajería son simuladas: no se cobra dinero ni se envían correos.
- Se cambia entre dos pasarelas que ya existen. Agregar una nueva requiere un adaptador, su importación y una línea en `arranque.py`.
