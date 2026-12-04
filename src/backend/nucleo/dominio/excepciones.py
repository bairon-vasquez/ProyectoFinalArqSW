"""Excepciones del dominio (estandares.md, sección 5).

Las excepciones de cada caso de uso heredan de ErrorDeDominio y las agrega su tarea.
"""


class ErrorDeDominio(Exception):
    """Raíz de todas las excepciones del dominio. La API la traduce a HTTP en errores.py."""
