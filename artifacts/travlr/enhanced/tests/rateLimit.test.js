// The limit is read when the app loads, so set a small one before requiring it.
process.env.LOGIN_RATE_MAX = '3';

const request = require('supertest');
const app = require('../app');
const mongoose = require('../app_api/models/db');
const { query } = require('./helpers');

const User = mongoose.model('users');

afterEach(() => jest.restoreAllMocks());

test('successful logins do not count toward the limit', async () => {
  const user = new User({ name: 'Admin', email: 'admin@travlr.test', role: 'admin' });
  await user.setPassword('AdminPass123!');
  jest.spyOn(User, 'findOne').mockReturnValue(query(user));

  for (let i = 0; i < 6; i++) {
    const res = await request(app).post('/api/login').send({ email: 'admin@travlr.test', password: 'AdminPass123!' });
    expect(res.status).toBe(200);
  }
});

test('repeated failed logins are blocked with 429', async () => {
  jest.spyOn(User, 'findOne').mockReturnValue(query(null));
  const attempt = () => request(app).post('/api/login').send({ email: 'ghost@travlr.test', password: 'wrong-password' });

  for (let i = 0; i < 3; i++) {
    expect((await attempt()).status).toBe(401);
  }
  const blocked = await attempt();
  expect(blocked.status).toBe(429);
  expect(blocked.body.message).toMatch(/too many/i);
});
