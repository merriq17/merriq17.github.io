# Travlr Getaways (Module Seven: Security)

## Run it
1. Start MongoDB locally (`mongodb://localhost:27017/travlr`) or set `MONGODB_URI`.
2. Express site + API (port 3000):
   `npm install && npm run seed && npm run seed:users && npm start`
3. Angular admin SPA (port 4200):
   `cd travlr-admin && npm install && npm start`

`.env` holds `JWT_SECRET` (the server will not start without it). It is git-ignored; `.env.example` shows the format.

## Mock users (local testing only, created by `npm run seed:users`)
| Email | Password |
|---|---|
| admin@travlr.test | AdminPass123! |
| editor@travlr.test | EditorPass123! |

## REST API (base: http://localhost:3000/api)
| Method | Path | Auth | Success |
|---|---|---|---|
| POST | /register | none | 201 + `{ token }` |
| POST | /login | none | 200 + `{ token }` |
| GET | /trips | none | 200 |
| GET | /trips/:code | none | 200 |
| POST | /trips | Bearer JWT | 201 |
| PUT | /trips/:code | Bearer JWT | 200 |
| DELETE | /trips/:code | Bearer JWT | 204 |

Protected routes send `Authorization: Bearer <token>`. Missing, invalid, forged or expired token: 401.
Missing trip: 404. Validation or duplicate: 400. Server error: 500. Tokens expire after 1 hour.

## Testing in Postman
Import `postman/travlr-module7.postman_collection.json` and run it top to bottom (seed users first).
Request 5 saves the JWT into `{{token}}` for the protected requests after it.
