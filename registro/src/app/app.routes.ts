import { Routes } from '@angular/router';
import { authGuard } from './core/auth.guard';
import { Registro } from './pages/registro/registro';

export const routes: Routes = [
  { path: 'registro', component: Registro, canActivate: [authGuard] },
  { path: '**', redirectTo: 'registro' },
];
