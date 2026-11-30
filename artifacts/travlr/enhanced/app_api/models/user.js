/*
 * User Schema/Model
 * Stores an admin or editor user. Plain-text passwords are never saved: each
 * user gets a random salt and a PBKDF2 hash of (password + salt). Hashing runs
 * asynchronously, so a burst of logins can not freeze the whole server.
 */

var mongoose = require('mongoose');
var crypto = require('crypto');
var util = require('util');
var jwt = require('jsonwebtoken');
var config = require('../config');
var roles = require('./roles');

var pbkdf2 = util.promisify(crypto.pbkdf2);

var HASH_ITERATIONS = 120000;
var HASH_LENGTH = 64;
var HASH_DIGEST = 'sha512';

var userSchema = new mongoose.Schema({
  email: {
    type: String,
    required: [true, 'Email is required'],
    unique: true,
    lowercase: true,
    trim: true
  },
  name: {
    type: String,
    required: [true, 'Name is required'],
    trim: true
  },
  // Accounts without a role (created before roles existed) load as "editor".
  role: {
    type: String,
    enum: roles.ROLES,
    default: roles.DEFAULT_ROLE,
    required: true
  },
  hash: String,
  salt: String
});

// Create a new random salt and store the hash for the given password.
userSchema.methods.setPassword = async function (password) {
  this.salt = crypto.randomBytes(16).toString('hex');
  var key = await pbkdf2(password, this.salt, HASH_ITERATIONS, HASH_LENGTH, HASH_DIGEST);
  this.hash = key.toString('hex');
};

// Compare a login attempt against the stored hash (constant-time compare).
userSchema.methods.validPassword = async function (password) {
  var attempt = await pbkdf2(password, this.salt, HASH_ITERATIONS, HASH_LENGTH, HASH_DIGEST);
  var stored = Buffer.from(this.hash, 'hex');
  return stored.length === attempt.length && crypto.timingSafeEqual(stored, attempt);
};

// Do the same amount of work as a real password check. Used when the email is
// unknown, so response time does not reveal which emails are registered.
userSchema.statics.burnHash = function (password) {
  return pbkdf2(String(password), 'travlr-unknown-user-salt', HASH_ITERATIONS, HASH_LENGTH, HASH_DIGEST);
};

// Sign a JSON Web Token that identifies this user and carries their role.
userSchema.methods.generateJwt = function () {
  return jwt.sign(
    { _id: this._id, email: this.email, name: this.name, role: this.role },
    config.jwtSecret,
    { expiresIn: config.jwtExpiresIn, algorithm: 'HS256' }
  );
};

mongoose.model('users', userSchema);
