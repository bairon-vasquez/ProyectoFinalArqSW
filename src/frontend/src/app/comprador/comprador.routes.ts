import { Routes } from '@angular/router';

import { InicioComprador } from './inicio-comprador';
import { PagarReserva } from './pagar-reserva/pagar-reserva';

export const rutasComprador: Routes = [
  { path: '', component: InicioComprador },
  { path: 'pagar/:reservaId', component: PagarReserva },
];
