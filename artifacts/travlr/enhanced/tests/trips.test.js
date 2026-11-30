const request = require('supertest');
const jwt = require('jsonwebtoken');
const app = require('../app');
const mongoose = require('../app_api/models/db');
const { tokenFor, validTrip, query } = require('./helpers');

const Trip = mongoose.model('trips');

afterEach(() => jest.restoreAllMocks());

describe('GET /api/trips (public)', () => {
  test('returns the trip list without a token', async () => {
    jest.spyOn(Trip, 'find').mockReturnValue(query([validTrip()]));
    const res = await request(app).get('/api/trips');
    expect(res.status).toBe(200);
    expect(res.body).toHaveLength(1);
  });

  test('returns one trip by code', async () => {
    jest.spyOn(Trip, 'findOne').mockReturnValue(query(validTrip()));
    const res = await request(app).get('/api/trips/TEST01');
    expect(res.status).toBe(200);
    expect(res.body.code).toBe('TEST01');
  });

  test('returns 404 for a trip that does not exist', async () => {
    jest.spyOn(Trip, 'findOne').mockReturnValue(query(null));
    const res = await request(app).get('/api/trips/NOPE99');
    expect(res.status).toBe(404);
  });

  test('rejects a malformed trip code before touching the database', async () => {
    const spy = jest.spyOn(Trip, 'findOne');
    const res = await request(app).get('/api/trips/' + encodeURIComponent('a b;{$ne:1}'));
    expect(res.status).toBe(400);
    expect(spy).not.toHaveBeenCalled();
  });
});

describe('authentication on write routes', () => {
  test('POST without a token returns 401', async () => {
    const res = await request(app).post('/api/trips').send(validTrip());
    expect(res.status).toBe(401);
  });

  test('POST with a garbage token returns 401', async () => {
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer not-a-token').send(validTrip());
    expect(res.status).toBe(401);
  });

  test('POST with an expired token returns 401', async () => {
    const token = tokenFor('admin', { expiresIn: -10 });
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + token).send(validTrip());
    expect(res.status).toBe(401);
    expect(res.body.message).toMatch(/expired/i);
  });

  test('POST with a token signed by the wrong secret returns 401', async () => {
    const forged = jwt.sign({ _id: 'x', role: 'admin' }, 'some-other-secret', { algorithm: 'HS256' });
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + forged).send(validTrip());
    expect(res.status).toBe(401);
  });

  test('POST with an unsigned (alg none) token returns 401', async () => {
    const header = Buffer.from(JSON.stringify({ alg: 'none', typ: 'JWT' })).toString('base64url');
    const payload = Buffer.from(JSON.stringify({ _id: 'x', role: 'admin' })).toString('base64url');
    const res = await request(app).post('/api/trips').set('Authorization', `Bearer ${header}.${payload}.`).send(validTrip());
    expect(res.status).toBe(401);
  });

  test('a valid token with no role is not allowed to write (403)', async () => {
    const token = jwt.sign({ _id: 'x', email: 'old@travlr.test' }, process.env.JWT_SECRET, { algorithm: 'HS256' });
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + token).send(validTrip());
    expect(res.status).toBe(403);
  });

  test('a valid token with an unknown role is not allowed to write (403)', async () => {
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + tokenFor('guest')).send(validTrip());
    expect(res.status).toBe(403);
  });
});

describe('role-based access control', () => {
  test.each(['admin', 'editor'])('%s can add a trip', async (role) => {
    jest.spyOn(Trip, 'create').mockImplementation(async (data) => ({ ...data }));
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + tokenFor(role)).send(validTrip());
    expect(res.status).toBe(201);
  });

  test.each(['admin', 'editor'])('%s can update a trip', async (role) => {
    jest.spyOn(Trip, 'findOneAndUpdate').mockReturnValue(query(validTrip()));
    const res = await request(app).put('/api/trips/TEST01').set('Authorization', 'Bearer ' + tokenFor(role)).send(validTrip());
    expect(res.status).toBe(200);
  });

  test('an editor can NOT delete a trip (403) and the database is not touched', async () => {
    const spy = jest.spyOn(Trip, 'findOneAndDelete');
    const res = await request(app).delete('/api/trips/TEST01').set('Authorization', 'Bearer ' + tokenFor('editor'));
    expect(res.status).toBe(403);
    expect(spy).not.toHaveBeenCalled();
  });

  test('an admin can delete a trip (204)', async () => {
    jest.spyOn(Trip, 'findOneAndDelete').mockReturnValue(query(validTrip()));
    const res = await request(app).delete('/api/trips/TEST01').set('Authorization', 'Bearer ' + tokenFor('admin'));
    expect(res.status).toBe(204);
  });

  test('DELETE without a token returns 401', async () => {
    const res = await request(app).delete('/api/trips/TEST01');
    expect(res.status).toBe(401);
  });

  test('deleting a missing trip returns 404', async () => {
    jest.spyOn(Trip, 'findOneAndDelete').mockReturnValue(query(null));
    const res = await request(app).delete('/api/trips/NOPE99').set('Authorization', 'Bearer ' + tokenFor('admin'));
    expect(res.status).toBe(404);
  });

  test('updating a missing trip returns 404', async () => {
    jest.spyOn(Trip, 'findOneAndUpdate').mockReturnValue(query(null));
    const res = await request(app).put('/api/trips/NOPE99').set('Authorization', 'Bearer ' + tokenFor('editor')).send(validTrip({ code: 'NOPE99' }));
    expect(res.status).toBe(404);
  });
});

describe('input validation on trips', () => {
  const asEditor = () => ({ Authorization: 'Bearer ' + tokenFor('editor') });

  test('only validated fields reach the database (extra fields are dropped)', async () => {
    const spy = jest.spyOn(Trip, 'create').mockImplementation(async (data) => ({ ...data }));
    const res = await request(app)
      .post('/api/trips')
      .set(asEditor())
      .send(validTrip({ isAdmin: true, _id: 'abc', $where: '1==1' }));
    expect(res.status).toBe(201);
    expect(spy).toHaveBeenCalledWith(validTrip());
  });

  test('surrounding spaces are trimmed', async () => {
    const spy = jest.spyOn(Trip, 'create').mockImplementation(async (data) => ({ ...data }));
    await request(app).post('/api/trips').set(asEditor()).send(validTrip({ name: '   Test Reef   ' }));
    expect(spy.mock.calls[0][0].name).toBe('Test Reef');
  });

  const badCases = [
    ['markup in the name', { name: '<script>alert(1)</script>' }, 'name'],
    ['markup in the description', { description: 'Nice trip <img src=x onerror=alert(1)>' }, 'description'],
    ['an object instead of a string (NoSQL operator)', { code: { $ne: null } }, 'code'],
    ['a code with spaces and symbols', { code: 'A B;$' }, 'code'],
    ['a price that is not money', { perPerson: 'cheap' }, 'perPerson'],
    ['an invalid date', { start: 'next tuesday' }, 'start'],
    ['an external image URL', { image: 'http://evil.example/x.png' }, 'image'],
    ['an image path that escapes the folder', { image: '/images/../../etc/passwd' }, 'image'],
    ['a too-short description', { description: 'short' }, 'description'],
    ['a number instead of text', { length: 12345 }, 'length']
  ];

  test.each(badCases)('rejects %s with 400', async (label, change, field) => {
    const spy = jest.spyOn(Trip, 'create');
    const res = await request(app).post('/api/trips').set(asEditor()).send(validTrip(change));
    expect(res.status).toBe(400);
    expect(res.body.errors.map((e) => e.field)).toContain(field);
    expect(spy).not.toHaveBeenCalled();
  });

  test('rejects an empty body with 400', async () => {
    const res = await request(app).post('/api/trips').set(asEditor()).send({});
    expect(res.status).toBe(400);
    expect(res.body.errors.length).toBeGreaterThan(1);
  });

  test('rejects an invalid update body with 400', async () => {
    const res = await request(app).put('/api/trips/TEST01').set(asEditor()).send(validTrip({ perPerson: 'free' }));
    expect(res.status).toBe(400);
  });

  test('rejects malformed JSON with 400', async () => {
    const res = await request(app).post('/api/trips').set(asEditor()).set('Content-Type', 'application/json').send('{"code": ');
    expect(res.status).toBe(400);
    expect(res.body.message).toMatch(/JSON/);
  });

  test('rejects a body larger than 10 KB with 413', async () => {
    const res = await request(app).post('/api/trips').set(asEditor()).send(validTrip({ description: 'x'.repeat(20000) }));
    expect(res.status).toBe(413);
  });
});

describe('centralized error handling', () => {
  test('a database failure returns a generic 500 and leaks nothing', async () => {
    const dbError = new Error('connect ECONNREFUSED mongodb://admin:hunter2@db.internal:27017');
    jest.spyOn(Trip, 'find').mockReturnValue(query(null, dbError));
    const res = await request(app).get('/api/trips');
    expect(res.status).toBe(500);
    expect(res.body).toEqual({ message: 'Something went wrong. Please try again later.' });
    expect(JSON.stringify(res.body)).not.toMatch(/hunter2|db\.internal|ECONNREFUSED|stack/);
  });

  test('a duplicate trip code returns 400', async () => {
    jest.spyOn(Trip, 'create').mockRejectedValue(Object.assign(new Error('E11000 duplicate key'), { code: 11000 }));
    const res = await request(app).post('/api/trips').set('Authorization', 'Bearer ' + tokenFor('editor')).send(validTrip());
    expect(res.status).toBe(400);
    expect(res.body.message).toBe('That value is already in use.');
  });

  test('an unknown API URL returns a JSON 404', async () => {
    const res = await request(app).get('/api/does-not-exist');
    expect(res.status).toBe(404);
    expect(res.body).toEqual({ message: 'Not found.' });
  });
});

describe('CORS and security headers', () => {
  test('an allowed origin is echoed back', async () => {
    jest.spyOn(Trip, 'find').mockReturnValue(query([]));
    const res = await request(app).get('/api/trips').set('Origin', 'http://localhost:4200');
    expect(res.headers['access-control-allow-origin']).toBe('http://localhost:4200');
  });

  test('an unknown origin gets no CORS headers', async () => {
    jest.spyOn(Trip, 'find').mockReturnValue(query([]));
    const res = await request(app).get('/api/trips').set('Origin', 'http://evil.example');
    expect(res.headers['access-control-allow-origin']).toBeUndefined();
  });

  test('a preflight request from an allowed origin returns 204', async () => {
    const res = await request(app)
      .options('/api/trips')
      .set('Origin', 'http://localhost:4200')
      .set('Access-Control-Request-Method', 'POST');
    expect(res.status).toBe(204);
    expect(res.headers['access-control-allow-methods']).toMatch(/POST/);
  });

  test('security headers are set and the framework banner is hidden', async () => {
    jest.spyOn(Trip, 'find').mockReturnValue(query([]));
    const res = await request(app).get('/api/trips');
    expect(res.headers['x-content-type-options']).toBe('nosniff');
    expect(res.headers['x-powered-by']).toBeUndefined();
  });
});
