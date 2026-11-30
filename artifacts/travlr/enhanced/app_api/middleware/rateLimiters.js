/*
 * Rate limiting
 *   loginLimiter  slows password guessing. Only FAILED logins count, so a
 *                 real user who logs in correctly is never locked out by it.
 *   apiLimiter    a general cap per client address for the whole API.
 * Limits come from config (environment variables). Counts are kept in memory,
 * which is fine for one server process. Several servers would need a shared
 * store such as Redis.
 */

var rateLimit = require('express-rate-limit').rateLimit;
var config = require('../config');
var logger = require('../utils/logger');

function tooMany(message) {
  return function (req, res) {
    logger.warn('Rate limit reached', { method: req.method, path: req.originalUrl, ip: req.ip });
    res.status(429).json({ message: message });
  };
}

module.exports = {
  loginLimiter: rateLimit({
    windowMs: config.rateLimit.loginWindowMs,
    limit: config.rateLimit.loginMax,
    skipSuccessfulRequests: true,
    standardHeaders: 'draft-7',
    legacyHeaders: false,
    handler: tooMany('Too many failed login attempts. Please try again later.')
  }),

  apiLimiter: rateLimit({
    windowMs: config.rateLimit.apiWindowMs,
    limit: config.rateLimit.apiMax,
    standardHeaders: 'draft-7',
    legacyHeaders: false,
    handler: tooMany('Too many requests. Please slow down.')
  })
};
