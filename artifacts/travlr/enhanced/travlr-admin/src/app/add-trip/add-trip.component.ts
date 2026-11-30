import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { TripDataService } from '../services/trip-data.service';
import { describeApiError, tripRules } from '../validation/trip-validators';

@Component({
  selector: 'app-add-trip',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './add-trip.component.html'
})
export class AddTripComponent implements OnInit {
  addForm!: FormGroup;
  submitted = false;
  errorMessage = '';

  constructor(
    private fb: FormBuilder,
    private router: Router,
    private tripService: TripDataService
  ) {}

  ngOnInit(): void {
    this.addForm = this.fb.group({
      code: ['', tripRules.code],
      name: ['', tripRules.name],
      length: ['', tripRules.length],
      start: ['', tripRules.start],
      resort: ['', tripRules.resort],
      perPerson: ['', tripRules.perPerson],
      image: ['', tripRules.image],
      description: ['', tripRules.description]
    });
  }

  get f() {
    return this.addForm.controls;
  }

  onSubmit(): void {
    this.submitted = true;
    this.errorMessage = '';
    if (this.addForm.invalid) {
      return;
    }
    this.tripService.addTrip(this.addForm.value).subscribe({
      next: () => this.router.navigate(['list-trips']),
      error: (err) => {
        console.error(err);
        this.errorMessage = describeApiError(err, 'Could not save the trip.');
      }
    });
  }

  cancel(): void {
    this.router.navigate(['list-trips']);
  }
}
