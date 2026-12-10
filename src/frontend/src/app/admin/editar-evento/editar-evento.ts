import { Component, effect, inject, signal, untracked } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { ClaveAdministracion } from '../../api/clave-administracion';
import { mensajeDeError } from '../../api/error-api';
import { EventoRegistrado, EventosApi } from '../../api/eventos-api';

/**
 * Formulario para editar un borrador (CU-02), con sus datos actuales. No valida nada: envía el
 * evento completo y muestra lo que responde el backend.
 */
@Component({
  selector: 'app-editar-evento',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './editar-evento.html',
})
export class EditarEvento {
  private readonly eventosApi = inject(EventosApi);
  private readonly formularios = inject(FormBuilder);

  protected readonly eventoId = Number(inject(ActivatedRoute).snapshot.paramMap.get('eventoId'));
  protected readonly clave = inject(ClaveAdministracion).valor;

  protected readonly formulario = this.formularios.group({
    nombre: this.formularios.nonNullable.control(''),
    fecha: this.formularios.nonNullable.control(''),
    hora_inicio: this.formularios.nonNullable.control(''),
    lugar: this.formularios.nonNullable.control(''),
    localidades: this.formularios.array([this.nuevaLocalidad()]),
  });

  protected readonly cargado = signal(false);
  protected readonly enviando = signal(false);
  protected readonly guardado = signal<EventoRegistrado | null>(null);
  protected readonly error = signal<string | null>(null);

  /** Carga el borrador cuando hay clave (CU-12); no vuelve a pisar lo ya escrito. */
  constructor() {
    effect(() => {
      if (this.clave() !== null) {
        untracked(() => {
          this.error.set(null);
          if (!this.cargado()) {
            this.cargar();
          }
        });
      }
    });
  }

  protected get localidades() {
    return this.formulario.controls.localidades;
  }

  protected agregarLocalidad(): void {
    this.localidades.push(this.nuevaLocalidad());
  }

  protected quitarLocalidad(indice: number): void {
    this.localidades.removeAt(indice);
  }

  protected guardar(): void {
    this.enviando.set(true);
    this.guardado.set(null);
    this.error.set(null);
    this.eventosApi.editar(this.eventoId, this.formulario.getRawValue()).subscribe({
      next: (evento) => {
        this.guardado.set(evento);
        this.enviando.set(false);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.enviando.set(false);
      },
    });
  }

  private cargar(): void {
    this.eventosApi.listarBorradores().subscribe({
      next: (borradores) => {
        const evento = borradores.find((borrador) => borrador.id === this.eventoId);
        if (evento) {
          this.llenar(evento);
        } else {
          this.error.set(`El evento ${this.eventoId} no está en borrador.`);
        }
      },
      error: (error: unknown) => this.error.set(mensajeDeError(error)),
    });
  }

  private llenar(evento: EventoRegistrado): void {
    this.localidades.clear();
    for (const { nombre, aforo, precio } of evento.localidades) {
      const localidad = this.nuevaLocalidad();
      localidad.setValue({ nombre, aforo, precio });
      this.localidades.push(localidad);
    }
    this.formulario.patchValue({
      nombre: evento.nombre,
      fecha: evento.fecha,
      // El campo de hora no usa los segundos.
      hora_inicio: evento.hora_inicio.slice(0, 5),
      lugar: evento.lugar,
    });
    this.cargado.set(true);
  }

  private nuevaLocalidad() {
    return this.formularios.group({
      nombre: this.formularios.nonNullable.control(''),
      aforo: this.formularios.control<number | null>(null),
      precio: this.formularios.control<number | null>(null),
    });
  }
}
