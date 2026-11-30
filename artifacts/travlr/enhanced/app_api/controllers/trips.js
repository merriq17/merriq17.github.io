/*
 * Trips API Controller
 * RESTful CRUD handlers for the "trips" collection.
 *   GET    /api/trips         list all trips                (public)
 *   GET    /api/trips/:code   find one trip by code         (public)
 *   POST   /api/trips         add a trip                    (admin, editor)
 *   PUT    /api/trips/:code   update one trip by code       (admin, editor)
 *   DELETE /api/trips/:code   delete one trip by code       (admin)
 *
 * The routes check the token, the role, and the input before these run, and
 * any unexpected error is passed to the central handler with next(err).
 */

var matchedData = require('express-validator').matchedData;
var mongoose = require('../models/db');
var logger = require('../utils/logger');
var Trip = mongoose.model('trips');

// Only the fields the validators checked (extra fields are dropped).
function tripFromRequest(req) {
  return matchedData(req, { locations: ['body'], includeOptionals: false });
}

// GET /api/trips
exports.tripsList = function (req, res, next) {
  Trip.find({})
    .sort({ start: 1 })
    .exec()
    .then(function (trips) {
      res.status(200).json(trips);
    })
    .catch(next);
};

// GET /api/trips/:tripCode
exports.tripsFindByCode = function (req, res, next) {
  Trip.findOne({ code: req.params.tripCode })
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      res.status(200).json(trip);
    })
    .catch(next);
};

// POST /api/trips
exports.tripsAddTrip = function (req, res, next) {
  Trip.create(tripFromRequest(req))
    .then(function (trip) {
      logger.info('Trip created', { code: trip.code, userId: req.auth._id });
      res.status(201).json(trip);
    })
    .catch(next);
};

// PUT /api/trips/:tripCode
exports.tripsUpdateTrip = function (req, res, next) {
  Trip.findOneAndUpdate({ code: req.params.tripCode }, tripFromRequest(req), {
    new: true,
    runValidators: true
  })
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      logger.info('Trip updated', { code: trip.code, userId: req.auth._id });
      res.status(200).json(trip);
    })
    .catch(next);
};

// DELETE /api/trips/:tripCode
exports.tripsDeleteTrip = function (req, res, next) {
  Trip.findOneAndDelete({ code: req.params.tripCode })
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      logger.info('Trip deleted', { code: trip.code, userId: req.auth._id });
      res.status(204).end();
    })
    .catch(next);
};
