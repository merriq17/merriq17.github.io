/*
 * Database Access Module
 * Connects the Travlr Getaways app to a MongoDB database using Mongoose.
 * Requiring this file from app.js is enough to open the connection.
 */

var mongoose = require('mongoose');

// Allow the connection string to be overridden with an environment
// variable (e.g. for a hosted database) but default to a local
// MongoDB instance and database named "travlr".
var dbURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/travlr';

mongoose.connect(dbURI);

// Keep a reference to the underlying connection so we can react to
// connection lifecycle events (open, error, disconnect).
var db = mongoose.connection;

mongoose.set('debug', true);

db.on('connected', function () {
  console.log('Mongoose connected to ' + dbURI);
});

db.on('error', function (err) {
  console.error('Mongoose connection error: ' + err);
});

db.on('disconnected', function () {
  console.log('Mongoose disconnected');
});

// If the Node process ends, close the Mongoose connection cleanly.
process.on('SIGINT', function () {
  db.close(function () {
    console.log('Mongoose disconnected through app termination');
    process.exit(0);
  });
});

// Load the models so their schemas are registered with Mongoose
// as soon as the database module is required.
require('./travel');
require('./user');

module.exports = mongoose;
