/*
 * Trip Schema/Model
 * Defines the shape and validation rules for a single Travlr Getaways
 * trip/dive-site document, and registers it with Mongoose as the
 * "trips" collection.
 */

var mongoose = require('mongoose');

var tripSchema = new mongoose.Schema({
  code: {
    type: String,
    required: [true, 'Trip code is required'],
    unique: true,
    trim: true
  },
  name: {
    type: String,
    required: [true, 'Trip name is required'],
    trim: true
  },
  length: {
    type: String,
    required: [true, 'Trip length is required']
  },
  start: {
    type: Date,
    required: [true, 'Start date is required']
  },
  resort: {
    type: String,
    required: [true, 'Resort is required']
  },
  perPerson: {
    type: String,
    required: [true, 'Price per person is required']
  },
  image: {
    type: String,
    required: [true, 'Image is required']
  },
  description: {
    type: String,
    required: [true, 'Description is required']
  }
});

// Registers the model as the "trips" collection.
mongoose.model('trips', tripSchema);
