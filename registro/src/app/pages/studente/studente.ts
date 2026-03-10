import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RegistroService, Voto, Assenza } from '../../services/registro.service';

@Component({
  selector: 'app-studente',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './studente.html',
  styleUrl: './studente.css',
})
export class StudenteComponent implements OnInit {
  private svc = inject(RegistroService);

  activeTab = signal<'voti' | 'assenze'>('voti');
  voti = signal<Voto[]>([]);
  assenze = signal<Assenza[]>([]);

  mediaVoti = computed(() => {
    const v = this.voti();
    if (!v.length) return null;
    return (v.reduce((acc, cur) => acc + cur.voto, 0) / v.length).toFixed(2);
  });

  ngOnInit(): void {
    this.svc.getVoti().subscribe((r) => this.voti.set(r.voti));
    this.svc.getAssenze().subscribe((r) => this.assenze.set(r.assenze));
  }
}
