"""Puerto de salida ConsultaSIA (ADR-005)."""

from abc import ABC, abstractmethod

from nucleo.dominio.comprador import TipoPublico


class ConsultaSIA(ABC):
    """Consulta en el SIA el tipo de público de un documento (RN-09, S-04)."""

    @abstractmethod
    def consultar_tipo_publico(self, documento: str) -> TipoPublico:
        """Devuelve el tipo de público del documento.

        Lanza SIANoDisponible si el SIA no responde y DocumentoNoEncontrado si no encuentra el
        documento; en ambos casos el servicio aplica la tarifa general con aviso (S-05).
        """
