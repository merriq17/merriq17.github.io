/*
 * Mock Users
 * Creates two MOCK admin accounts for testing the login flow.
 * These credentials are for local development only.
 *
 * Usage:  npm run seed:users
 */

var mongoose = require('../models/db');
var User = mongoose.model('users');

var mockUsers = [
  { name: 'Test Admin', email: 'admin@travlr.test', password: 'AdminPass123!' },
  { name: 'Test Editor', email: 'editor@travlr.test', password: 'EditorPass123!' }
];

mongoose.connection.once('open', function () {
  User.deleteMany({ email: { $in: mockUsers.map(function (u) { return u.email; }) } })
    .then(function () {
      return Promise.all(
        mockUsers.map(function (u) {
          var user = new User({ name: u.name, email: u.email });
          user.setPassword(u.password);
          return user.save();
        })
      );
    })
    .then(function (saved) {
      console.log('Created ' + saved.length + ' mock users:');
      saved.forEach(function (u) { console.log('  ' + u.email); });
      mongoose.connection.close();
    })
    .catch(function (err) {
      console.error('Error seeding users: ' + err);
      mongoose.connection.close();
      process.exitCode = 1;
    });
});
