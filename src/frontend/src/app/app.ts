import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter, map } from 'rxjs';

/** Marco de la aplicación: encabezado con la navegación y la pantalla activa. */
@Component({
  selector: 'app-root',
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  template: `
    <header class="encabezado">
      <span class="marca">Boletería cultural</span>
      <nav aria-label="Principal">
        <a routerLink="/comprador" [class.activo]="enCompra()">Cartelera</a>
        <a routerLink="/comprador/estado" routerLinkActive="activo">Consultar mi reserva</a>
        <a routerLink="/admin" routerLinkActive="activo">Administración</a>
      </nav>
    </header>
    <router-outlet />
  `,
})
export class App {
  private readonly router = inject(Router);

  private readonly url = toSignal(
    this.router.events.pipe(
      filter((evento) => evento instanceof NavigationEnd),
      map((evento) => evento.urlAfterRedirects),
    ),
    { initialValue: this.router.url },
  );

  /** La cartelera, la reserva y el pago son la misma sección. */
  protected enCompra(): boolean {
    const url = this.url();
    return url.startsWith('/comprador') && !url.startsWith('/comprador/estado');
  }
}
