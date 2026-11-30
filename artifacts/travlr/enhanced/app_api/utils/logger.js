/*
 * Minimal structured logger
 * Writes one JSON object per line, so the output is easy to search and ship
 * to a log service. Values stored under sensitive key names are replaced
 * before anything is written, so a password or token can not end up in a log
 * by accident.
 */

var config = require('../config');

var LEVELS = { debug: 10, info: 20, warn: 30, error: 40, silent: 100 };
var SENSITIVE = /pass(word)?|token|authorization|secret|hash|salt|cookie/i;

function redact(value, depth) {
  if (value === null || typeof value !== 'object' || depth > 3) {
    return value;
  }
  var copy = Array.isArray(value) ? [] : {};
  Object.keys(value).forEach(function (key) {
    copy[key] = SENSITIVE.test(key) ? '[redacted]' : redact(value[key], depth + 1);
  });
  return copy;
}

function write(level, message, meta) {
  if (LEVELS[level] < (LEVELS[config.logLevel] || LEVELS.info)) {
    return;
  }
  var entry = Object.assign({ time: new Date().toISOString(), level: level, message: message }, redact(meta || {}, 0));
  var line = JSON.stringify(entry);
  if (level === 'error' || level === 'warn') {
    console.error(line);
  } else {
    console.log(line);
  }
}

module.exports = {
  debug: function (message, meta) { write('debug', message, meta); },
  info: function (message, meta) { write('info', message, meta); },
  warn: function (message, meta) { write('warn', message, meta); },
  error: function (message, meta) { write('error', message, meta); },
  redact: redact
};
