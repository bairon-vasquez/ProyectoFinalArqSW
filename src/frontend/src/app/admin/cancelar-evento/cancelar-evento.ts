import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, effect, inject, signal, untracked } from '@angular/core';

import { ClaveAdministracion } from '../../api/clave-administracion';
import { mensajeDeError } from '../../api/error-api';
import { EventoPublicado, EventosApi, ResumenCancelacion } from '../../api/eventos-api';

registerLocaleData(localeEsCo);

/**
 * Eventos publicados con la acción de cancelar (CU-04). Pide confirmar antes, porque no se puede
 * deshacer, y al final muestra el resumen que entrega la API.
 */
@Component({
  selector: 'app-cancelar-evento',
  imports: [CurrencyPipe, DatePipe],
  templateUrl: './cancelar-evento.html',
})
export class CancelarEvento {
  private readonly eventosApi = inject(EventosApi);

  protected readonly clave = inject(ClaveAdministracion).valor;

  /** null mientras no llega la respuesta, para no anunciar una lista vacía antes de tiempo. */
  protected readonly publicados = signal<EventoPublicado[] | null>(null);
  /** Identificador del evento que espera confirmación. */
  protected readonly porConfirmar = signal<number | null>(null);
  protected readonly cancelando = signal(false);
  protected readonly resumen = signal<ResumenCancelacion | null>(null);
  protected readonly error = signal<string | null>(null);

  /** Pide los publicados cada vez que hay una clave nueva (CU-12); sin clave no los pide. */
  constructor() {
    effect(() => {
      if (this.clave() !== null) {
        untracked(() => {
          this.error.set(null);
          this.cargarPublicados();
        });
      }
    });
  }

  protected pedirConfirmacion(eventoId: number): void {
    this.resumen.set(null);
    this.error.set(null);
    this.porConfirmar.set(eventoId);
  }

  protected volver(): void {
    this.porConfirmar.set(null);
  }

  protected confirmar(eventoId: number): void {
    this.cancelando.set(true);
    this.eventosApi.cancelar(eventoId).subscribe({
      next: (resumen) => {
        this.resumen.set(resumen);
        this.terminar();
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.terminar();
      },
    });
  }

  /** La lista se pide de nuevo también tras un error: el evento pudo cambiar de estado. */
  private terminar(): void {
    this.cancelando.set(false);
    this.porConfirmar.set(null);
    if (this.clave() !== null) {
      this.cargarPublicados();
    }
  }

  private cargarPublicados(): void {
    this.publicados.set(null);
    this.eventosApi.listarPublicados().subscribe({
      next: (publicados) => this.publicados.set(publicados),
      error: (error: unknown) => this.error.set(mensajeDeError(error)),
    });
  }
}
