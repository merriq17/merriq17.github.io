/*
 * Role guard (authorization). Use it after requireAuth:
 *   router.delete('/trips/:code', requireAuth, requireRole('admin'), handler);
 * A logged-in user whose role is not on the list gets 403 Forbidden.
 * (401 means "who are you?", 403 means "I know who you are, and no.")
 */

var logger = require('../utils/logger');

module.exports = function requireRole() {
  var allowed = Array.prototype.slice.call(arguments);

  return function (req, res, next) {
    var role = req.auth && req.auth.role;

    if (allowed.indexOf(role) === -1) {
      logger.warn('Forbidden: role not allowed', {
        method: req.method,
        path: req.originalUrl,
        ip: req.ip,
        userId: req.auth && req.auth._id,
        role: role || 'none'
      });
      return res.status(403).json({ message: 'You do not have permission to do that.' });
    }
    next();
  };
};
