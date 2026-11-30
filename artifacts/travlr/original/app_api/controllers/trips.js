/*
 * Trips API Controller
 * RESTful CRUD handlers for the "trips" collection.
 *   GET    /api/trips         list all trips
 *   POST   /api/trips         add a trip
 *   GET    /api/trips/:code   find one trip by code
 *   PUT    /api/trips/:code   update one trip by code
 *   DELETE /api/trips/:code   delete one trip by code
 */

var mongoose = require('../models/db');
var Trip = mongoose.model('trips');

// GET /api/trips
exports.tripsList = function (req, res) {
  Trip.find({})
    .sort({ start: 1 })
    .exec()
    .then(function (trips) {
      res.status(200).json(trips);
    })
    .catch(function (err) {
      res.status(500).json(err);
    });
};

// GET /api/trips/:tripCode
exports.tripsFindByCode = function (req, res) {
  Trip.findOne({ code: req.params.tripCode })
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      res.status(200).json(trip);
    })
    .catch(function (err) {
      res.status(500).json(err);
    });
};

// POST /api/trips
exports.tripsAddTrip = function (req, res) {
  Trip.create({
    code: req.body.code,
    name: req.body.name,
    length: req.body.length,
    start: req.body.start,
    resort: req.body.resort,
    perPerson: req.body.perPerson,
    image: req.body.image,
    description: req.body.description
  })
    .then(function (trip) {
      res.status(201).json(trip);
    })
    .catch(function (err) {
      // Validation errors and duplicate codes are the client's fault.
      var status = (err.name === 'ValidationError' || err.code === 11000) ? 400 : 500;
      res.status(status).json(err);
    });
};

// PUT /api/trips/:tripCode
exports.tripsUpdateTrip = function (req, res) {
  Trip.findOneAndUpdate(
    { code: req.params.tripCode },
    {
      code: req.body.code,
      name: req.body.name,
      length: req.body.length,
      start: req.body.start,
      resort: req.body.resort,
      perPerson: req.body.perPerson,
      image: req.body.image,
      description: req.body.description
    },
    { new: true, runValidators: true }
  )
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      res.status(200).json(trip);
    })
    .catch(function (err) {
      var status = (err.name === 'ValidationError' || err.code === 11000) ? 400 : 500;
      res.status(status).json(err);
    });
};

// DELETE /api/trips/:tripCode
exports.tripsDeleteTrip = function (req, res) {
  Trip.findOneAndDelete({ code: req.params.tripCode })
    .exec()
    .then(function (trip) {
      if (!trip) {
        return res.status(404).json({ message: 'Trip not found' });
      }
      res.status(204).json(null);
    })
    .catch(function (err) {
      res.status(500).json(err);
    });
};
