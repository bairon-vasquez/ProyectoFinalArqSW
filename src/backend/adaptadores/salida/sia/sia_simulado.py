"""SIA simulado, elegido con SIA=simulado (ADR-005, S-06)."""

import json
import logging
from pathlib import Path

from nucleo.dominio.comprador import TipoPublico
from nucleo.dominio.excepciones import DocumentoNoEncontrado, SIANoDisponible
from nucleo.puertos.salida.consulta_sia import ConsultaSIA

registro = logging.getLogger(__name__)

RAIZ_REPOSITORIO = Path(__file__).resolve().parents[5]
RUTA_DATOS_POR_DEFECTO = Path(__file__).resolve().parent / "datos" / "sia.json"
SIN_RESPUESTA = "sin respuesta"  # P-04 de la spec de CU-06


class SIASimulado(ConsultaSIA):
    """Responde el tipo de público según un archivo JSON documento -> tipo.

    El tipo es "estudiante", "egresado", "ambos", "ninguno" o "sin respuesta". La ruta es la de
    SIA_DATOS y la entrega la raíz de composición; si es relativa, parte de la raíz del
    repositorio.
    """

    def __init__(self, ruta_datos: str | Path = RUTA_DATOS_POR_DEFECTO) -> None:
        self._tipos = _leer_datos(RAIZ_REPOSITORIO / ruta_datos)
        registro.info("SIA activo: simulado")

    def consultar_tipo_publico(self, documento: str) -> TipoPublico:
        if documento not in self._tipos:
            raise DocumentoNoEncontrado(f"El SIA no encontró el documento {documento}.")
        tipo = self._tipos[documento]
        if tipo is None:
            raise SIANoDisponible(f"El SIA no respondió para el documento {documento}.")
        return tipo


def _leer_datos(ruta: Path) -> dict[str, TipoPublico | None]:
    """Lee el archivo del SIA. None marca un documento sin respuesta."""
    datos: dict[str, str] = json.loads(ruta.read_text(encoding="utf-8"))
    return {
        documento: None if valor == SIN_RESPUESTA else TipoPublico(valor)
        for documento, valor in datos.items()
    }
