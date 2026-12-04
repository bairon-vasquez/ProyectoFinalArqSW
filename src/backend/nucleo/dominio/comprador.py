"""Comprador y tipo de público (vista lógica; RN-04, RN-09, S-04, S-10)."""

from dataclasses import dataclass
from enum import Enum


class TipoPublico(Enum):
    """Respuesta del SIA para un documento (S-04)."""

    ESTUDIANTE = "estudiante"
    EGRESADO = "egresado"
    AMBOS = "ambos"
    NINGUNO = "ninguno"


@dataclass
class Comprador:
    """Persona que compra, sin contraseña. El documento la identifica (S-10).

    El correo y el celular se actualizan con los de la última reserva (P-01 de la spec de CU-06).
    """

    documento: str
    correo: str
    celular: str
