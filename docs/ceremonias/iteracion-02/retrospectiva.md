# Retrospectiva de la iteración 2

Registra: Mariana García (planeación y calidad) · Equipo LasPalomas · Iteración 2, del 05/12 al 11/12/2026 · Fecha: 09/12/2026 · Estado: **aprobada** por el equipo el 09/12/2026.

Fuentes: `main` en `ea52613`, los pull requests integrados, los `tasks.md` y `validacion.md`, el tablero, la [planeación](planeacion.md) y las horas reales que declaró el equipo. El uso de IA está en [USO_IA.md](../../USO_IA.md#iteración-2).

## 1. Qué se entregó

Los siete casos de uso planeados, con lo que los doce del catálogo quedan construidos.

| Caso de uso | Tareas en `main` | Validación |
|---|---|---|
| CU-02 Editar evento en borrador | 16 de 16 | [10 de 10 escenarios cumplen](../../../specs/002-editar-evento/validacion.md) |
| CU-04 Cancelar evento | 24 de 24 | [21 de 21](../../../specs/004-cancelar-evento/validacion.md) |
| CU-08 Emitir y enviar boletas | 22 de 22 | [14 de 14](../../../specs/008-emitir-boletas/validacion.md) |
| CU-09 Vencer reservas | 13 de 13 | [17 de 17](../../../specs/009-vencer-reservas/validacion.md) |
| CU-10 Procesar la confirmación | 16 de 16 | [22 de 22](../../../specs/010-procesar-confirmacion/validacion.md) |
| CU-11 Consultar el estado | 14 de 14 | [12 de 12](../../../specs/011-consultar-estado-reserva/validacion.md) |
| CU-12 Acceso a la administración | 13 de 13 | [11 de 11](../../../specs/012-acceso-administracion/validacion.md) |

Además: CU03-E06 validado (T-03-06), CU-07 revalidado después de CU-10 (T-07-24), el margen de sobreventa cerrado (T-07-25) y la arquitectura actualizada (E-08).

## 2. Qué salió bien

- No hubo que aplicar el orden de recorte: entraron también CU-02 y CU-11, que estaban para "si sobra tiempo".
- La publicación simultánea que venía de la iteración 1 quedó corregida (DT-09).
- La validación de CU-10 anotó un riesgo de sobreventa deducido del código; se reprodujo y se corrigió en la misma iteración (DT-10, T-07-25).
- Cambiar de pasarela sigue siendo cosa de configuración: CU-10 se validó con las dos.
- La regla de dependencia se mantuvo (4 contratos de import-linter).

## 3. Qué no salió bien

- El trabajo se volvió a concentrar: de los 41 pull requests integrados del 05 al 09/12, 36 entraron el 08 y el 09 (hora de Colombia).
- Las horas reales no se anotaron por tarea: solo se conocen por día (sección 4).
- El equipo usó cerca de 66 h, más que las 60 h estimadas y las 57,6 h de capacidad.
- La estimación quedó corta en los casos de uso con detalle: CU-04 pasó de 8 h a 12,25 h, CU-02 de 3 h a 4,5 h y CU-11 de 3 h a 3,75 h.
- El trabajo estimado (60 h) superó la capacidad (57,6 h).
- Varias validaciones se revisaron al cierre, y 8 líneas USO_IA quedaron sin la parte de las correcciones.

## 4. Horas estimadas frente a reales

**Horas reales declaradas por el equipo.** Son aproximadas y no hay medición por tarea. Los tres trabajaron en el mismo horario.

| Día | Horario | Por persona | Equipo (3 personas) |
|---|---|---|---|
| 05/12 | | cerca de 3 h | cerca de 9 h |
| 06/12 | | cerca de 3 h | cerca de 9 h |
| 08/12 | 3:00 p. m. a 10:00 p. m. | cerca de 7 h | cerca de 21 h |
| 09/12 | 3:00 p. m. a 12:00 de la noche (plazo máximo) | cerca de 9 h | cerca de 27 h |
| **Total** | | **cerca de 22 h** | **cerca de 66 h** |

Las del 09/12 incluyen el horario previsto hasta el cierre.

| Integrante | Estimadas | Reales (aprox.) | Diferencia con las estimadas | Capacidad | Diferencia con la capacidad |
|---|---|---|---|---|---|
| Sergio Velásquez | 20 h | 22 h | +2 h | 19,2 h | +2,8 h |
| Mariana García | 20,75 h | 22 h | +1,25 h | 19,2 h | +2,8 h |
| Bairon Vásquez | 19,25 h | 22 h | +2,75 h | 19,2 h | +2,8 h |
| **Equipo** | **60 h** | **66 h** | **+6 h** | **57,6 h** | **+8,4 h** |

- El equipo usó cerca de 1,1 veces las horas estimadas. En la iteración 1 fueron [1,6 veces](../iteracion-01/retrospectiva.md#4-horas-estimadas-frente-a-reales).
- Las estimadas salen del [cierre de la planeación](planeacion.md#cierre-estimaciones-y-avance-09122026-e-11).

## 5. Acciones de la iteración 1

Las seis acciones de la [retrospectiva anterior](../iteracion-01/retrospectiva.md#7-acciones).

| Acción | Issue | Cómo quedó | Evidencia |
|---|---|---|---|
| 1. Anotar horas reales por tarea y persona | #218 | **No se cumplió** | Los pull requests y el tablero tienen estimaciones; las horas reales solo se conocen por día |
| 2. Completar en USO_IA lo que corrigió la persona | #219 | **A medias** | 13 de 27 pull requests (#225 a #276) lo decían en su descripción; lo demás se completó al consolidar. En la iteración 1 no lo decía ninguno al cierre |
| 3. Integrar durante la semana | #220 | **No se cumplió** | 36 de 41 pull requests en dos días. En la iteración 1 fueron 55 de 68 en un día |
| 4. Validar cada caso de uso apenas se integre | #221 | **Se cumplió** | Cada caso de uso tiene su `validacion.md`, hecho junto con su integración, y CU-07 se revalidó cuando CU-10 lo cambió |
| 5. Decidir cómo corregir la publicación simultánea | #222 | **Se cumplió** | Publicar bloquea el evento (#276, DT-09) |
| 6. Revisar los cinco `validacion.md` | #223 | **Se cumplió** | Revisados el 08/12/2026 (#224, #229) |

## 6. Aprendizajes

- Una validación sirve también para encontrar lo que ningún escenario pide: así apareció la sobreventa.
- Las operaciones que cambian un estado necesitan decidir su bloqueo en el plan (publicar, editar, cancelar, confirmar un pago).
- Descomponer en tareas sube la estimación: conviene estimar los casos de uso con ese margen.
- Lo que no se registra en el momento (horas, correcciones) cuesta reconstruirlo al cierre.

## 7. Lo que queda abierto

La deuda técnica vigente está en la [arquitectura](../../arquitectura.md#9-riesgos-y-deuda-técnica).
