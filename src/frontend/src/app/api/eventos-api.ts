import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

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

/** Cliente de los eventos en la parte de administración (CU-01 y CU-03). */
@Injectable({ providedIn: 'root' })
export class EventosApi {
  private readonly http = inject(HttpClient);

  registrar(solicitud: SolicitudEvento): Observable<EventoRegistrado> {
    return this.http.post<EventoRegistrado>(`${environment.urlApi}/eventos`, solicitud);
  }

  listarBorradores(): Observable<EventoPublicado[]> {
    return this.http.get<EventoPublicado[]>(`${environment.urlApi}/eventos`, {
      params: { estado: 'borrador' },
    });
  }

  publicar(eventoId: number): Observable<EventoPublicado> {
    return this.http.post<EventoPublicado>(
      `${environment.urlApi}/eventos/${eventoId}/publicacion`,
      null,
    );
  }
}
