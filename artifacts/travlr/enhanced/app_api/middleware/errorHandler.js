/*
 * Central API error handling
 * Controllers pass any unexpected error to next(err). This one place decides
 * what the client sees and what goes in the log:
 *   - Known client mistakes (bad JSON, bad data) get a clear 4xx message.
 *   - Everything else is logged in full (with the stack) on the server, and
 *     the client only gets a generic 500, so database errors, file paths, and
 *     stack traces are never sent over the network.
 */

var logger = require('../utils/logger');

// Unknown /api URL: JSON instead of the HTML error page.
exports.apiNotFound = function (req, res) {
  res.status(404).json({ message: 'Not found.' });
};

exports.apiErrorHandler = function (err, req, res, next) {
  if (res.headersSent) {
    return next(err);
  }

  // Body could not be parsed as JSON
  if (err.type === 'entity.parse.failed') {
    return res.status(400).json({ message: 'Request body is not valid JSON.' });
  }

  // Body larger than the limit set in app.js
  if (err.type === 'entity.too.large') {
    return res.status(413).json({ message: 'Request body is too large.' });
  }

  // Mongoose schema validation (last line of defense behind the validators)
  if (err.name === 'ValidationError' && err.errors) {
    return res.status(400).json({
      message: 'Validation failed.',
      errors: Object.keys(err.errors).map(function (key) {
        return { field: key, message: err.errors[key].message };
      })
    });
  }

  // A value that can not be converted to the field's type
  if (err.name === 'CastError') {
    return res.status(400).json({ message: 'One of the values has the wrong type.' });
  }

  // Duplicate value in a unique field (trip code or user email)
  if (err.code === 11000) {
    return res.status(400).json({ message: 'That value is already in use.' });
  }

  // Anything else is our fault: log the details, hide them from the client.
  logger.error('Unhandled API error', {
    method: req.method,
    path: req.originalUrl,
    ip: req.ip,
    error: err.message,
    stack: err.stack
  });
  return res.status(500).json({ message: 'Something went wrong. Please try again later.' });
};
