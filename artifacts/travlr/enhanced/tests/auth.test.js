const request = require('supertest');
const jwt = require('jsonwebtoken');
const app = require('../app');
const mongoose = require('../app_api/models/db');
const { tokenFor, query } = require('./helpers');

const User = mongoose.model('users');

async function makeUser(role, password) {
  const user = new User({ name: 'Test ' + role, email: role + '@travlr.test', role: role });
  await user.setPassword(password);
  return user;
}

afterEach(() => jest.restoreAllMocks());

describe('POST /api/login', () => {
  test('returns a token that carries the user role', async () => {
    const admin = await makeUser('admin', 'AdminPass123!');
    jest.spyOn(User, 'findOne').mockReturnValue(query(admin));
    const res = await request(app).post('/api/login').send({ email: 'admin@travlr.test', password: 'AdminPass123!' });
    expect(res.status).toBe(200);
    const payload = jwt.verify(res.body.token, process.env.JWT_SECRET);
    expect(payload.role).toBe('admin');
    expect(payload.hash).toBeUndefined();
    expect(payload.salt).toBeUndefined();
  });

  test('a wrong password returns 401 with a generic message', async () => {
    const admin = await makeUser('admin', 'AdminPass123!');
    jest.spyOn(User, 'findOne').mockReturnValue(query(admin));
    const res = await request(app).post('/api/login').send({ email: 'admin@travlr.test', password: 'nope-nope' });
    expect(res.status).toBe(401);
    expect(res.body.message).toBe('Incorrect email or password.');
  });

  test('an unknown email returns the same 401 message', async () => {
    jest.spyOn(User, 'findOne').mockReturnValue(query(null));
    const res = await request(app).post('/api/login').send({ email: 'ghost@travlr.test', password: 'whatever123' });
    expect(res.status).toBe(401);
    expect(res.body.message).toBe('Incorrect email or password.');
  });

  test('missing fields return 400', async () => {
    const res = await request(app).post('/api/login').send({ email: 'admin@travlr.test' });
    expect(res.status).toBe(400);
  });

  test('operator objects instead of strings are rejected before any lookup', async () => {
    const spy = jest.spyOn(User, 'findOne');
    const res = await request(app).post('/api/login').send({ email: { $gt: '' }, password: { $gt: '' } });
    expect(res.status).toBe(400);
    expect(spy).not.toHaveBeenCalled();
  });

  test('an absurdly long password is rejected (cheap protection against hashing abuse)', async () => {
    const spy = jest.spyOn(User, 'findOne');
    const res = await request(app).post('/api/login').send({ email: 'admin@travlr.test', password: 'a'.repeat(5000) });
    expect(res.status).toBe(400);
    expect(spy).not.toHaveBeenCalled();
  });
});

describe('POST /api/register (admin only)', () => {
  const newUser = (extra) => Object.assign({ name: 'New Person', email: 'New.Person@travlr.test', password: 'LongEnough123' }, extra || {});

  test('is no longer public: no token returns 401', async () => {
    const res = await request(app).post('/api/register').send(newUser());
    expect(res.status).toBe(401);
  });

  test('an editor can not create users (403)', async () => {
    const spy = jest.spyOn(User.prototype, 'save');
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('editor')).send(newUser());
    expect(res.status).toBe(403);
    expect(spy).not.toHaveBeenCalled();
  });

  test('an admin can create a user, who defaults to the least-privileged role', async () => {
    jest.spyOn(User.prototype, 'save').mockResolvedValue();
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser());
    expect(res.status).toBe(201);
    expect(res.body.role).toBe('editor');
    expect(res.body.email).toBe('new.person@travlr.test');
    expect(res.body.token).toBeUndefined();
    expect(res.body.hash).toBeUndefined();
    expect(res.body.salt).toBeUndefined();
  });

  test('an admin can create another admin', async () => {
    jest.spyOn(User.prototype, 'save').mockResolvedValue();
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser({ role: 'admin' }));
    expect(res.status).toBe(201);
    expect(res.body.role).toBe('admin');
  });

  test('an unknown role is rejected', async () => {
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser({ role: 'superuser' }));
    expect(res.status).toBe(400);
    expect(res.body.errors.map((e) => e.field)).toContain('role');
  });

  test('a short password is rejected', async () => {
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser({ password: 'short' }));
    expect(res.status).toBe(400);
    expect(res.body.errors.map((e) => e.field)).toContain('password');
  });

  test('an invalid email is rejected', async () => {
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser({ email: 'not-an-email' }));
    expect(res.status).toBe(400);
  });

  test('a duplicate email returns 400', async () => {
    jest.spyOn(User.prototype, 'save').mockRejectedValue(Object.assign(new Error('E11000'), { code: 11000 }));
    const res = await request(app).post('/api/register').set('Authorization', 'Bearer ' + tokenFor('admin')).send(newUser());
    expect(res.status).toBe(400);
    expect(res.body.message).toBe('That email is already registered.');
  });
});

describe('user model', () => {
  test('stores a salted hash and never the password', async () => {
    const user = await makeUser('editor', 'PlainText123');
    expect(user.hash).toBeDefined();
    expect(user.salt).toBeDefined();
    expect(JSON.stringify(user.toObject())).not.toContain('PlainText123');
    expect(await user.validPassword('PlainText123')).toBe(true);
    expect(await user.validPassword('plaintext123')).toBe(false);
  });

  test('two users with the same password get different hashes', async () => {
    const a = await makeUser('editor', 'SamePassword1');
    const b = await makeUser('admin', 'SamePassword1');
    expect(a.hash).not.toBe(b.hash);
  });

  test('an account with no role is treated as an editor, never an admin', () => {
    const legacy = new User({ name: 'Old Account', email: 'old@travlr.test' });
    expect(legacy.role).toBe('editor');
  });

  test('the schema rejects a role that is not allowed', () => {
    const bad = new User({ name: 'X', email: 'x@travlr.test', role: 'owner' });
    expect(bad.validateSync().errors.role).toBeDefined();
  });
});
