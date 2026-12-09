"""Excepciones del dominio (estandares.md, sección 5).

Las excepciones de cada caso de uso heredan de ErrorDeDominio y las agrega su tarea.
"""


class ErrorDeDominio(Exception):
    """Raíz de todas las excepciones del dominio. La API la traduce a HTTP en errores.py."""


# --- CU-01 Registrar evento (plan de CU-01: error de validación, 422) ---


class EventoInvalido(ErrorDeDominio):
    """El registro no cumple una invariante del evento; el mensaje nombra el dato que falla."""


# --- CU-03 Publicar evento (plan de CU-03: 404 y 409) ---


class EventoNoEncontrado(ErrorDeDominio):
    """El evento que se quiere publicar no existe (CU03-E07)."""


class EventoNoEnBorrador(ErrorDeDominio):
    """Solo un evento en BORRADOR se publica (RN-02, CU03-E05, E06)."""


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


# --- CU-07 Pagar reserva (plan de CU-07, tabla de errores; VentaCerrada es la de CU-06) ---


class ReservaNoEncontrada(ErrorDeDominio):
    """La reserva que se quiere pagar no existe (CU07-E11)."""


class ReservaVencida(ErrorDeDominio):
    """La reserva venció: pasaron sus 10 minutos (RN-05, CU07-E06, E07)."""


class PagoPendiente(ErrorDeDominio):
    """La reserva tiene un pago iniciado o pendiente; hay que esperar su respuesta (RN-06)."""


class ReservaYaPagada(ErrorDeDominio):
    """La reserva ya tiene un pago aprobado (RN-06, CU07-E10)."""


class PasarelaNoDisponible(ErrorDeDominio):
    """La pasarela no respondió o falló al cobrar (P-02 de CU-07). La lanza el adaptador; el
    pago queda RECHAZADO y el comprador puede reintentar mientras la reserva esté vigente."""


# --- CU-08 Emitir boletas (plan de CU-08) ---


class CodigoRepetido(ErrorDeDominio):
    """El código de la boleta ya existe. El servicio reintenta con otro (CU08-E08, D-06)."""


class EmisionFallida(ErrorDeDominio):
    """Una boleta no se pudo guardar en 3 intentos: el pago no se confirma (CU08-E09, D-07)."""


# --- CU-10 Procesar la confirmación de la pasarela (plan de CU-10) ---


class PagoNoEncontrado(ErrorDeDominio):
    """La notificación trae una referencia que no es de ningún pago (CU10-E13, P-05)."""


class NotificacionInvalida(ErrorDeDominio):
    """La notificación no tiene el formato de la pasarela. La lanza el adaptador (CU10-E13)."""


# --- CU-04 Cancelar evento (plan de CU-04: 409) ---


class EventoNoPublicado(ErrorDeDominio):
    """Solo se cancela un evento PUBLICADO; el mensaje dice su estado (CU04-E06, E07)."""
