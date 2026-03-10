import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../core/auth.service';
import {
  RegistroService,
  Studente,
  Voto,
  Assenza,
} from '../../services/registro.service';

@Component({
  selector: 'app-registro',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './registro.html',
  styleUrl: './registro.css',
})
export class Registro implements OnInit {
  auth = inject(AuthService);
  private svc = inject(RegistroService);

  isProf = this.auth.hasRole('docente');

  activeTab = signal<'voti' | 'assenze'>('voti');

  studenti = signal<Studente[]>([]);
  materie = signal<string[]>([]);
  voti = signal<Voto[]>([]);
  assenze = signal<Assenza[]>([]);

  filtroStudenteId = signal<string>('');

  nuovoVoto = { studente_id: '', materia: '', voto: 6, data: '', note: '' };
  nuovaAssenza = { studente_id: '', data: '' };

  errore = signal('');

  mediaVoti = computed(() => {
    const v = this.voti();
    if (!v.length) return null;
    const sum = v.reduce((acc, cur) => acc + cur.voto, 0);
    return (sum / v.length).toFixed(2);
  });

  ngOnInit(): void {
    if (this.isProf) {
      this.svc.getStudenti().subscribe((r) => this.studenti.set(r.studenti));
    }
    this.svc.getMaterie().subscribe((r) => this.materie.set(r.materie));
    this.caricaVoti();
    this.caricaAssenze();
  }

  caricaVoti(): void {
    const id = this.filtroStudenteId() || undefined;
    this.svc.getVoti(id).subscribe((r) => this.voti.set(r.voti));
  }

  caricaAssenze(): void {
    const id = this.filtroStudenteId() || undefined;
    this.svc.getAssenze(id).subscribe((r) => this.assenze.set(r.assenze));
  }

  onFiltroChange(): void {
    this.caricaVoti();
    this.caricaAssenze();
  }

  addVoto(): void {
    this.errore.set('');
    this.svc.addVoto(this.nuovoVoto).subscribe({
      next: (v) => {
        this.voti.update((list) => [...list, v]);
        this.nuovoVoto = { studente_id: '', materia: '', voto: 6, data: '', note: '' };
      },
      error: (e) => this.errore.set(e.error?.error ?? 'Errore'),
    });
  }

  deleteVoto(id: string): void {
    this.svc.deleteVoto(id).subscribe(() => {
      this.voti.update((list) => list.filter((v) => v._id !== id));
    });
  }

  addAssenza(): void {
    this.errore.set('');
    this.svc.addAssenza(this.nuovaAssenza.studente_id, this.nuovaAssenza.data).subscribe({
      next: (a) => {
        this.assenze.update((list) => [...list, a]);
        this.nuovaAssenza = { studente_id: '', data: '' };
      },
      error: (e) => this.errore.set(e.error?.error ?? 'Errore'),
    });
  }

  deleteAssenza(id: string): void {
    this.svc.deleteAssenza(id).subscribe(() => {
      this.assenze.update((list) => list.filter((a) => a._id !== id));
    });
  }
}
