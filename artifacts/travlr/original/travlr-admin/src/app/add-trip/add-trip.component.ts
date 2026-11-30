import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { TripDataService } from '../services/trip-data.service';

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
      code: ['', Validators.required],
      name: ['', Validators.required],
      length: ['', Validators.required],
      start: ['', Validators.required],
      resort: ['', Validators.required],
      perPerson: ['', Validators.required],
      image: ['', Validators.required],
      description: ['', Validators.required]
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
        this.errorMessage =
          err.status === 400
            ? 'The API rejected this trip. Check the fields and make sure the trip code is unique.'
            : 'Could not save the trip.';
      }
    });
  }

  cancel(): void {
    this.router.navigate(['list-trips']);
  }
}
