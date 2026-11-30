/*
 * Passport "local" strategy: the login form submits an email and a
 * password, and this checks them against the users collection.
 */

var passport = require('passport');
var LocalStrategy = require('passport-local').Strategy;
var mongoose = require('../models/db');
var User = mongoose.model('users');

passport.use(
  new LocalStrategy({ usernameField: 'email' }, function (username, password, done) {
    User.findOne({ email: String(username).toLowerCase() })
      .exec()
      .then(function (user) {
        // Same message for unknown email and wrong password so the API
        // does not reveal which emails are registered.
        if (!user || !user.validPassword(password)) {
          return done(null, false, { message: 'Incorrect email or password.' });
        }
        return done(null, user);
      })
      .catch(function (err) {
        return done(err);
      });
  })
);
