/*
 * Authentication API Controller
 *   POST /api/register   create a user, returns a JWT
 *   POST /api/login      check credentials, returns a JWT
 */

var passport = require('passport');
var mongoose = require('../models/db');
var User = mongoose.model('users');

// POST /api/register
exports.register = function (req, res) {
  var body = req.body || {};

  if (!body.name || !body.email || !body.password) {
    return res.status(400).json({ message: 'All fields required: name, email, password.' });
  }
  if (typeof body.password !== 'string' || body.password.length < 8) {
    return res.status(400).json({ message: 'Password must be at least 8 characters.' });
  }

  var user = new User({ name: body.name, email: body.email });
  user.setPassword(body.password);

  user
    .save()
    .then(function () {
      res.status(201).json({ token: user.generateJwt() });
    })
    .catch(function (err) {
      if (err.code === 11000) {
        return res.status(400).json({ message: 'That email is already registered.' });
      }
      var status = err.name === 'ValidationError' ? 400 : 500;
      res.status(status).json({ message: err.message });
    });
};

// POST /api/login
exports.login = function (req, res) {
  var body = req.body || {};

  if (!body.email || !body.password) {
    return res.status(400).json({ message: 'All fields required: email, password.' });
  }

  passport.authenticate('local', { session: false }, function (err, user, info) {
    if (err) {
      return res.status(500).json({ message: 'Login failed.' });
    }
    if (!user) {
      return res.status(401).json(info);
    }
    res.status(200).json({ token: user.generateJwt() });
  })(req, res);
};
