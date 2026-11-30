/*
 * Populate Database
 * One-off script that loads app_server/data/trips.json and inserts it
 * into the Trips collection, so the app has sample data to read from.
 *
 * Usage:  node app_server/data/seed.js
 */

var path = require('path');
var fs = require('fs');
var mongoose = require('../../app_api/models/db');
var Trip = mongoose.model('trips');

var tripsPath = path.join(__dirname, 'trips.json');
var trips = JSON.parse(fs.readFileSync(tripsPath, 'utf8'));

mongoose.connection.once('open', function () {
  Trip.deleteMany({})
    .then(function () {
      return Trip.insertMany(trips);
    })
    .then(function (inserted) {
      console.log('Inserted ' + inserted.length + ' trips into the database:');
      inserted.forEach(function (trip) {
        console.log('  ' + trip.code + ' - ' + trip.name);
      });
      mongoose.connection.close();
    })
    .catch(function (err) {
      console.error('Error seeding trips: ' + err);
      mongoose.connection.close();
      process.exitCode = 1;
    });
});
