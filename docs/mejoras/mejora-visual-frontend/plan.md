# Plan: mejora visual del frontend

Estado: implementada, pendiente de que Sergio la apruebe frente a la arquitectura. [Spec](spec.md) · [Tareas](tasks.md) · [Validación](validacion.md)

## Decisiones que aplican

- [ADR-003](../../adr/ADR-003-frontend.md): Angular, sin biblioteca de componentes visuales. Por eso todo se hace con CSS propio y no hace falta un ADR nuevo.
- [ADR-001](../../adr/ADR-001-estilo-arquitectonico.md) y [vista de desarrollo](../../vistas/03-desarrollo.md): el frontend no tiene reglas de negocio y solo habla con la API.
- [ADR-007](../../adr/ADR-007-reloj-como-puerto.md): la hora la decide el backend. No se agrega una cuenta regresiva, porque usaría la hora del navegador y con el reloj controlable mostraría un tiempo falso.

## Componentes

No se crea ningún componente, puerto ni ruta de la API.

- `src/frontend/src/styles.css`: hoy está vacío. Aquí van los colores, la tipografía y los estilos de formularios, tablas, botones, bloques y mensajes. Los estilos son globales y apuntan a las etiquetas que ya existen, así casi no hay que tocar las plantillas.
- `src/frontend/src/app/app.ts`: la plantilla agrega el encabezado con la navegación.
- `src/frontend/src/app/app.routes.ts`: la ruta vacía redirige a `comprador`.
- `src/frontend/src/index.html`: idioma español y título de la pestaña.
- `src/frontend/src/app/admin/acceso-administracion/`: agrega los tres enlaces de la administración.
- `src/frontend/src/app/comprador/consultar-cartelera/`: clases para mostrar cada evento como un bloque.
- `src/frontend/src/app/comprador/reservar-boletas/`: muestra los nombres del evento y la localidad. Los busca en la cartelera con el servicio que ya existe (`cartelera-api.ts`). Si no los encuentra, deja el título actual.
- `src/frontend/src/app/comprador/pagar-reserva/` y `consultar-estado-reserva/`: una clase por resultado para pintar cada recuadro.
- `src/frontend/src/app/admin/` (registrar, editar, publicar y cancelar): solo clases, donde el estilo global no alcance.

Lo que no se puede cambiar, porque la demostración y las validaciones dependen de ello:

- Los `id` de los campos (`cantidad`, `documento`, `correo`, `celular`, `clave`).
- Los nombres de los botones y enlaces.
- Los textos de los mensajes.
- Los atributos `role="alert"` y `role="status"`.

## Flujo

La compra no cambia. Solo se agrega la forma de llegar a cada pantalla.

```mermaid
flowchart LR
    Raiz["/"] --> Cartelera["Cartelera"]
    Encabezado["Encabezado"] --> Cartelera
    Encabezado --> Estado["Consultar mi reserva"]
    Encabezado --> Admin["Administración"]
    Cartelera --> Reservar --> Pagar
    Admin --> Registrar["Registrar evento"]
    Admin --> Borradores --> Editar
    Admin --> Publicados --> Cancelar
```

## Fuera de alcance

- Mostrar las boletas o los códigos QR en pantalla. La spec de CU-08 decidió que llegan solo por notificación (D-05).
- Cuenta regresiva de la reserva.
- Imágenes de los eventos, buscador o filtros: necesitarían datos que la API no entrega.
- Tema oscuro e idiomas.
- Cualquier cambio en el backend.

## Cuándo hacerlo

Solo después de cerrar lo que sí se califica. Si no alcanza el tiempo, hacer únicamente T-MV-01 a T-MV-03: arreglan la página en blanco, agregan la navegación y dan estilo a todo con tres archivos.
