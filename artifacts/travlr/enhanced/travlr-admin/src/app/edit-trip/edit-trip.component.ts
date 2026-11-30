import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { TripDataService } from '../services/trip-data.service';
import { describeApiError, tripRules } from '../validation/trip-validators';

@Component({
  selector: 'app-edit-trip',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './edit-trip.component.html'
})
export class EditTripComponent implements OnInit {
  editForm!: FormGroup;
  submitted = false;
  message = '';
  errorMessage = '';
  private tripCode = '';

  constructor(
    private fb: FormBuilder,
    private route: ActivatedRoute,
    private router: Router,
    private tripService: TripDataService
  ) {}

  ngOnInit(): void {
    this.tripCode = this.route.snapshot.paramMap.get('tripCode') ?? '';

    this.editForm = this.fb.group({
      _id: [''],
      code: ['', tripRules.code],
      name: ['', tripRules.name],
      length: ['', tripRules.length],
      start: ['', tripRules.start],
      resort: ['', tripRules.resort],
      perPerson: ['', tripRules.perPerson],
      image: ['', tripRules.image],
      description: ['', tripRules.description]
    });

    // GET the trip and pre-populate the form.
    this.tripService.getTrip(this.tripCode).subscribe({
      next: (trip) => {
        // <input type="date"> needs yyyy-MM-dd, the API returns an ISO timestamp.
        this.editForm.patchValue({ ...trip, start: trip.start.substring(0, 10) });
      },
      error: (err) => {
        console.error(err);
        this.errorMessage = 'Could not load that trip.';
      }
    });
  }

  get f() {
    return this.editForm.controls;
  }

  onSubmit(): void {
    this.submitted = true;
    this.errorMessage = '';
    this.message = '';
    if (this.editForm.invalid) {
      return;
    }
    // PUT goes to /api/trips/:code, so keep using the original code in the URL.
    const body = { ...this.editForm.value, code: this.tripCode };
    this.tripService.updateTrip(body).subscribe({
      next: () => {
        this.message = 'Trip updated successfully.';
        setTimeout(() => this.router.navigate(['list-trips']), 1200);
      },
      error: (err) => {
        console.error(err);
        this.errorMessage = describeApiError(err, 'Could not update the trip.');
      }
    });
  }

  cancel(): void {
    this.router.navigate(['list-trips']);
  }
}
