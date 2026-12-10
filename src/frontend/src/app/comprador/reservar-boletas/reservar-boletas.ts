import { CurrencyPipe, DatePipe, registerLocaleData } from '@angular/common';
import localeEsCo from '@angular/common/locales/es-CO';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { CarteleraApi } from '../../api/cartelera-api';
import { mensajeDeError } from '../../api/error-api';
import { ReservaCreada, ReservasApi } from '../../api/reservas-api';
import { ResumenReserva } from '../pagar-reserva/resumen-reserva';

registerLocaleData(localeEsCo);

/**
 * Formulario de reserva (CU-06). No valida cupo, cantidad ni datos, y no calcula montos: envía
 * lo escrito y muestra lo que responde el backend.
 */
@Component({
  selector: 'app-reservar-boletas',
  imports: [CurrencyPipe, DatePipe, ReactiveFormsModule, RouterLink],
  templateUrl: './reservar-boletas.html',
})
export class ReservarBoletas {
  private readonly reservasApi = inject(ReservasApi);
  private readonly router = inject(Router);
  private readonly formularios = inject(FormBuilder);

  protected readonly localidadId = Number(
    inject(ActivatedRoute).snapshot.paramMap.get('localidadId'),
  );
  protected readonly formulario = this.formularios.group({
    cantidad: this.formularios.control<number | null>(1),
    documento: this.formularios.nonNullable.control(''),
    correo: this.formularios.nonNullable.control(''),
    celular: this.formularios.nonNullable.control(''),
  });

  /** Nombres para mostrar; null mientras no llegan o si la cartelera no trae la localidad. */
  protected readonly nombres = signal<{ evento: string; localidad: string } | null>(null);
  protected readonly enviando = signal(false);
  protected readonly reserva = signal<ReservaCreada | null>(null);
  protected readonly error = signal<string | null>(null);

  constructor() {
    this.buscarNombres(inject(CarteleraApi));
  }

  protected reservar(): void {
    this.enviando.set(true);
    this.error.set(null);
    const datos = this.formulario.getRawValue();
    this.reservasApi.reservar({ localidad_id: this.localidadId, ...datos }).subscribe({
      next: (reserva) => {
        this.reserva.set(reserva);
        this.enviando.set(false);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.enviando.set(false);
      },
    });
  }

  /** Si la cartelera falla, la pantalla sigue sirviendo con el número de la localidad. */
  private buscarNombres(carteleraApi: CarteleraApi): void {
    carteleraApi.consultar().subscribe({
      next: (eventos) => {
        for (const evento of eventos) {
          const localidad = evento.localidades.find(({ id }) => id === this.localidadId);
          if (localidad) {
            this.nombres.set({ evento: evento.nombre, localidad: localidad.nombre });
          }
        }
      },
      error: () => this.nombres.set(null),
    });
  }

  /** La pantalla de pago recibe el resumen en el estado de navegación y solo lo muestra. */
  protected irAPagar(reserva: ReservaCreada): void {
    const resumen: ResumenReserva = {
      monto: reserva.monto,
      venceEn: reserva.vence_en,
      avisoTarifaGeneral: reserva.aviso_tarifa_general,
    };
    void this.router.navigate(['/comprador/pagar', reserva.reserva_id], { state: resumen });
  }
}
