import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AuthService } from '../core/auth.service';
import { environment } from '../../enviroments/enviroments';

export interface Studente {
  _id: string;
  nome: string;
  username: string;
}

export interface Voto {
  _id: string;
  studente_id: string;
  studente_nome: string;
  materia: string;
  voto: number;
  data: string;
  note: string;
}

export interface Assenza {
  _id: string;
  studente_id: string;
  studente_nome: string;
  data: string;
}

const API = environment.apiUrl;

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

  getVoti(studenteId?: string): Observable<{ voti: Voto[] }> {
    let params = new HttpParams();
    if (studenteId) params = params.set('studente_id', studenteId);
    return this.http.get<{ voti: Voto[] }>(`${API}/registro/voti`, {
      headers: this.headers(),
      params,
    });
  }

  addVoto(payload: {
    studente_id: string;
    materia: string;
    voto: number;
    data: string;
    note: string;
  }): Observable<Voto> {
    return this.http.post<Voto>(`${API}/registro/voti`, payload, {
      headers: this.headers(),
    });
  }

  deleteVoto(id: string): Observable<void> {
    return this.http.delete<void>(`${API}/registro/voti/${id}`, {
      headers: this.headers(),
    });
  }

  getAssenze(studenteId?: string): Observable<{ assenze: Assenza[] }> {
    let params = new HttpParams();
    if (studenteId) params = params.set('studente_id', studenteId);
    return this.http.get<{ assenze: Assenza[] }>(`${API}/registro/assenze`, {
      headers: this.headers(),
      params,
    });
  }

  addAssenza(studenteId: string, data: string): Observable<Assenza> {
    return this.http.post<Assenza>(
      `${API}/registro/assenze`,
      { studente_id: studenteId, data },
      { headers: this.headers() }
    );
  }

  deleteAssenza(id: string): Observable<void> {
    return this.http.delete<void>(`${API}/registro/assenze/${id}`, {
      headers: this.headers(),
    });
  }
}
