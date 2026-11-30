import { HttpErrorResponse } from '@angular/common/http';
import { Validators } from '@angular/forms';

/*
 * Form rules that match the API's validation rules (see
 * app_api/middleware/validators.js). Checking in the browser gives the user
 * instant feedback. The server still checks everything again, because a
 * browser check can be bypassed.
 */

export const CODE_PATTERN = /^[A-Za-z0-9-]{3,20}$/;
export const PRICE_PATTERN = /^\$\d{1,3}(,\d{3})*(\.\d{2})?$/;
export const IMAGE_PATTERN = /^\/images\/[A-Za-z0-9._-]+\.(jpg|jpeg|png|gif|webp)$/i;
export const NO_MARKUP_PATTERN = /^[^<>]*$/;

export const tripRules = {
  code: [Validators.required, Validators.pattern(CODE_PATTERN)],
  name: [Validators.required, Validators.minLength(2), Validators.maxLength(100), Validators.pattern(NO_MARKUP_PATTERN)],
  length: [Validators.required, Validators.minLength(3), Validators.maxLength(50), Validators.pattern(NO_MARKUP_PATTERN)],
  start: [Validators.required],
  resort: [Validators.required, Validators.minLength(2), Validators.maxLength(100), Validators.pattern(NO_MARKUP_PATTERN)],
  perPerson: [Validators.required, Validators.pattern(PRICE_PATTERN)],
  image: [Validators.required, Validators.pattern(IMAGE_PATTERN)],
  description: [Validators.required, Validators.minLength(10), Validators.maxLength(2000), Validators.pattern(NO_MARKUP_PATTERN)]
};

// Turns an error from the API into a message a person can act on.
export function describeApiError(err: HttpErrorResponse, fallback: string): string {
  if (err.status === 403) {
    return 'Your account does not have permission to do that.';
  }
  if (err.status === 429) {
    return 'Too many requests. Please wait a moment and try again.';
  }
  const details = err.error?.errors;
  if (err.status === 400 && Array.isArray(details) && details.length) {
    return details.map((d: { message: string }) => d.message).join('. ') + '.';
  }
  return fallback;
}
