import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { Trip } from '../models/trip';
import { AuthenticationService } from '../services/authentication.service';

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
      : 'http://localhost:3000' + this.trip.image;
  }

  constructor(private router: Router, private auth: AuthenticationService) {}

  // Edit/Delete are only shown to a logged-in admin.
  get isLoggedIn(): boolean {
    return this.auth.isLoggedIn();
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
