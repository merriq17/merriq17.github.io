var jwt = require('jsonwebtoken');

// A signed token for a user with the given role, like the one login returns.
exports.tokenFor = function (role, options) {
  return jwt.sign(
    { _id: '64f0c0ffee0000000000abcd', email: role + '@travlr.test', name: 'Test ' + role, role: role },
    process.env.JWT_SECRET,
    Object.assign({ expiresIn: '1h', algorithm: 'HS256' }, options || {})
  );
};

// A trip that passes every validation rule.
exports.validTrip = function (overrides) {
  return Object.assign(
    {
      code: 'TEST01',
      name: 'Test Reef',
      length: '3 nights / 4 days',
      start: '2026-12-01',
      resort: 'Test Reef Resort',
      perPerson: '$899.00',
      image: '/images/reef1.jpg',
      description: 'A short but valid description of the trip.'
    },
    overrides || {}
  );
};

// Mongoose query objects chain .sort() and .exec(); this fakes that chain.
exports.query = function (result, error) {
  var q = {
    sort: function () { return q; },
    exec: function () { return error ? Promise.reject(error) : Promise.resolve(result); }
  };
  return q;
};
