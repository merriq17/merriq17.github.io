import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Trip } from '../models/trip';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class TripDataService {
  private apiBaseUrl = environment.apiUrl;
  private tripUrl = `${this.apiBaseUrl}trips`;

  constructor(private http: HttpClient) {}

  // GET all trips
  getTrips(): Observable<Trip[]> {
    return this.http.get<Trip[]>(this.tripUrl);
  }

  // GET one trip by code
  getTrip(tripCode: string): Observable<Trip> {
    return this.http.get<Trip>(`${this.tripUrl}/${tripCode}`);
  }

  // POST a new trip
  addTrip(formData: Trip): Observable<Trip> {
    return this.http.post<Trip>(this.tripUrl, formData);
  }

  // PUT an updated trip
  updateTrip(formData: Trip): Observable<Trip> {
    return this.http.put<Trip>(`${this.tripUrl}/${formData.code}`, formData);
  }

  // DELETE a trip
  deleteTrip(tripCode: string): Observable<void> {
    return this.http.delete<void>(`${this.tripUrl}/${tripCode}`);
  }
}
