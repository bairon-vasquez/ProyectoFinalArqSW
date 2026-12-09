"""Ruta de las notificaciones de la pasarela de pago (CU-10, ADR-005).

Simula el webhook de una pasarela real. El formato de la notificación lo conoce solo el adaptador
de la pasarela activa, así que agregar una pasarela no cambia esta ruta. No se valida quién la
envía (R-13).
"""

from typing import Any

from fastapi import APIRouter

from adaptadores.entrada.api.esquemas import EsquemaError, EsquemaResultadoConfirmacion
from nucleo.puertos.entrada.procesar_confirmacion_pago import ProcesarConfirmacionPago
from nucleo.puertos.salida.pasarela_pago import PasarelaPago

# Errores para el contrato OpenAPI (plan de CU-10); los traduce errores.py.
ERRORES_DE_LA_NOTIFICACION: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "No hay un pago con esa referencia."},
    422: {"model": EsquemaError, "description": "La notificación no tiene un formato válido."},
    500: {"model": EsquemaError, "description": "No se emitieron las boletas; puede repetirse."},
}


def crear_rutas_notificaciones_pago(
    pasarela: PasarelaPago, procesar_confirmacion: ProcesarConfirmacionPago
) -> APIRouter:
    rutas = APIRouter(tags=["pasarela"])

    @rutas.post("/notificaciones/pagos", responses=ERRORES_DE_LA_NOTIFICACION)
    def notificar(datos: dict[str, Any]) -> EsquemaResultadoConfirmacion:
        """Recibe la confirmación de un pago pendiente. Repetirla no tiene efecto."""
        resultado = pasarela.interpretar_notificacion(datos)
        return EsquemaResultadoConfirmacion.desde_dto(
            procesar_confirmacion.procesar_notificacion(resultado)
        )

    return rutas
