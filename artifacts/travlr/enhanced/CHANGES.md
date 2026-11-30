# Milestone Two: what changed

Original code is in `original/`. The enhanced code is in `enhanced/`. Run `npm install` and then `npm test` in `enhanced/` (68 automated tests, no database needed).

## New files
- `app_api/config/index.js`
- `app_api/middleware/errorHandler.js`
- `app_api/middleware/rateLimiters.js`
- `app_api/middleware/roles.js`
- `app_api/middleware/validators.js`
- `app_api/models/roles.js`
- `app_api/utils/logger.js`
- `postman/travlr-module8-roles.postman_collection.json`
- `tests/auth.test.js`
- `tests/config.test.js`
- `tests/helpers.js`
- `tests/rateLimit.test.js`
- `tests/setup.js`
- `tests/trips.test.js`
- `travlr-admin/src/app/validation/trip-validators.ts`
- `travlr-admin/src/environments/environment.prod.ts`
- `travlr-admin/src/environments/environment.ts`

## Modified files
- `.env.example`
- `README.md`
- `app.js`
- `app_api/config/passport.js`
- `app_api/controllers/authentication.js`
- `app_api/controllers/trips.js`
- `app_api/data/seed-users.js`
- `app_api/middleware/auth.js`
- `app_api/models/db.js`
- `app_api/models/user.js`
- `app_api/routes/index.js`
- `package-lock.json`
- `package.json`
- `travlr-admin/angular.json`
- `travlr-admin/src/app/add-trip/add-trip.component.html`
- `travlr-admin/src/app/add-trip/add-trip.component.ts`
- `travlr-admin/src/app/auth/auth.interceptor.ts`
- `travlr-admin/src/app/edit-trip/edit-trip.component.html`
- `travlr-admin/src/app/edit-trip/edit-trip.component.ts`
- `travlr-admin/src/app/models/user.ts`
- `travlr-admin/src/app/navbar/navbar.component.ts`
- `travlr-admin/src/app/services/authentication.service.ts`
- `travlr-admin/src/app/services/trip-data.service.ts`
- `travlr-admin/src/app/trip-card/trip-card.component.html`
- `travlr-admin/src/app/trip-card/trip-card.component.ts`
- `travlr-admin/src/app/trip-listing/trip-listing.component.html`
- `travlr-admin/src/app/trip-listing/trip-listing.component.ts`

## Removed files
- `Travlr_SDD_Final.docx`
- `postman/travlr-module7.postman_collection.json`
