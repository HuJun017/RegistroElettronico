import { Routes } from '@angular/router';
import { authGuard, docenteGuard } from './core/auth.guard';
import { DocenteComponent } from './pages/docente/docente';
import { StudenteComponent } from './pages/studente/studente';
import { HomeComponent } from './pages/home/home';

export const routes: Routes = [
  { path: '',         component: HomeComponent,       canActivate: [authGuard] },
  { path: 'docente',  component: DocenteComponent,    canActivate: [authGuard, docenteGuard] },
  { path: 'studente', component: StudenteComponent,   canActivate: [authGuard] },
  { path: '**',       redirectTo: '' },
];
