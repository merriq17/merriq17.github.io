import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { Trip } from '../models/trip';
import { AuthenticationService } from '../services/authentication.service';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-trip-card',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './trip-card.component.html',
  styleUrl: './trip-card.component.css'
})
export class TripCardComponent {
  @Input() trip!: Trip;
  @Output() deleted = new EventEmitter<string>();

  // Trip images live in the Express public folder, so build an absolute URL.
  get imageUrl(): string {
    return this.trip.image.startsWith('http')
      ? this.trip.image
      : environment.apiOrigin + this.trip.image;
  }

  constructor(private router: Router, private auth: AuthenticationService) {}

  // Admins and editors see Edit. Only admins see Delete. (The server enforces
  // the same rules, this just avoids showing buttons that would be refused.)
  get canEdit(): boolean {
    return this.auth.canEditTrips();
  }

  get canDelete(): boolean {
    return this.auth.canDeleteTrips();
  }

  // Navigate to the edit form for this trip.
  editTrip(): void {
    this.router.navigate(['edit-trip', this.trip.code]);
  }

  // Ask the parent list to delete this trip (after confirming).
  deleteTrip(): void {
    if (confirm(`Delete "${this.trip.name}"? This cannot be undone.`)) {
      this.deleted.emit(this.trip.code);
    }
  }
}
