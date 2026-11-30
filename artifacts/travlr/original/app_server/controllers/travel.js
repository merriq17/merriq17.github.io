/*
 * Travel Controller
 * Handles requests for the public-facing marketing pages of the
 * Travlr Getaways site (home page and travel/dive-site listing page).
 */

var mongoose = require('../../app_api/models/db');
var Trip = mongoose.model('trips');

/* GET home page */
exports.index = function (req, res) {
  res.render('index', {
    title: 'Travlr Getaways',
    pageTitle: 'Home',
    isHome: true
  });
};

/* GET travel page */
exports.travel = function (req, res) {
  // Read the trip/dive-site data from MongoDB via the Trip model,
  // instead of a static JSON file, so the page renders dynamically
  // from live data in the database.
  Trip.find({})
    .exec()
    .then(function (trips) {
      res.render('travel', {
        title: 'Travlr Getaways - Travel',
        pageTitle: 'Travel',
        isTravel: true,
        sites: trips
      });
    })
    .catch(function (err) {
      console.error('Error retrieving trips: ' + err);
      res.status(500).render('error', {
        message: 'Unable to retrieve trip data',
        error: { status: 500 }
      });
    });
};
