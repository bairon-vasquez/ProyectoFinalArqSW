import { Routes } from '@angular/router';

import { InicioComprador } from './inicio-comprador';
import { PagarReserva } from './pagar-reserva/pagar-reserva';
import { ReservarBoletas } from './reservar-boletas/reservar-boletas';

export const rutasComprador: Routes = [
  { path: '', component: InicioComprador },
  { path: 'reservar/:localidadId', component: ReservarBoletas },
  { path: 'pagar/:reservaId', component: PagarReserva },
];
