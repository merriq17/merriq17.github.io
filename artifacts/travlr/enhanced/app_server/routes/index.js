var express = require('express');
var router = express.Router();

// Controller import
var travelController = require('../controllers/travel');

/* GET home page. */
router.get('/', travelController.index);

/* GET travel page. */
router.get('/travel', travelController.travel);

module.exports = router;
