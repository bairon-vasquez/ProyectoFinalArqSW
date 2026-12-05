import { Routes } from '@angular/router';

import { PublicarEvento } from './publicar-evento/publicar-evento';
import { RegistrarEvento } from './registrar-evento/registrar-evento';

export const rutasAdmin: Routes = [
  { path: '', component: RegistrarEvento },
  { path: 'borradores', component: PublicarEvento },
];
