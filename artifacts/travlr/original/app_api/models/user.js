/*
 * User Schema/Model
 * Stores an admin user. Plain-text passwords are never saved: each user
 * gets a random salt and a PBKDF2 hash of (password + salt).
 */

var mongoose = require('mongoose');
var crypto = require('crypto');
var jwt = require('jsonwebtoken');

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
  hash: String,
  salt: String
});

// Create a new random salt and store the hash for the given password.
userSchema.methods.setPassword = function (password) {
  this.salt = crypto.randomBytes(16).toString('hex');
  this.hash = crypto
    .pbkdf2Sync(password, this.salt, HASH_ITERATIONS, HASH_LENGTH, HASH_DIGEST)
    .toString('hex');
};

// Compare a login attempt against the stored hash (constant-time compare).
userSchema.methods.validPassword = function (password) {
  var attempt = crypto.pbkdf2Sync(password, this.salt, HASH_ITERATIONS, HASH_LENGTH, HASH_DIGEST);
  var stored = Buffer.from(this.hash, 'hex');
  return stored.length === attempt.length && crypto.timingSafeEqual(stored, attempt);
};

// Sign a JSON Web Token that identifies this user.
userSchema.methods.generateJwt = function () {
  return jwt.sign(
    { _id: this._id, email: this.email, name: this.name },
    process.env.JWT_SECRET,
    { expiresIn: process.env.JWT_EXPIRES_IN || '1h' }
  );
};

mongoose.model('users', userSchema);
