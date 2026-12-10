import { Routes } from '@angular/router';

import { ConsultarCartelera } from './consultar-cartelera/consultar-cartelera';
import { ConsultarEstadoReserva } from './consultar-estado-reserva/consultar-estado-reserva';
import { PagarReserva } from './pagar-reserva/pagar-reserva';
import { ReservarBoletas } from './reservar-boletas/reservar-boletas';

export const rutasComprador: Routes = [
  { path: '', component: ConsultarCartelera },
  { path: 'reservar/:localidadId', component: ReservarBoletas },
  { path: 'pagar/:reservaId', component: PagarReserva },
  { path: 'estado', component: ConsultarEstadoReserva },
];
