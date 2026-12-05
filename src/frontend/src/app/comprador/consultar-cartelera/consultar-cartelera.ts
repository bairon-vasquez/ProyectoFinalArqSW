import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import { CarteleraApi, EventoEnCartelera } from '../../api/cartelera-api';
import { mensajeDeError } from '../../api/error-api';

registerLocaleData(localeEsCo);

/**
 * Cartelera (CU-05). Muestra lo que entrega la API, en su orden: no filtra eventos ni calcula el
 * cupo. Cada localidad enlaza con el formulario de reserva (CU-06).
 */
@Component({
  selector: 'app-consultar-cartelera',
  imports: [CurrencyPipe, DatePipe, RouterLink],
  templateUrl: './consultar-cartelera.html',
})
export class ConsultarCartelera {
  /** null mientras no llega la respuesta, para no anunciar una cartelera vacía antes de tiempo. */
  protected readonly eventos = signal<EventoEnCartelera[] | null>(null);
  protected readonly error = signal<string | null>(null);

  constructor() {
    inject(CarteleraApi)
      .consultar()
      .subscribe({
        next: (eventos) => this.eventos.set(eventos),
        error: (error: unknown) => this.error.set(mensajeDeError(error)),
      });
  }
}
