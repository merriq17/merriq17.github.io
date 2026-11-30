var express = require('express');
var router = express.Router();

var tripsController = require('../controllers/trips');
var authController = require('../controllers/authentication');
var requireAuth = require('../middleware/auth');

// Public: log in or register to receive a JWT.
router.route('/register').post(authController.register);
router.route('/login').post(authController.login);

// Public: anyone (including the customer-facing site) can read trips.
// Protected: only a request carrying a valid JWT may change them.
router
  .route('/trips')
  .get(tripsController.tripsList)
  .post(requireAuth, tripsController.tripsAddTrip);

router
  .route('/trips/:tripCode')
  .get(tripsController.tripsFindByCode)
  .put(requireAuth, tripsController.tripsUpdateTrip)
  .delete(requireAuth, tripsController.tripsDeleteTrip);

module.exports = router;
