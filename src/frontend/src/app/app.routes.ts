import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'comprador' },
  {
    path: 'admin',
    loadChildren: () => import('./admin/admin.routes').then((m) => m.rutasAdmin),
  },
  {
    path: 'comprador',
    loadChildren: () => import('./comprador/comprador.routes').then((m) => m.rutasComprador),
  },
];
