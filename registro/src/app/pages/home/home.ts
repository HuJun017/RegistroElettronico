import { Component, inject, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../../core/auth.service';

@Component({ selector: 'app-home', standalone: true, template: '' })
export class HomeComponent implements OnInit {
  private auth = inject(AuthService);
  private router = inject(Router);

  ngOnInit(): void {
    if (this.auth.hasRole('docente')) {
      this.router.navigate(['/docente']);
    } else {
      this.router.navigate(['/studente']);
    }
  }
}
