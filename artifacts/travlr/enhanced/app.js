// Load JWT_SECRET etc. from .env before anything else needs them.
require('dotenv').config();

var createError = require('http-errors');
var express = require('express');
var path = require('path');
var cookieParser = require('cookie-parser');
var logger = require('morgan');
var hbs = require('hbs');
var passport = require('passport');
var helmet = require('helmet');

// All settings come from environment variables (see app_api/config/index.js).
// Loading it also stops the server from starting without a JWT_SECRET.
var config = require('./app_api/config');
var log = require('./app_api/utils/logger');
var limiters = require('./app_api/middleware/rateLimiters');
var errorHandler = require('./app_api/middleware/errorHandler');

var indexRouter = require('./app_server/routes/index');
var usersRouter = require('./routes/users');
var apiRouter = require('./app_api/routes/index');

// Open the Mongoose connection to MongoDB and register the Trip and User models.
require('./app_api/models/db');

// Register the passport local (email + password) strategy.
require('./app_api/config/passport');

var app = express();

// Behind a proxy or load balancer, trust its forwarded client address so rate
// limiting counts the real client and not the proxy.
if (config.trustProxy > 0) {
  app.set('trust proxy', config.trustProxy);
}

// view engine setup
app.set('views', path.join(__dirname, 'app_server', 'views'));
app.set('view engine', 'hbs');
hbs.registerPartials(path.join(__dirname, 'app_server', 'views', 'partials'));

// Standard security headers (clickjacking, MIME sniffing, and so on). Images in
// /public are loaded by the Angular admin app from a different origin, so they
// must be allowed to load cross-origin.
// The "upgrade to HTTPS" rule is only turned on in production, because it
// breaks the site when it is opened over plain http://localhost.
app.use(helmet({
  crossOriginResourcePolicy: { policy: 'cross-origin' },
  contentSecurityPolicy: {
    useDefaults: true,
    directives: { upgradeInsecureRequests: config.isProduction ? [] : null }
  }
}));

app.use(logger(config.isProduction ? 'combined' : 'dev', { skip: function () { return config.isTest; } }));
app.use(express.json({ limit: '10kb' }));
app.use(express.urlencoded({ extended: false, limit: '10kb' }));
app.use(cookieParser());
app.use(express.static(path.join(__dirname, 'public')));
app.use(passport.initialize());

// Allow the Angular admin SPA (served from a different origin during
// development) to call the REST API. Only origins listed in CORS_ORIGINS
// are allowed, instead of one address written into the code.
app.use('/api', function (req, res, next) {
  var origin = req.headers.origin;
  res.header('Vary', 'Origin');
  if (origin && config.corsOrigins.indexOf(origin) !== -1) {
    res.header('Access-Control-Allow-Origin', origin);
    res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept, Authorization');
    res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  }
  if (req.method === 'OPTIONS') {
    return res.sendStatus(204);
  }
  next();
});

// General cap on how many API requests one client can make.
app.use('/api', limiters.apiLimiter);

app.use('/', indexRouter);
app.use('/api', apiRouter);
app.use('/users', usersRouter);

// API: unknown URLs and every error get a JSON answer, never an HTML page.
app.use('/api', errorHandler.apiNotFound);
app.use('/api', errorHandler.apiErrorHandler);

// catch 404 and forward to error handler
app.use(function(req, res, next) {
  next(createError(404));
});

// error handler (web pages)
app.use(function(err, req, res, next) {
  var status = err.status || 500;
  if (status >= 500) {
    log.error('Unhandled page error', { method: req.method, path: req.originalUrl, error: err.message, stack: err.stack });
  }

  // set locals, only providing error in development
  res.locals.message = status >= 500 && config.isProduction ? 'Something went wrong.' : err.message;
  res.locals.error = req.app.get('env') === 'development' ? err : {};

  // render the error page
  res.status(status);
  res.render('error');
});

module.exports = app;
