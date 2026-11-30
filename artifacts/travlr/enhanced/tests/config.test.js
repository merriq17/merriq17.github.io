// Stop dotenv from reading a real .env file, so these tests only see what they set.
jest.mock('dotenv', () => ({ config: jest.fn() }));

const logger = require('../app_api/utils/logger');

function loadConfig(env) {
  const saved = { ...process.env };
  Object.keys(process.env).forEach((k) => { if (/^(JWT_|NODE_ENV|CORS_|MONGODB_|LOGIN_|API_|TRUST_|LOG_|MONGOOSE_)/.test(k)) delete process.env[k]; });
  Object.assign(process.env, env);
  try {
    let result;
    jest.isolateModules(() => { result = require('../app_api/config'); });
    return result;
  } finally {
    process.env = saved;
  }
}

describe('configuration', () => {
  test('refuses to start without a JWT secret', () => {
    expect(() => loadConfig({ NODE_ENV: 'test' })).toThrow(/JWT_SECRET is not set/);
  });

  test('refuses a short secret in production', () => {
    expect(() => loadConfig({ NODE_ENV: 'production', JWT_SECRET: 'too-short' })).toThrow(/at least 32/);
  });

  test('uses safe defaults when optional values are missing', () => {
    const c = loadConfig({ NODE_ENV: 'test', JWT_SECRET: 'x'.repeat(40) });
    expect(c.mongoUri).toBe('mongodb://localhost:27017/travlr');
    expect(c.jwtExpiresIn).toBe('1h');
    expect(c.corsOrigins).toEqual(['http://localhost:4200']);
    expect(c.rateLimit.loginMax).toBe(5);
    expect(c.mongooseDebug).toBe(false);
  });

  test('reads values from the environment', () => {
    const c = loadConfig({
      NODE_ENV: 'test',
      JWT_SECRET: 'x'.repeat(40),
      CORS_ORIGINS: 'https://a.example, https://b.example',
      LOGIN_RATE_MAX: '9',
      MONGODB_URI: 'mongodb://db.example/travlr'
    });
    expect(c.corsOrigins).toEqual(['https://a.example', 'https://b.example']);
    expect(c.rateLimit.loginMax).toBe(9);
    expect(c.mongoUri).toBe('mongodb://db.example/travlr');
  });
});

describe('logger', () => {
  test('redacts passwords, tokens, and other secrets', () => {
    const out = logger.redact({ user: 'a', password: 'p', nested: { Authorization: 'Bearer x', token: 't' }, ok: 1 }, 0);
    expect(out).toEqual({ user: 'a', password: '[redacted]', nested: { Authorization: '[redacted]', token: '[redacted]' }, ok: 1 });
  });
});
