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

/** Cliente de los eventos en la parte de administración: POST /eventos (CU-01). */
@Injectable({ providedIn: 'root' })
export class EventosApi {
  private readonly http = inject(HttpClient);

  registrar(solicitud: SolicitudEvento): Observable<EventoRegistrado> {
    return this.http.post<EventoRegistrado>(`${environment.urlApi}/eventos`, solicitud);
  }
}
