import { HttpErrorResponse } from '@angular/common/http';

/** Forma de toda respuesta de error de la API (EsquemaError en el OpenAPI). */
export interface ErrorApi {
  codigo: string;
  mensaje: string;
}

const MENSAJE_SIN_RESPUESTA = 'No se pudo obtener respuesta del servidor. Intente de nuevo.';

/** Devuelve el mensaje que envió la API, sin reinterpretarlo (ADR-003). */
export function mensajeDeError(error: unknown): string {
  if (error instanceof HttpErrorResponse && esErrorApi(error.error)) {
    return error.error.mensaje;
  }
  return MENSAJE_SIN_RESPUESTA;
}

function esErrorApi(cuerpo: unknown): cuerpo is ErrorApi {
  return typeof (cuerpo as Partial<ErrorApi> | null)?.mensaje === 'string';
}
