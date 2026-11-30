import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { AuthenticationService } from '../services/authentication.service';
import { environment } from '../../environments/environment';

const API_URL = environment.apiUrl;

/*
 * Adds "Authorization: Bearer <token>" to calls to our API, and sends the
 * user back to the login page if the server rejects the token (401).
 */
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthenticationService);
  const router = inject(Router);

  const isLoginCall = req.url.startsWith(API_URL + 'login');
  const token = auth.getToken();

  if (token && req.url.startsWith(API_URL)) {
    req = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  }

  return next(req).pipe(
    catchError((err: HttpErrorResponse) => {
      if (err.status === 401 && !isLoginCall) {
        auth.logout();
        router.navigate(['login']);
      }
      return throwError(() => err);
    })
  );
};
