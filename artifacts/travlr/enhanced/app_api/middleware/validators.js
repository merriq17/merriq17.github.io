/*
 * Input validation and sanitization (express-validator)
 * Every value that arrives in a request body or URL is checked here before a
 * controller sees it. Bad input is rejected with 400 and a list of the fields
 * that failed. Controllers then read only the validated fields, so extra
 * fields a client sends are ignored.
 *
 * Checking that each field is a string also blocks NoSQL operator injection,
 * for example {"email": {"$gt": ""}}.
 */

var expressValidator = require('express-validator');
var body = expressValidator.body;
var param = expressValidator.param;
var validationResult = expressValidator.validationResult;
var roles = require('../models/roles');

var CODE_PATTERN = /^[A-Za-z0-9-]{3,20}$/;
var PRICE_PATTERN = /^\$\d{1,3}(,\d{3})*(\.\d{2})?$/;
var IMAGE_PATTERN = /^\/images\/[A-Za-z0-9._-]+\.(jpg|jpeg|png|gif|webp)$/i;

// Reject angle brackets so text can never be mistaken for markup.
// (Templates and Angular also escape output, so this is a second layer.)
function noMarkup(value) {
  if (/[<>]/.test(value)) {
    throw new Error('must not contain < or >');
  }
  return true;
}

// Reusable rule for a plain text field with a length range.
function text(field, min, max, label) {
  return body(field)
    .isString().withMessage(label + ' must be text')
    .bail()
    .stripLow()
    .trim()
    .isLength({ min: min, max: max }).withMessage(label + ' must be ' + min + ' to ' + max + ' characters')
    .bail()
    .custom(noMarkup).withMessage(label + ' must not contain < or >');
}

// Sends the 400 response if any rule above failed.
function handleErrors(req, res, next) {
  var result = validationResult(req);
  if (result.isEmpty()) {
    return next();
  }
  return res.status(400).json({
    message: 'Validation failed.',
    errors: result.array().map(function (e) {
      return { field: e.path, message: e.msg };
    })
  });
}

var tripCodeParam = param('tripCode')
  .matches(CODE_PATTERN)
  .withMessage('Trip code must be 3 to 20 letters, numbers, or dashes');

var tripFields = [
  body('code')
    .isString().withMessage('Code must be text')
    .bail()
    .trim()
    .matches(CODE_PATTERN).withMessage('Code must be 3 to 20 letters, numbers, or dashes'),
  text('name', 2, 100, 'Name'),
  text('length', 3, 50, 'Length'),
  body('start')
    .isString().withMessage('Start date must be text')
    .bail()
    .trim()
    .isISO8601({ strict: true }).withMessage('Start date must be a valid date such as 2026-11-14'),
  text('resort', 2, 100, 'Resort'),
  body('perPerson')
    .isString().withMessage('Price must be text')
    .bail()
    .trim()
    .matches(PRICE_PATTERN).withMessage('Price must look like $899.00'),
  body('image')
    .isString().withMessage('Image must be text')
    .bail()
    .trim()
    .matches(IMAGE_PATTERN).withMessage('Image must be a path like /images/reef1.jpg'),
  body('description')
    .isString().withMessage('Description must be text')
    .bail()
    .stripLow(true)
    .trim()
    .isLength({ min: 10, max: 2000 }).withMessage('Description must be 10 to 2000 characters')
    .bail()
    .custom(noMarkup).withMessage('Description must not contain < or >')
];

module.exports = {
  // GET /trips/:tripCode and DELETE /trips/:tripCode
  tripCode: [tripCodeParam, handleErrors],

  // POST /trips
  tripBody: tripFields.concat([handleErrors]),

  // PUT /trips/:tripCode
  tripUpdate: [tripCodeParam].concat(tripFields, [handleErrors]),

  // POST /login
  login: [
    body('email').isString().withMessage('Email must be text').bail().trim().isLength({ min: 1, max: 254 }),
    body('password').isString().withMessage('Password must be text').bail().isLength({ min: 1, max: 128 }),
    handleErrors
  ],

  // POST /register (admin only)
  register: [
    text('name', 2, 100, 'Name'),
    body('email')
      .isString().withMessage('Email must be text')
      .bail()
      .trim()
      .toLowerCase()
      .isLength({ max: 254 })
      .isEmail().withMessage('Email must be a valid address'),
    body('password')
      .isString().withMessage('Password must be text')
      .bail()
      .isLength({ min: 8, max: 128 }).withMessage('Password must be 8 to 128 characters'),
    body('role')
      .optional()
      .isIn(roles.ROLES).withMessage('Role must be one of: ' + roles.ROLES.join(', ')),
    handleErrors
  ]
};
