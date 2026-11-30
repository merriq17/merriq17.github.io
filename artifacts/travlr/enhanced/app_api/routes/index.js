var express = require('express');
var router = express.Router();

var tripsController = require('../controllers/trips');
var authController = require('../controllers/authentication');
var requireAuth = require('../middleware/auth');
var requireRole = require('../middleware/roles');
var validate = require('../middleware/validators');
var limiters = require('../middleware/rateLimiters');

// Public: log in to receive a JWT. Failed attempts are rate limited.
router.route('/login').post(limiters.loginLimiter, validate.login, authController.login);

// Admin only: create a new user and choose their role.
// Order matters: check who you are, then what you may do, then the input.
router
  .route('/register')
  .post(requireAuth, requireRole('admin'), validate.register, authController.register);

// Public: anyone (including the customer-facing site) can read trips.
// Add and edit need a valid token from an admin or an editor.
router
  .route('/trips')
  .get(tripsController.tripsList)
  .post(requireAuth, requireRole('admin', 'editor'), validate.tripBody, tripsController.tripsAddTrip);

// Delete needs an admin.
router
  .route('/trips/:tripCode')
  .get(validate.tripCode, tripsController.tripsFindByCode)
  .put(requireAuth, requireRole('admin', 'editor'), validate.tripUpdate, tripsController.tripsUpdateTrip)
  .delete(requireAuth, requireRole('admin'), validate.tripCode, tripsController.tripsDeleteTrip);

module.exports = router;
