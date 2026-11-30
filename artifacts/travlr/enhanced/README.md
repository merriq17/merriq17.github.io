# Travlr Getaways (Module Eight: Hardened Version)

Enhanced for CS 499 (software design and engineering). Original behavior is kept. These changes were added:
role-based access control, input validation and sanitization, rate limiting on login, configuration from
environment variables, centralized error handling and logging, automated API tests, and security headers.

## Run it
1. Start MongoDB locally (`mongodb://localhost:27017/travlr`) or set `MONGODB_URI`.
2. Copy `.env.example` to `.env` and set `JWT_SECRET` (the server will not start without it).
3. Express site + API (port 3000):
   `npm install && npm run seed && npm run seed:users && npm start`
4. Angular admin SPA (port 4200):
   `cd travlr-admin && npm install && npm start`

## Run the tests
`npm test` runs 68 automated tests (Jest and Supertest). They replace the database with test doubles, so
MongoDB does not need to be running.

## Roles
| Role | Read trips | Add and edit trips | Delete trips | Create users |
|---|---|---|---|---|
| Not logged in | yes | no | no | no |
| editor | yes | yes | no | no |
| admin | yes | yes | yes | yes |

Accounts that have no role (created before roles existed) are treated as `editor`. The Angular app hides
buttons a role can not use, but the server checks the role on every request.

## Mock users (local testing only, created by `npm run seed:users`)
| Email | Password | Role |
|---|---|---|
| admin@travlr.test | AdminPass123! | admin |
| editor@travlr.test | EditorPass123! | editor |

## REST API (base: http://localhost:3000/api)
| Method | Path | Who can call it | Success |
|---|---|---|---|
| POST | /login | anyone (failed attempts rate limited) | 200 + `{ token }` |
| POST | /register | admin | 201 + the new user (`_id`, `name`, `email`, `role`) |
| GET | /trips | anyone | 200 |
| GET | /trips/:code | anyone | 200 |
| POST | /trips | admin, editor | 201 |
| PUT | /trips/:code | admin, editor | 200 |
| DELETE | /trips/:code | admin | 204 |

Protected routes send `Authorization: Bearer <token>`. Tokens expire after 1 hour (`JWT_EXPIRES_IN`).

| Status | Meaning |
|---|---|
| 400 | Validation failed (the body lists each field and what is wrong) or a value is already in use |
| 401 | Missing, invalid, forged, or expired token, or wrong login |
| 403 | Logged in, but the role is not allowed to do that |
| 404 | Trip or URL not found |
| 413 | Request body larger than 10 KB |
| 429 | Too many failed logins, or too many requests |
| 500 | Server error (the client only sees a generic message, details go to the server log) |

## Validation rules (trips)
`code` 3 to 20 letters, numbers, or dashes. `name`, `resort` 2 to 100 characters. `length` 3 to 50 characters.
`start` a valid date. `perPerson` like `$899.00`. `image` a path like `/images/reef1.jpg` (local images only).
`description` 10 to 2000 characters. Text fields may not contain `<` or `>`. Extra fields are ignored.

## Configuration (environment variables)
See `.env.example`. `JWT_SECRET` is required. Everything else has a local-development default:
`MONGODB_URI`, `CORS_ORIGINS`, `JWT_EXPIRES_IN`, `LOGIN_RATE_MAX`, `LOGIN_RATE_WINDOW_MS`, `API_RATE_MAX`,
`API_RATE_WINDOW_MS`, `TRUST_PROXY`, `LOG_LEVEL`, `MONGOOSE_DEBUG`. The Angular app reads its API address from
`travlr-admin/src/environments/`.

## Testing in Postman
Import `postman/travlr-module8-roles.postman_collection.json` and run it top to bottom (seed users first).
Requests 1 and 2 save the admin and editor tokens used by the rest. Failed logins are limited to 5 per 15
minutes per address, so restart the server if you hit the limit while experimenting.

## Known limits (left for future work)
- The JWT is kept in `localStorage`, so a script injected into the admin app could read it. An HttpOnly cookie
  with CSRF protection would be safer.
- A role change takes effect when the user's current token expires (up to 1 hour), because the role is stored in the token.
- Rate limit counters are in memory, which works for one server process. Several servers would need a shared store.
- Trip prices are stored as text such as `$799.00`, so the API can not sort or filter by price.
