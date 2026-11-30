/*
 * Authentication API Controller
 *   POST /api/login      check credentials, returns a JWT          (public)
 *   POST /api/register   create a user with a role                 (admin only)
 */

var passport = require('passport');
var matchedData = require('express-validator').matchedData;
var mongoose = require('../models/db');
var roles = require('../models/roles');
var logger = require('../utils/logger');
var User = mongoose.model('users');

// POST /api/register
// Only an admin can reach this (see routes). It no longer hands back a token:
// the new user logs in with their own password.
exports.register = function (req, res, next) {
  var data = matchedData(req, { locations: ['body'] });
  var user = new User({
    name: data.name,
    email: data.email,
    role: data.role || roles.DEFAULT_ROLE
  });

  user
    .setPassword(data.password)
    .then(function () {
      return user.save();
    })
    .then(function () {
      logger.info('User created', { newUserId: user._id, role: user.role, createdBy: req.auth._id });
      res.status(201).json({ _id: user._id, name: user.name, email: user.email, role: user.role });
    })
    .catch(function (err) {
      if (err.code === 11000) {
        return res.status(400).json({ message: 'That email is already registered.' });
      }
      next(err);
    });
};

// POST /api/login
exports.login = function (req, res, next) {
  passport.authenticate('local', { session: false }, function (err, user, info) {
    if (err) {
      return next(err);
    }
    if (!user) {
      logger.warn('Failed login', { ip: req.ip });
      return res.status(401).json(info);
    }
    logger.info('Login succeeded', { userId: user._id, role: user.role });
    res.status(200).json({ token: user.generateJwt() });
  })(req, res, next);
};
