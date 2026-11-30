import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import { AuthenticationService } from '../services/authentication.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  template: `
    <nav class="navbar navbar-expand navbar-dark bg-dark mb-4">
      <div class="container">
        <a class="navbar-brand" routerLink="/list-trips">Travlr Getaways Admin</a>
        <ul class="navbar-nav ms-auto align-items-center">
          <li class="nav-item">
            <a class="nav-link" routerLink="/list-trips" routerLinkActive="active">Trips</a>
          </li>
          <li class="nav-item" *ngIf="canEdit">
            <a class="nav-link" routerLink="/add-trip" routerLinkActive="active">Add Trip</a>
          </li>
          <li class="nav-item" *ngIf="!isLoggedIn">
            <a class="nav-link" routerLink="/login" routerLinkActive="active">Login</a>
          </li>
          <li class="nav-item" *ngIf="isLoggedIn">
            <span class="navbar-text me-2">{{ userName }}</span>
          </li>
          <li class="nav-item" *ngIf="isLoggedIn">
            <button type="button" class="btn btn-outline-light btn-sm" (click)="logout()">Logout</button>
          </li>
        </ul>
      </div>
    </nav>
  `
})
export class NavbarComponent {
  constructor(private auth: AuthenticationService, private router: Router) {}

  get isLoggedIn(): boolean {
    return this.auth.isLoggedIn();
  }

  get canEdit(): boolean {
    return this.auth.canEditTrips();
  }

  get userName(): string {
    return this.auth.getCurrentUser()?.name ?? '';
  }

  logout(): void {
    this.auth.logout();
    this.router.navigate(['login']);
  }
}
