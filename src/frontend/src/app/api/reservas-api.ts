import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

/** EsquemaSolicitudReserva en el OpenAPI; conserva los nombres de la API. */
export interface SolicitudReserva {
  localidad_id: number;
  cantidad: number | null;
  documento: string;
  correo: string;
  celular: string;
}

/** EsquemaReservaCreada en el OpenAPI. Los montos y el vencimiento los calcula el backend. */
export interface ReservaCreada {
  reserva_id: number;
  localidad_id: number;
  cantidad: number;
  precio_unitario: number;
  con_descuento: boolean;
  monto: number;
  /** Fecha y hora en formato ISO 8601. */
  vence_en: string;
  aviso_tarifa_general: boolean;
}

/** Cliente de POST /reservas (CU-06). */
@Injectable({ providedIn: 'root' })
export class ReservasApi {
  private readonly http = inject(HttpClient);

  reservar(solicitud: SolicitudReserva): Observable<ReservaCreada> {
    return this.http.post<ReservaCreada>(`${environment.urlApi}/reservas`, solicitud);
  }
}
