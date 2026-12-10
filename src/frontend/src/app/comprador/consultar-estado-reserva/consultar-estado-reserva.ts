import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';

import { mensajeDeError } from '../../api/error-api';
import { EstadoDeReserva, ReservasApi } from '../../api/reservas-api';

registerLocaleData(localeEsCo);

/**
 * Consulta de una reserva y de su pago (CU-11). No decide si la reserva venció: muestra lo que
 * responde el backend.
 */
@Component({
  selector: 'app-consultar-estado-reserva',
  imports: [CurrencyPipe, DatePipe, ReactiveFormsModule],
  templateUrl: './consultar-estado-reserva.html',
})
export class ConsultarEstadoReserva {
  private readonly reservasApi = inject(ReservasApi);
  private readonly formularios = inject(FormBuilder);

  protected readonly formulario = this.formularios.group({
    reservaId: this.formularios.control<number | null>(null),
    documento: this.formularios.nonNullable.control(''),
  });

  protected readonly consultando = signal(false);
  protected readonly estado = signal<EstadoDeReserva | null>(null);
  protected readonly error = signal<string | null>(null);

  protected consultar(): void {
    this.consultando.set(true);
    this.estado.set(null);
    this.error.set(null);
    const { reservaId, documento } = this.formulario.getRawValue();
    this.reservasApi.consultarEstado(reservaId, documento).subscribe({
      next: (estado) => {
        this.estado.set(estado);
        this.consultando.set(false);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.consultando.set(false);
      },
    });
  }
}
