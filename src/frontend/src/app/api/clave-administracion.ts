import { Injectable, signal } from '@angular/core';

const ENTRADA = 'clave-administracion';

/**
 * Clave de administración escrita por el organizador (CU-12). Vive en sessionStorage: dura lo que
 * dure la pestaña. No decide si es correcta: eso lo responde la API.
 */
@Injectable({ providedIn: 'root' })
export class ClaveAdministracion {
  private readonly clave = signal(sessionStorage.getItem(ENTRADA));

  /** null si no hay clave guardada. */
  readonly valor = this.clave.asReadonly();

  guardar(clave: string): void {
    sessionStorage.setItem(ENTRADA, clave);
    this.clave.set(clave);
  }

  olvidar(): void {
    sessionStorage.removeItem(ENTRADA);
    this.clave.set(null);
  }
}
