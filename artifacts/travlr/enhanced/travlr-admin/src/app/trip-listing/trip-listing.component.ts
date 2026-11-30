import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { Trip } from '../models/trip';
import { TripDataService } from '../services/trip-data.service';
import { TripCardComponent } from '../trip-card/trip-card.component';
import { AuthenticationService } from '../services/authentication.service';

@Component({
  selector: 'app-trip-listing',
  standalone: true,
  imports: [CommonModule, RouterLink, TripCardComponent],
  templateUrl: './trip-listing.component.html'
})
export class TripListingComponent implements OnInit {
  trips: Trip[] = [];
  message = '';
  errorMessage = '';

  constructor(
    private tripService: TripDataService,
    private router: Router,
    private auth: AuthenticationService
  ) {}

  get isLoggedIn(): boolean {
    return this.auth.isLoggedIn();
  }

  get canEdit(): boolean {
    return this.auth.canEditTrips();
  }

  ngOnInit(): void {
    this.loadTrips();
  }

  loadTrips(): void {
    this.message = 'Loading trips...';
    this.tripService.getTrips().subscribe({
      next: (trips) => {
        this.trips = trips;
        this.message = trips.length ? '' : 'No trips found.';
      },
      error: (err) => {
        console.error(err);
        this.message = '';
        this.errorMessage = 'Could not load trips. Is the API server running on port 3000?';
      }
    });
  }

  addTrip(): void {
    this.router.navigate(['add-trip']);
  }

  onTripDeleted(code: string): void {
    this.tripService.deleteTrip(code).subscribe({
      next: () => {
        this.trips = this.trips.filter((t) => t.code !== code);
        if (!this.trips.length) {
          this.message = 'No trips found.';
        }
      },
      error: (err) => {
        console.error(err);
        this.errorMessage =
          err.status === 403 ? 'Only an administrator can delete trips.' : 'Could not delete the trip.';
      }
    });
  }
}
