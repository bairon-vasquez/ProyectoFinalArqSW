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

/** EsquemaEstadoDeReserva en el OpenAPI. */
export interface EstadoDeReserva {
  reserva_id: number;
  evento: string;
  /** Fecha en formato AAAA-MM-DD. */
  fecha: string;
  /** Hora en formato HH:MM:SS. */
  hora_inicio: string;
  localidad: string;
  cantidad: number;
  monto: number;
  estado: string;
  /** Fecha y hora en formato ISO 8601. */
  vence_en: string;
  /** Intento de pago más reciente; null si no hay ninguno. */
  pago: { estado: string; referencia: string | null; motivo: string | null } | null;
}

/** Cliente de las reservas (CU-06 y CU-11). */
@Injectable({ providedIn: 'root' })
export class ReservasApi {
  private readonly http = inject(HttpClient);

  reservar(solicitud: SolicitudReserva): Observable<ReservaCreada> {
    return this.http.post<ReservaCreada>(`${environment.urlApi}/reservas`, solicitud);
  }

  /** Un número sin escribir viaja como null y lo rechaza la API. */
  consultarEstado(reservaId: number | null, documento: string): Observable<EstadoDeReserva> {
    return this.http.post<EstadoDeReserva>(`${environment.urlApi}/reservas/consulta`, {
      reserva_id: reservaId,
      documento,
    });
  }
}
