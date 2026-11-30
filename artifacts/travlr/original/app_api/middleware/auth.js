/*
 * JWT guard for protected API routes.
 * Expects the header:  Authorization: Bearer <token>
 * On success the decoded payload is available as req.auth.
 */

var jwt = require('jsonwebtoken');

module.exports = function requireAuth(req, res, next) {
  var header = req.headers.authorization || '';
  var parts = header.split(' ');

  if (parts.length !== 2 || parts[0] !== 'Bearer' || !parts[1]) {
    return res.status(401).json({ message: 'Authentication required.' });
  }

  jwt.verify(parts[1], process.env.JWT_SECRET, { algorithms: ['HS256'] }, function (err, payload) {
    if (err) {
      var expired = err.name === 'TokenExpiredError';
      return res.status(401).json({
        message: expired ? 'Token expired. Please log in again.' : 'Invalid token.'
      });
    }
    req.auth = payload;
    next();
  });
};
