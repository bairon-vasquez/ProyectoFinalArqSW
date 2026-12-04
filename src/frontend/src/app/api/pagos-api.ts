import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export type EstadoPago = 'iniciado' | 'pendiente' | 'aprobado' | 'rechazado' | 'reembolsado';

/** EsquemaResultadoPagarReserva en el OpenAPI; conserva los nombres de la API. */
export interface ResultadoPagarReserva {
  reserva_id: number;
  estado: EstadoPago;
  referencia: string | null;
  motivo: string | null;
}

/** Cliente de POST /pagos (CU-07). */
@Injectable({ providedIn: 'root' })
export class PagosApi {
  private readonly http = inject(HttpClient);

  pagar(reservaId: number): Observable<ResultadoPagarReserva> {
    return this.http.post<ResultadoPagarReserva>(`${environment.urlApi}/pagos`, {
      reserva_id: reservaId,
    });
  }
}
