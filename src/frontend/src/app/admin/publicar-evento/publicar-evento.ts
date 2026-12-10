import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, effect, inject, signal, untracked } from '@angular/core';
import { RouterLink } from '@angular/router';

import { ClaveAdministracion } from '../../api/clave-administracion';
import { mensajeDeError } from '../../api/error-api';
import { EventoPublicado, EventosApi } from '../../api/eventos-api';

registerLocaleData(localeEsCo);

/**
 * Borradores con la acción de publicar (CU-03). No decide qué eventos se pueden publicar: muestra
 * la lista que entrega la API y lo que ella responde a cada publicación.
 */
@Component({
  selector: 'app-publicar-evento',
  imports: [CurrencyPipe, DatePipe, RouterLink],
  templateUrl: './publicar-evento.html',
})
export class PublicarEvento {
  private readonly eventosApi = inject(EventosApi);

  protected readonly clave = inject(ClaveAdministracion).valor;

  /** null mientras no llega la respuesta, para no anunciar una lista vacía antes de tiempo. */
  protected readonly borradores = signal<EventoPublicado[] | null>(null);
  protected readonly publicando = signal(false);
  protected readonly publicado = signal<EventoPublicado | null>(null);
  protected readonly error = signal<string | null>(null);

  /** Pide los borradores cada vez que hay una clave nueva (CU-12); sin clave no los pide. */
  constructor() {
    effect(() => {
      if (this.clave() !== null) {
        untracked(() => {
          this.error.set(null);
          this.cargarBorradores();
        });
      }
    });
  }

  protected publicar(eventoId: number): void {
    this.publicando.set(true);
    this.publicado.set(null);
    this.error.set(null);
    this.eventosApi.publicar(eventoId).subscribe({
      next: (evento) => {
        this.publicado.set(evento);
        this.publicando.set(false);
        this.cargarBorradores();
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.publicando.set(false);
      },
    });
  }

  private cargarBorradores(): void {
    this.borradores.set(null);
    this.eventosApi.listarBorradores().subscribe({
      next: (borradores) => this.borradores.set(borradores),
      error: (error: unknown) => this.error.set(mensajeDeError(error)),
    });
  }
}
