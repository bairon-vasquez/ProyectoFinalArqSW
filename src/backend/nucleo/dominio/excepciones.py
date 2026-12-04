"""Excepciones del dominio (estandares.md, sección 5).

Las excepciones de cada caso de uso heredan de ErrorDeDominio y las agrega su tarea.
"""


class ErrorDeDominio(Exception):
    """Raíz de todas las excepciones del dominio. La API la traduce a HTTP en errores.py."""


# --- CU-06 Reservar boletas (plan de CU-06, tabla de errores) ---


class LocalidadNoEncontrada(ErrorDeDominio):
    """La localidad pedida no existe (CU06-E20)."""


class EventoNoDisponible(ErrorDeDominio):
    """El evento está en borrador o cancelado y no admite reservas (RN-02, CU06-E15)."""


class VentaCerrada(ErrorDeDominio):
    """Desde la hora de inicio del evento no se aceptan reservas ni pagos (RN-11)."""


class CantidadInvalida(ErrorDeDominio):
    """Una reserva debe tener entre 1 y 4 boletas (RN-05, CU06-E08)."""


class LimiteBoletasExcedido(ErrorDeDominio):
    """El comprador pasaría de 4 boletas en el evento (RN-04, CU06-E09, E10, E14)."""


class CupoAgotado(ErrorDeDominio):
    """No hay cupo suficiente en la localidad (RN-03, CU06-E12, E13)."""


class SIANoDisponible(ErrorDeDominio):
    """El SIA no respondió. El servicio aplica tarifa general con aviso (S-05, CU06-E06)."""


class DocumentoNoEncontrado(ErrorDeDominio):
    """El SIA no encontró el documento. Tarifa general con aviso (S-05, CU06-E07)."""
