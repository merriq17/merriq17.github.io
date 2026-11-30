// Runs before every test file. Test settings only: nothing here is a real secret.
process.env.NODE_ENV = 'test';
process.env.JWT_SECRET = 'test-secret-only-used-by-the-automated-tests-0123456789';
process.env.JWT_EXPIRES_IN = '1h';
process.env.CORS_ORIGINS = 'http://localhost:4200';
process.env.LOGIN_RATE_MAX = process.env.LOGIN_RATE_MAX || '1000';
process.env.API_RATE_MAX = process.env.API_RATE_MAX || '100000';
