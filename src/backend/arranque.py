"""Raíz de composición (ADR-005): lee la configuración y conecta cada puerto con su adaptador.

Es el único módulo que lee las variables de entorno y que conoce las implementaciones.
"""

import logging
import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from fastapi import FastAPI

from adaptadores.entrada.api.aplicacion import crear_aplicacion
from adaptadores.salida.mensajeria.mensajeria_archivo import MensajeriaArchivo
from adaptadores.salida.mensajeria.mensajeria_consola import MensajeriaConsola
from adaptadores.salida.pasarelas.pasarela_simulada_a import PasarelaSimuladaA
from adaptadores.salida.pasarelas.pasarela_simulada_b import PasarelaSimuladaB
from adaptadores.salida.persistencia.repositorios_sql import (
    RepositorioCompradoresSQL,
    RepositorioEventosSQL,
    RepositorioPagosSQL,
    RepositorioReservasSQL,
)
from adaptadores.salida.persistencia.unidad_trabajo import (
    UnidadDeTrabajoSQLAlchemy,
    crear_fabrica_sesiones,
    crear_motor,
)
from adaptadores.salida.qr.generador_qr_imagen import GeneradorQRImagen
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from adaptadores.salida.reloj.reloj_sistema import RelojSistema
from adaptadores.salida.sia.sia_simulado import SIASimulado
from nucleo.aplicacion.cancelar_evento import ServicioCancelarEvento
from nucleo.aplicacion.consultar_cartelera import ServicioConsultarCartelera
from nucleo.aplicacion.consultar_estado_reserva import ServicioConsultarEstadoReserva
from nucleo.aplicacion.editar_evento import ServicioEditarEvento
from nucleo.aplicacion.emitir_boletas import ServicioEmitirBoletas
from nucleo.aplicacion.pagar_reserva import ServicioPagarReserva
from nucleo.aplicacion.procesar_confirmacion_pago import ServicioProcesarConfirmacionPago
from nucleo.aplicacion.publicar_evento import ServicioPublicarEvento
from nucleo.aplicacion.registrar_evento import ServicioRegistrarEvento
from nucleo.aplicacion.reservar_boletas import ServicioReservarBoletas
from nucleo.aplicacion.vencer_reservas import ServicioVencerReservas
from nucleo.dominio.pago import ResultadoPago
from nucleo.puertos.entrada.cancelar_evento import (
    CancelarEvento,
    ResumenCancelacion,
    SolicitudCancelarEvento,
)
from nucleo.puertos.entrada.consultar_cartelera import ConsultarCartelera, EventoEnCartelera
from nucleo.puertos.entrada.consultar_estado_reserva import (
    ConsultarEstadoReserva,
    EstadoDeReserva,
    SolicitudEstadoReserva,
)
from nucleo.puertos.entrada.editar_evento import EditarEvento, SolicitudEditarEvento
from nucleo.puertos.entrada.pagar_reserva import (
    PagarReserva,
    ResultadoPagarReserva,
    SolicitudPagarReserva,
)
from nucleo.puertos.entrada.procesar_confirmacion_pago import (
    ProcesarConfirmacionPago,
    ResultadoConfirmacion,
)
from nucleo.puertos.entrada.publicar_evento import (
    EventoPublicado,
    PublicarEvento,
    SolicitudPublicarEvento,
)
from nucleo.puertos.entrada.registrar_evento import (
    EventoRegistrado,
    RegistrarEvento,
    SolicitudRegistrarEvento,
)
from nucleo.puertos.entrada.reservar_boletas import (
    ReservaCreada,
    ReservarBoletas,
    SolicitudReserva,
)
from nucleo.puertos.entrada.vencer_reservas import ResultadoVencimiento, VencerReservas
from nucleo.puertos.salida.consulta_sia import ConsultaSIA
from nucleo.puertos.salida.generador_qr import GeneradorQR
from nucleo.puertos.salida.pasarela_pago import PasarelaPago
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioEventos,
    UnidadDeTrabajo,
)
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

RUTA_ENV = Path(__file__).resolve().parents[2] / ".env"

VARIABLES = (
    "PASARELA_PAGO",
    "MENSAJERIA",
    "SIA",
    "RELOJ",
    "DATABASE_URL",
    "CORS_ORIGEN",
    "CLAVE_ADMINISTRACION",
)

LARGO_MINIMO_CLAVE = 16
EXIGENCIA_CLAVE = (
    f"Se exigen {LARGO_MINIMO_CLAVE} caracteres o más, ASCII visibles y sin espacios. "
    "Ver .env.example."
)

# Agregar una pasarela es agregar su importación y una línea aquí (ADR-005).
PASARELAS: dict[str, type[PasarelaPago]] = {
    "simulada_a": PasarelaSimuladaA,
    "simulada_b": PasarelaSimuladaB,
}

# Igual que las pasarelas (EAC-02).
MENSAJERIAS: dict[str, type[ServicioMensajeria]] = {
    "consola": MensajeriaConsola,
    "archivo": MensajeriaArchivo,
}

# DATABASE_URL y CORS_ORIGEN no tienen lista: solo se exige que existan.
VALORES_VALIDOS: dict[str, tuple[str, ...]] = {
    "PASARELA_PAGO": tuple(PASARELAS),
    "MENSAJERIA": tuple(MENSAJERIAS),
    "SIA": ("simulado",),
    "RELOJ": ("sistema", "controlable"),
}


RELOJES: dict[str, type[Reloj]] = {"sistema": RelojSistema, "controlable": RelojControlable}


class ErrorDeConfiguracion(Exception):
    """Falta una variable o su valor no es válido: el backend no arranca."""


@dataclass(frozen=True)
class Configuracion:
    pasarela_pago: str
    mensajeria: str
    sia: str
    reloj: str
    url_base_datos: str
    cors_origen: str
    clave_administracion: str = field(repr=False)
    sia_datos: str | None = None
    """SIA_DATOS es opcional: sin ella, SIASimulado usa su archivo por defecto."""


def leer_archivo_env(ruta: Path) -> dict[str, str]:
    """Lee las líneas CLAVE=valor del archivo. Si no existe, no aporta variables."""
    if not ruta.is_file():
        return {}
    variables: dict[str, str] = {}
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        clave, separador, valor = linea.strip().partition("=")
        if separador and not clave.startswith("#"):
            variables[clave.strip()] = _quitar_comillas(valor.strip())
    return variables


def _quitar_comillas(valor: str) -> str:
    if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
        return valor[1:-1]
    return valor


def _revisar_variable(nombre: str, valor: str) -> str | None:
    """Devuelve el problema de la variable, o None si es válida."""
    if nombre == "CLAVE_ADMINISTRACION":
        return _revisar_clave(valor)
    validos = VALORES_VALIDOS.get(nombre)
    ayuda = f"Valores válidos: {', '.join(validos)}." if validos else "Ver .env.example."
    if not valor:
        return f"Falta la variable {nombre}. {ayuda}"
    if validos and valor not in validos:
        return f"La variable {nombre} tiene un valor no válido: '{valor}'. {ayuda}"
    return None


def _revisar_clave(clave: str) -> str | None:
    """Como _revisar_variable, pero el problema nunca incluye el valor recibido (CU-12)."""
    if not clave:
        return f"Falta la variable CLAVE_ADMINISTRACION. {EXIGENCIA_CLAVE}"
    if len(clave) < LARGO_MINIMO_CLAVE or not all("!" <= caracter <= "~" for caracter in clave):
        return f"La variable CLAVE_ADMINISTRACION no es válida. {EXIGENCIA_CLAVE}"
    return None


def validar_configuracion(variables: Mapping[str, str]) -> Configuracion:
    """Valida las siete variables e informa todos los problemas a la vez."""
    valores = {nombre: variables.get(nombre, "").strip() for nombre in VARIABLES}
    problemas = [p for nombre, valor in valores.items() if (p := _revisar_variable(nombre, valor))]
    if problemas:
        raise ErrorDeConfiguracion("El backend no arranca:\n- " + "\n- ".join(problemas))
    return Configuracion(
        pasarela_pago=valores["PASARELA_PAGO"],
        mensajeria=valores["MENSAJERIA"],
        sia=valores["SIA"],
        reloj=valores["RELOJ"],
        url_base_datos=valores["DATABASE_URL"],
        cors_origen=valores["CORS_ORIGEN"],
        clave_administracion=valores["CLAVE_ADMINISTRACION"],
        sia_datos=variables.get("SIA_DATOS", "").strip() or None,
    )


def cargar_configuracion(
    ruta_env: Path = RUTA_ENV, entorno: Mapping[str, str] = os.environ
) -> Configuracion:
    """Lee el .env y lo completa con el entorno del proceso, que tiene prioridad."""
    return validar_configuracion({**leer_archivo_env(ruta_env), **entorno})


def crear_pasarela_pago(configuracion: Configuracion) -> PasarelaPago:
    return PASARELAS[configuracion.pasarela_pago]()


def crear_servicio_mensajeria(configuracion: Configuracion) -> ServicioMensajeria:
    return MENSAJERIAS[configuracion.mensajeria]()


def crear_generador_qr() -> GeneradorQR:
    """Tiene un solo adaptador, así que no se elige en el .env."""
    return GeneradorQRImagen()


def crear_consulta_sia(configuracion: Configuracion) -> ConsultaSIA:
    if configuracion.sia_datos is None:
        return SIASimulado()
    return SIASimulado(configuracion.sia_datos)


def crear_reloj(valor: str) -> Reloj:
    """Crea el reloj que indica RELOJ. Se llama una sola vez: todos comparten esa instancia."""
    if problema := _revisar_variable("RELOJ", valor):
        raise ErrorDeConfiguracion(f"El backend no arranca:\n- {problema}")
    return RELOJES[valor]()


def crear_unidad_de_trabajo(configuracion: Configuracion) -> UnidadDeTrabajo:
    """No abre ninguna conexión: la sesión se crea al entrar en el bloque `with`."""
    motor = crear_motor(configuracion.url_base_datos)
    return UnidadDeTrabajoSQLAlchemy(crear_fabrica_sesiones(motor))


def crear_persistencia_datos_demo(
    configuracion: Configuracion,
) -> tuple[UnidadDeTrabajo, RepositorioEventos, RepositorioCompradores]:
    """Los repositorios trabajan dentro de la unidad de trabajo que se entrega con ellos."""
    motor = crear_motor(configuracion.url_base_datos)
    unidad = UnidadDeTrabajoSQLAlchemy(crear_fabrica_sesiones(motor))
    return unidad, RepositorioEventosSQL(unidad), RepositorioCompradoresSQL(unidad)


class ReservarBoletasPorSolicitud(ReservarBoletas):
    """Usa un servicio nuevo en cada llamada. La unidad de trabajo guarda una sola sesión por
    instancia, así que dos solicitudes simultáneas no la pueden compartir."""

    def __init__(self, crear_servicio: Callable[[], ReservarBoletas]) -> None:
        self._crear_servicio = crear_servicio

    def reservar(self, solicitud: SolicitudReserva) -> ReservaCreada:
        return self._crear_servicio().reservar(solicitud)


def crear_reservar_boletas(configuracion: Configuracion, reloj: Reloj) -> ReservarBoletas:
    """El motor, el SIA y el reloj se comparten; la unidad de trabajo y sus repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))
    sia = crear_consulta_sia(configuracion)

    def crear_servicio() -> ReservarBoletas:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioReservarBoletas(
            unidad,
            RepositorioEventosSQL(unidad),
            RepositorioCompradoresSQL(unidad),
            RepositorioReservasSQL(unidad),
            sia,
            reloj,
        )

    return ReservarBoletasPorSolicitud(crear_servicio)


class RegistrarEventoPorPeticion(RegistrarEvento):
    """Crea un servicio por llamada: dos peticiones simultáneas no comparten la sesión."""

    def __init__(self, crear_servicio: Callable[[], RegistrarEvento]) -> None:
        self._crear_servicio = crear_servicio

    def registrar(self, solicitud: SolicitudRegistrarEvento) -> EventoRegistrado:
        return self._crear_servicio().registrar(solicitud)


def crear_registrar_evento(configuracion: Configuracion, reloj: Reloj) -> RegistrarEvento:
    """El motor de conexiones se crea una vez; la unidad de trabajo, en cada petición."""
    fabrica = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))

    def crear_servicio() -> RegistrarEvento:
        unidad_de_trabajo = UnidadDeTrabajoSQLAlchemy(fabrica)
        eventos = RepositorioEventosSQL(unidad_de_trabajo)
        return ServicioRegistrarEvento(unidad_de_trabajo, eventos, reloj)

    return RegistrarEventoPorPeticion(crear_servicio)


class PublicarEventoPorSolicitud(PublicarEvento):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], PublicarEvento]) -> None:
        self._crear_servicio = crear_servicio

    def publicar(self, solicitud: SolicitudPublicarEvento) -> EventoPublicado:
        return self._crear_servicio().publicar(solicitud)

    def listar_borradores(self) -> tuple[EventoPublicado, ...]:
        return self._crear_servicio().listar_borradores()


def crear_publicar_evento(configuracion: Configuracion, reloj: Reloj) -> PublicarEvento:
    """El motor y el reloj se comparten; la unidad de trabajo y sus repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))

    def crear_servicio() -> PublicarEvento:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioPublicarEvento(unidad, RepositorioEventosSQL(unidad), reloj)

    return PublicarEventoPorSolicitud(crear_servicio)


class PagarReservaPorSolicitud(PagarReserva):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], PagarReserva]) -> None:
        self._crear_servicio = crear_servicio

    def pagar(self, solicitud: SolicitudPagarReserva) -> ResultadoPagarReserva:
        return self._crear_servicio().pagar(solicitud)


def crear_pagar_reserva(configuracion: Configuracion, reloj: Reloj) -> PagarReserva:
    """El motor, la pasarela, el reloj, la mensajería y el generador de QR se comparten; la
    unidad de trabajo y sus repositorios no.

    El pago y la emisión de una solicitud reciben la misma unidad de trabajo, para que las boletas
    entren en la transacción que confirma el pago (ADR-006).
    """
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))
    pasarela = crear_pasarela_pago(configuracion)
    mensajeria = crear_servicio_mensajeria(configuracion)
    generador_qr = crear_generador_qr()
    confirmacion = crear_procesar_confirmacion(configuracion, reloj, pasarela)

    def crear_servicio() -> PagarReserva:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        reservas = RepositorioReservasSQL(unidad)
        boletas = ServicioEmitirBoletas(
            unidad, reservas, RepositorioCompradoresSQL(unidad), generador_qr, mensajeria
        )
        return ServicioPagarReserva(
            unidad,
            RepositorioEventosSQL(unidad),
            reservas,
            RepositorioPagosSQL(unidad),
            pasarela,
            reloj,
            boletas,
            confirmacion,
        )

    return PagarReservaPorSolicitud(crear_servicio)


class ProcesarConfirmacionPorSolicitud(ProcesarConfirmacionPago):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], ProcesarConfirmacionPago]) -> None:
        self._crear_servicio = crear_servicio

    def procesar_notificacion(self, resultado: ResultadoPago) -> ResultadoConfirmacion:
        return self._crear_servicio().procesar_notificacion(resultado)

    def procesar_aprobacion_tardia(self, pago_id: int, referencia: str) -> ResultadoConfirmacion:
        return self._crear_servicio().procesar_aprobacion_tardia(pago_id, referencia)


def crear_procesar_confirmacion(
    configuracion: Configuracion, reloj: Reloj, pasarela: PasarelaPago
) -> ProcesarConfirmacionPago:
    """El motor, la pasarela, el reloj, la mensajería y el generador de QR se comparten; la
    unidad de trabajo y sus repositorios no.

    La confirmación y la emisión de una solicitud reciben la misma unidad de trabajo, para que las
    boletas entren en la transacción que confirma el pago (ADR-006).
    """
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))
    mensajeria = crear_servicio_mensajeria(configuracion)
    generador_qr = crear_generador_qr()

    def crear_servicio() -> ProcesarConfirmacionPago:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        reservas = RepositorioReservasSQL(unidad)
        compradores = RepositorioCompradoresSQL(unidad)
        boletas = ServicioEmitirBoletas(unidad, reservas, compradores, generador_qr, mensajeria)
        return ServicioProcesarConfirmacionPago(
            unidad,
            RepositorioEventosSQL(unidad),
            compradores,
            reservas,
            RepositorioPagosSQL(unidad),
            pasarela,
            mensajeria,
            reloj,
            boletas,
        )

    return ProcesarConfirmacionPorSolicitud(crear_servicio)


class ConsultarCarteleraPorSolicitud(ConsultarCartelera):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], ConsultarCartelera]) -> None:
        self._crear_servicio = crear_servicio

    def consultar(self) -> tuple[EventoEnCartelera, ...]:
        return self._crear_servicio().consultar()


def crear_consultar_cartelera(configuracion: Configuracion, reloj: Reloj) -> ConsultarCartelera:
    """El motor y el reloj se comparten; la unidad de trabajo y sus repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))

    def crear_servicio() -> ConsultarCartelera:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioConsultarCartelera(
            unidad, RepositorioEventosSQL(unidad), RepositorioReservasSQL(unidad), reloj
        )

    return ConsultarCarteleraPorSolicitud(crear_servicio)


class VencerReservasPorCiclo(VencerReservas):
    """Usa un servicio nuevo en cada ciclo: la unidad de trabajo usa una sesión por instancia."""

    def __init__(self, crear_servicio: Callable[[], VencerReservas]) -> None:
        self._crear_servicio = crear_servicio

    def vencer(self) -> ResultadoVencimiento:
        return self._crear_servicio().vencer()


def crear_vencer_reservas(configuracion: Configuracion, reloj: Reloj) -> VencerReservas:
    """El motor, el reloj y la mensajería se comparten; la unidad de trabajo y sus repositorios
    no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))
    mensajeria = crear_servicio_mensajeria(configuracion)

    def crear_servicio() -> VencerReservas:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioVencerReservas(
            unidad,
            RepositorioReservasSQL(unidad),
            RepositorioPagosSQL(unidad),
            RepositorioCompradoresSQL(unidad),
            mensajeria,
            reloj,
        )

    return VencerReservasPorCiclo(crear_servicio)


class CancelarEventoPorSolicitud(CancelarEvento):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], CancelarEvento]) -> None:
        self._crear_servicio = crear_servicio

    def cancelar(self, solicitud: SolicitudCancelarEvento) -> ResumenCancelacion:
        return self._crear_servicio().cancelar(solicitud)

    def listar_publicados(self) -> tuple[EventoPublicado, ...]:
        return self._crear_servicio().listar_publicados()


def crear_cancelar_evento(configuracion: Configuracion, reloj: Reloj) -> CancelarEvento:
    """El motor, la pasarela, el reloj y la mensajería se comparten; la unidad de trabajo y sus
    repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))
    pasarela = crear_pasarela_pago(configuracion)
    mensajeria = crear_servicio_mensajeria(configuracion)

    def crear_servicio() -> CancelarEvento:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioCancelarEvento(
            unidad,
            RepositorioEventosSQL(unidad),
            RepositorioCompradoresSQL(unidad),
            RepositorioReservasSQL(unidad),
            RepositorioPagosSQL(unidad),
            pasarela,
            mensajeria,
            reloj,
        )

    return CancelarEventoPorSolicitud(crear_servicio)


class ConsultarEstadoReservaPorSolicitud(ConsultarEstadoReserva):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], ConsultarEstadoReserva]) -> None:
        self._crear_servicio = crear_servicio

    def consultar(self, solicitud: SolicitudEstadoReserva) -> EstadoDeReserva:
        return self._crear_servicio().consultar(solicitud)


def crear_consultar_estado_reserva(
    configuracion: Configuracion, reloj: Reloj
) -> ConsultarEstadoReserva:
    """El motor y el reloj se comparten; la unidad de trabajo y sus repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))

    def crear_servicio() -> ConsultarEstadoReserva:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioConsultarEstadoReserva(
            unidad,
            RepositorioEventosSQL(unidad),
            RepositorioReservasSQL(unidad),
            RepositorioPagosSQL(unidad),
            reloj,
        )

    return ConsultarEstadoReservaPorSolicitud(crear_servicio)


class EditarEventoPorSolicitud(EditarEvento):
    """Usa un servicio nuevo en cada llamada, por la misma razón que ReservarBoletasPorSolicitud."""

    def __init__(self, crear_servicio: Callable[[], EditarEvento]) -> None:
        self._crear_servicio = crear_servicio

    def editar(self, solicitud: SolicitudEditarEvento) -> EventoRegistrado:
        return self._crear_servicio().editar(solicitud)


def crear_editar_evento(configuracion: Configuracion, reloj: Reloj) -> EditarEvento:
    """El motor y el reloj se comparten; la unidad de trabajo y sus repositorios no."""
    sesiones = crear_fabrica_sesiones(crear_motor(configuracion.url_base_datos))

    def crear_servicio() -> EditarEvento:
        unidad = UnidadDeTrabajoSQLAlchemy(sesiones)
        return ServicioEditarEvento(unidad, RepositorioEventosSQL(unidad), reloj)

    return EditarEventoPorSolicitud(crear_servicio)


def crear_app() -> FastAPI:
    """Punto de arranque de la API: uvicorn arranque:crear_app --factory --app-dir src/backend."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
    configuracion = cargar_configuracion()
    reloj = crear_reloj(configuracion.reloj)
    reloj_demo = reloj if isinstance(reloj, RelojControlable) else None
    pasarela = crear_pasarela_pago(configuracion)
    confirmacion = crear_procesar_confirmacion(configuracion, reloj, pasarela)
    return crear_aplicacion(
        configuracion.cors_origen,
        reloj_demo,
        pagar_reserva=crear_pagar_reserva(configuracion, reloj),
        reservar_boletas=crear_reservar_boletas(configuracion, reloj),
        registrar_evento=crear_registrar_evento(configuracion, reloj),
        consultar_cartelera=crear_consultar_cartelera(configuracion, reloj),
        publicar_evento=crear_publicar_evento(configuracion, reloj),
        vencer_reservas=crear_vencer_reservas(configuracion, reloj),
        clave_administracion=configuracion.clave_administracion,
        procesar_confirmacion=confirmacion,
        pasarela_pago=pasarela,
        cancelar_evento=crear_cancelar_evento(configuracion, reloj),
        consultar_estado=crear_consultar_estado_reserva(configuracion, reloj),
        editar_evento=crear_editar_evento(configuracion, reloj),
    )
