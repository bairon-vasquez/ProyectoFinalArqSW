import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

import { ClaveAdministracion } from '../../api/clave-administracion';

/**
 * Contenedor de las pantallas de administración (CU-12): pide la clave u ofrece olvidarla. La
 * pantalla activa queda siempre montada, para no perder lo escrito si la API rechaza la clave.
 */
@Component({
  selector: 'app-acceso-administracion',
  imports: [ReactiveFormsModule, RouterLink, RouterLinkActive, RouterOutlet],
  templateUrl: './acceso-administracion.html',
})
export class AccesoAdministracion {
  private readonly claveAdministracion = inject(ClaveAdministracion);

  protected readonly clave = this.claveAdministracion.valor;
  protected readonly formulario = inject(FormBuilder).nonNullable.group({ clave: '' });

  protected entrar(): void {
    const { clave } = this.formulario.getRawValue();
    if (clave) {
      this.claveAdministracion.guardar(clave);
      this.formulario.reset();
    }
  }

  protected olvidar(): void {
    this.claveAdministracion.olvidar();
  }
}
