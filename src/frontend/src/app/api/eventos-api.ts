import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { MonoTypeOperatorFunction, Observable, tap } from 'rxjs';

import { environment } from '../../environments/environment';
import { ClaveAdministracion } from './clave-administracion';

const CABECERA_CLAVE = 'X-Clave-Administracion';

/** EsquemaLocalidad en el OpenAPI. Un número sin escribir viaja como null y lo rechaza la API. */
export interface DatosLocalidad {
  nombre: string;
  aforo: number | null;
  precio: number | null;
}

/** EsquemaSolicitudEvento en el OpenAPI; conserva los nombres de la API. */
export interface SolicitudEvento {
  nombre: string;
  /** Fecha en formato AAAA-MM-DD. */
  fecha: string;
  /** Hora en formato HH:MM. */
  hora_inicio: string;
  lugar: string;
  localidades: DatosLocalidad[];
}

/** EsquemaLocalidadRegistrada en el OpenAPI. */
export interface LocalidadRegistrada {
  id: number;
  nombre: string;
  aforo: number;
  precio: number;
}

/** EsquemaEventoRegistrado en el OpenAPI. */
export interface EventoRegistrado {
  id: number;
  nombre: string;
  fecha: string;
  /** Hora en formato HH:MM:SS. */
  hora_inicio: string;
  lugar: string;
  estado: string;
  localidades: LocalidadRegistrada[];
}

/** EsquemaEventoPublicado en el OpenAPI: tiene la misma forma que el evento registrado. */
export type EventoPublicado = EventoRegistrado;

/** EsquemaReembolso en el OpenAPI. */
export interface Reembolso {
  documento: string;
  monto: number;
  referencia: string;
}

/** EsquemaResumenCancelacion en el OpenAPI; conserva los nombres de la API. */
export interface ResumenCancelacion {
  evento_id: number;
  nombre: string;
  estado: string;
  reservas_anuladas: number;
  reembolsos_hechos: Reembolso[];
  reembolsos_fallidos: Reembolso[];
  /** Documento de cada comprador al que no se le pudo avisar. */
  avisos_fallidos: string[];
}

/** Cliente de los eventos en la parte de administración (CU-01, CU-03 y CU-04). */
@Injectable({ providedIn: 'root' })
export class EventosApi {
  private readonly http = inject(HttpClient);
  private readonly clave = inject(ClaveAdministracion);

  registrar(solicitud: SolicitudEvento): Observable<EventoRegistrado> {
    return this.http
      .post<EventoRegistrado>(`${environment.urlApi}/eventos`, solicitud, {
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  editar(eventoId: number, solicitud: SolicitudEvento): Observable<EventoRegistrado> {
    return this.http
      .put<EventoRegistrado>(`${environment.urlApi}/eventos/${eventoId}`, solicitud, {
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  listarBorradores(): Observable<EventoPublicado[]> {
    return this.http
      .get<EventoPublicado[]>(`${environment.urlApi}/eventos`, {
        params: { estado: 'borrador' },
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  publicar(eventoId: number): Observable<EventoPublicado> {
    return this.http
      .post<EventoPublicado>(`${environment.urlApi}/eventos/${eventoId}/publicacion`, null, {
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  listarPublicados(): Observable<EventoPublicado[]> {
    return this.http
      .get<EventoPublicado[]>(`${environment.urlApi}/eventos/publicados`, {
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  cancelar(eventoId: number): Observable<ResumenCancelacion> {
    return this.http
      .post<ResumenCancelacion>(`${environment.urlApi}/eventos/${eventoId}/cancelacion`, null, {
        headers: this.cabeceras(),
      })
      .pipe(this.olvidarSiRechaza());
  }

  /** Sin clave guardada no se envía la cabecera y la API responde 401. */
  private cabeceras(): Record<string, string> {
    const clave = this.clave.valor();
    return clave === null ? {} : { [CABECERA_CLAVE]: clave };
  }

  private olvidarSiRechaza<T>(): MonoTypeOperatorFunction<T> {
    return tap<T>({
      error: (error: unknown) => {
        if (error instanceof HttpErrorResponse && error.status === 401) {
          this.clave.olvidar();
        }
      },
    });
  }
}
