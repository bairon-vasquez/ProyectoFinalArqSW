import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

import { mensajeDeError } from '../../api/error-api';
import { PagosApi, ResultadoPagarReserva } from '../../api/pagos-api';
import { leerResumenReserva } from './resumen-reserva';

registerLocaleData(localeEsCo);

/** Pantalla de pago (CU-07). No valida plazos ni calcula montos: eso lo decide el backend. */
@Component({
  selector: 'app-pagar-reserva',
  imports: [CurrencyPipe, DatePipe],
  templateUrl: './pagar-reserva.html',
})
export class PagarReserva {
  private readonly pagosApi = inject(PagosApi);

  protected readonly reservaId = Number(inject(ActivatedRoute).snapshot.paramMap.get('reservaId'));
  protected readonly resumen = leerResumenReserva(history.state);

  protected readonly enviando = signal(false);
  protected readonly resultado = signal<ResultadoPagarReserva | null>(null);
  protected readonly error = signal<string | null>(null);

  protected pagar(): void {
    this.enviando.set(true);
    this.resultado.set(null);
    this.error.set(null);
    this.pagosApi.pagar(this.reservaId).subscribe({
      next: (resultado) => {
        this.resultado.set(resultado);
        this.enviando.set(false);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.enviando.set(false);
      },
    });
  }
}
