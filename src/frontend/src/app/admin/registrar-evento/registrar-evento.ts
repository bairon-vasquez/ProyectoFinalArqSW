import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';

import { mensajeDeError } from '../../api/error-api';
import { EventoRegistrado, EventosApi } from '../../api/eventos-api';

registerLocaleData(localeEsCo);

/**
 * Formulario de registro de un evento (CU-01). No valida datos, localidades, aforos ni precios:
 * envía lo escrito y muestra lo que responde el backend.
 */
@Component({
  selector: 'app-registrar-evento',
  imports: [CurrencyPipe, DatePipe, ReactiveFormsModule],
  templateUrl: './registrar-evento.html',
})
export class RegistrarEvento {
  private readonly eventosApi = inject(EventosApi);
  private readonly formularios = inject(FormBuilder);

  protected readonly formulario = this.formularios.group({
    nombre: this.formularios.nonNullable.control(''),
    fecha: this.formularios.nonNullable.control(''),
    hora_inicio: this.formularios.nonNullable.control(''),
    lugar: this.formularios.nonNullable.control(''),
    localidades: this.formularios.array([this.nuevaLocalidad()]),
  });

  protected readonly enviando = signal(false);
  protected readonly evento = signal<EventoRegistrado | null>(null);
  protected readonly error = signal<string | null>(null);

  protected get localidades() {
    return this.formulario.controls.localidades;
  }

  protected agregarLocalidad(): void {
    this.localidades.push(this.nuevaLocalidad());
  }

  /** Se pueden quitar todas: que falten localidades lo rechaza el backend. */
  protected quitarLocalidad(indice: number): void {
    this.localidades.removeAt(indice);
  }

  protected registrar(): void {
    this.enviando.set(true);
    this.error.set(null);
    this.eventosApi.registrar(this.formulario.getRawValue()).subscribe({
      next: (evento) => {
        this.evento.set(evento);
        this.enviando.set(false);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.enviando.set(false);
      },
    });
  }

  private nuevaLocalidad() {
    return this.formularios.group({
      nombre: this.formularios.nonNullable.control(''),
      aforo: this.formularios.control<number | null>(null),
      precio: this.formularios.control<number | null>(null),
    });
  }
}
