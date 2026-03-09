import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AuthService } from '../core/auth.service';

export interface Studente {
  id: number;
  nome: string;
  username: string;
}

export interface Voto {
  id: number;
  studente_id: number;
  studente_nome: string;
  materia: string;
  voto: number;
  data: string;
  note: string;
}

export interface Assenza {
  id: number;
  studente_id: number;
  studente_nome: string;
  data: string;
}

const API = 'http://localhost:5000';

@Injectable({ providedIn: 'root' })
export class RegistroService {
  private http = inject(HttpClient);
  private auth = inject(AuthService);

  private headers(): HttpHeaders {
    return new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` });
  }

  getStudenti(): Observable<{ studenti: Studente[] }> {
    return this.http.get<{ studenti: Studente[] }>(`${API}/registro/studenti`, {
      headers: this.headers(),
    });
  }

  getMaterie(): Observable<{ materie: string[] }> {
    return this.http.get<{ materie: string[] }>(`${API}/registro/materie`, {
      headers: this.headers(),
    });
  }

  getVoti(studenteId?: number): Observable<{ voti: Voto[] }> {
    let params = new HttpParams();
    if (studenteId) params = params.set('studente_id', studenteId);
    return this.http.get<{ voti: Voto[] }>(`${API}/registro/voti`, {
      headers: this.headers(),
      params,
    });
  }

  addVoto(payload: {
    studente_id: number;
    materia: string;
    voto: number;
    data: string;
    note: string;
  }): Observable<Voto> {
    return this.http.post<Voto>(`${API}/registro/voti`, payload, {
      headers: this.headers(),
    });
  }

  deleteVoto(id: number): Observable<void> {
    return this.http.delete<void>(`${API}/registro/voti/${id}`, {
      headers: this.headers(),
    });
  }

  getAssenze(studenteId?: number): Observable<{ assenze: Assenza[] }> {
    let params = new HttpParams();
    if (studenteId) params = params.set('studente_id', studenteId);
    return this.http.get<{ assenze: Assenza[] }>(`${API}/registro/assenze`, {
      headers: this.headers(),
      params,
    });
  }

  addAssenza(studenteId: number, data: string): Observable<Assenza> {
    return this.http.post<Assenza>(
      `${API}/registro/assenze`,
      { studente_id: studenteId, data },
      { headers: this.headers() }
    );
  }

  deleteAssenza(id: number): Observable<void> {
    return this.http.delete<void>(`${API}/registro/assenze/${id}`, {
      headers: this.headers(),
    });
  }
}
