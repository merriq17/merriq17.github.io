/*
 * JWT guard for protected API routes.
 * Expects the header:  Authorization: Bearer <token>
 * On success the decoded payload (including the user's role) is available
 * as req.auth.
 */

var jwt = require('jsonwebtoken');
var config = require('../config');
var logger = require('../utils/logger');

module.exports = function requireAuth(req, res, next) {
  var header = req.headers.authorization || '';
  var parts = header.split(' ');

  if (parts.length !== 2 || parts[0] !== 'Bearer' || !parts[1]) {
    logger.warn('Request without a bearer token', { method: req.method, path: req.originalUrl, ip: req.ip });
    return res.status(401).json({ message: 'Authentication required.' });
  }

  jwt.verify(parts[1], config.jwtSecret, { algorithms: ['HS256'] }, function (err, payload) {
    if (err) {
      var expired = err.name === 'TokenExpiredError';
      logger.warn('Rejected token', { method: req.method, path: req.originalUrl, ip: req.ip, reason: err.name });
      return res.status(401).json({
        message: expired ? 'Token expired. Please log in again.' : 'Invalid token.'
      });
    }
    req.auth = payload;
    next();
  });
};
