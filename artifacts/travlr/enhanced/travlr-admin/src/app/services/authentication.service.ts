import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { AuthResponse } from '../models/authresponse';
import { User, UserRole } from '../models/user';
import { environment } from '../../environments/environment';

const TOKEN_KEY = 'travlr-token';

/*
 * Handles login/logout and keeps the JWT in the browser's localStorage.
 * The HTTP interceptor reads the token from here for every API call.
 */
@Injectable({ providedIn: 'root' })
export class AuthenticationService {
  private apiBaseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  // POST /api/login, then store the returned token.
  login(email: string, password: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${this.apiBaseUrl}login`, { email, password })
      .pipe(tap((res) => this.saveToken(res.token)));
  }

  logout(): void {
    try {
      localStorage.removeItem(TOKEN_KEY);
    } catch {
      /* storage unavailable, nothing to clear */
    }
  }

  getToken(): string | null {
    try {
      return localStorage.getItem(TOKEN_KEY);
    } catch {
      return null;
    }
  }

  // True only while a token exists and has not passed its expiry time.
  isLoggedIn(): boolean {
    const payload = this.decodePayload(this.getToken());
    if (!payload || typeof payload['exp'] !== 'number') {
      return false;
    }
    return payload['exp'] > Date.now() / 1000;
  }

  getCurrentUser(): User | null {
    if (!this.isLoggedIn()) {
      return null;
    }
    const p = this.decodePayload(this.getToken());
    return p ? { _id: p['_id'], name: p['name'], email: p['email'], role: p['role'] } : null;
  }

  // True when the logged-in user has one of the given roles.
  // This only decides what the screen SHOWS. The server checks the role again
  // on every request, so hiding a button is a convenience, not the protection.
  hasRole(...roles: UserRole[]): boolean {
    const role = this.getCurrentUser()?.role;
    return !!role && roles.includes(role);
  }

  // Admins and editors can add and edit trips.
  canEditTrips(): boolean {
    return this.hasRole('admin', 'editor');
  }

  // Only admins can delete trips.
  canDeleteTrips(): boolean {
    return this.hasRole('admin');
  }

  private saveToken(token: string): void {
    try {
      localStorage.setItem(TOKEN_KEY, token);
    } catch {
      console.error('Could not store the login token.');
    }
  }

  // The payload is only read for display/expiry. The server is what
  // actually verifies the signature on every protected request.
  private decodePayload(token: string | null): Record<string, any> | null {
    if (!token) {
      return null;
    }
    try {
      const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
      return JSON.parse(atob(part));
    } catch {
      return null;
    }
  }
}
