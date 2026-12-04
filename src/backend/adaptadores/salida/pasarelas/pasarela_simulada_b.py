"""Pasarela simulada B, elegida con PASARELA_PAGO=simulada_b (ADR-005)."""

from adaptadores.salida.pasarelas.pasarela_simulada_a import PasarelaSimulada


class PasarelaSimuladaB(PasarelaSimulada):
    """Igual que la A, con sus referencias B- y su propio archivo de respuestas."""

    nombre = "simulada_b"
    prefijo = "B"
    archivo_respuestas = "respuestas_b.json"
