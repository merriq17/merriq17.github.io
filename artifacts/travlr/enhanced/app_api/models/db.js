/*
 * Database Access Module
 * Connects the Travlr Getaways app to a MongoDB database using Mongoose.
 * Requiring this file from app.js is enough to open the connection.
 */

var mongoose = require('mongoose');
var config = require('../config');
var logger = require('../utils/logger');

// Never write a username or password from the connection string to the log.
function safeUri(uri) {
  return uri.replace(/\/\/[^@/]*@/, '//***@');
}

// Query logging prints every database call, so it is off unless requested
// with MONGOOSE_DEBUG=true.
mongoose.set('debug', config.mongooseDebug);

// Automated tests replace the data layer, so they do not open a connection.
if (!config.isTest) {
  mongoose.connect(config.mongoUri).catch(function (err) {
    logger.error('Initial MongoDB connection failed', { error: err.message });
  });
}

// Keep a reference to the underlying connection so we can react to
// connection lifecycle events (open, error, disconnect).
var db = mongoose.connection;

db.on('connected', function () {
  logger.info('Mongoose connected', { uri: safeUri(config.mongoUri) });
});

db.on('error', function (err) {
  logger.error('Mongoose connection error', { error: err.message });
});

db.on('disconnected', function () {
  logger.info('Mongoose disconnected');
});

// If the Node process ends, close the Mongoose connection cleanly.
// (Mongoose 7 no longer accepts a callback, so this uses the promise form.)
process.on('SIGINT', function () {
  db.close().then(function () {
    logger.info('Mongoose disconnected through app termination');
    process.exit(0);
  });
});

// Load the models so their schemas are registered with Mongoose
// as soon as the database module is required.
require('./travel');
require('./user');

module.exports = mongoose;
