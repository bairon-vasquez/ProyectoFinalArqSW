import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

/** EsquemaLocalidadEnCartelera en el OpenAPI; conserva los nombres de la API. */
export interface LocalidadEnCartelera {
  /** Es el localidad_id con el que se reserva (CU-06). */
  id: number;
  nombre: string;
  precio: number;
  cupo_disponible: number;
}

/** EsquemaEventoEnCartelera en el OpenAPI. */
export interface EventoEnCartelera {
  id: number;
  nombre: string;
  /** Fecha en formato AAAA-MM-DD. */
  fecha: string;
  /** Hora en formato HH:MM:SS. */
  hora_inicio: string;
  lugar: string;
  localidades: LocalidadEnCartelera[];
}

/** Cliente de GET /cartelera (CU-05). */
@Injectable({ providedIn: 'root' })
export class CarteleraApi {
  private readonly http = inject(HttpClient);

  consultar(): Observable<EventoEnCartelera[]> {
    return this.http.get<EventoEnCartelera[]>(`${environment.urlApi}/cartelera`);
  }
}
