import { Routes } from '@angular/router';

import { AccesoAdministracion } from './acceso-administracion/acceso-administracion';
import { CancelarEvento } from './cancelar-evento/cancelar-evento';
import { PublicarEvento } from './publicar-evento/publicar-evento';
import { RegistrarEvento } from './registrar-evento/registrar-evento';

export const rutasAdmin: Routes = [
  {
    path: '',
    component: AccesoAdministracion,
    children: [
      { path: '', component: RegistrarEvento },
      { path: 'borradores', component: PublicarEvento },
      { path: 'publicados', component: CancelarEvento },
    ],
  },
];
