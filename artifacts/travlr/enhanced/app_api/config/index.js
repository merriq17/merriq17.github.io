/*
 * Central configuration
 * Every setting that used to be written directly into the code (database
 * address, allowed browser origins, token lifetime, rate limits) is read
 * from an environment variable here, with a safe local-development default.
 * The only setting with no default is JWT_SECRET, because a made-up default
 * secret would let anyone forge tokens.
 */

require('dotenv').config();

function toInt(value, fallback) {
  var n = parseInt(value, 10);
  return isNaN(n) ? fallback : n;
}

function toList(value, fallback) {
  if (!value) {
    return fallback;
  }
  return value
    .split(',')
    .map(function (item) { return item.trim(); })
    .filter(Boolean);
}

var env = process.env.NODE_ENV || 'development';

var config = {
  env: env,
  isProduction: env === 'production',
  isTest: env === 'test',

  // Database
  mongoUri: process.env.MONGODB_URI || 'mongodb://localhost:27017/travlr',
  mongooseDebug: process.env.MONGOOSE_DEBUG === 'true',

  // Authentication
  jwtSecret: process.env.JWT_SECRET,
  jwtExpiresIn: process.env.JWT_EXPIRES_IN || '1h',

  // Browser origins allowed to call the API (comma separated in .env)
  corsOrigins: toList(process.env.CORS_ORIGINS, ['http://localhost:4200']),

  // Number of reverse proxies in front of the app (0 = none). Needed so the
  // rate limiter sees the real client address behind a proxy or load balancer.
  trustProxy: toInt(process.env.TRUST_PROXY, 0),

  // Logging: debug, info, warn, error, or silent
  logLevel: process.env.LOG_LEVEL || (env === 'test' ? 'silent' : 'info'),

  // Rate limits
  rateLimit: {
    loginWindowMs: toInt(process.env.LOGIN_RATE_WINDOW_MS, 15 * 60 * 1000),
    loginMax: toInt(process.env.LOGIN_RATE_MAX, 5),
    apiWindowMs: toInt(process.env.API_RATE_WINDOW_MS, 15 * 60 * 1000),
    apiMax: toInt(process.env.API_RATE_MAX, 300)
  }
};

if (!config.jwtSecret) {
  throw new Error('JWT_SECRET is not set. Copy .env.example to .env and set a value.');
}
if (config.isProduction && config.jwtSecret.length < 32) {
  throw new Error('JWT_SECRET must be at least 32 characters when NODE_ENV is production.');
}

module.exports = config;
