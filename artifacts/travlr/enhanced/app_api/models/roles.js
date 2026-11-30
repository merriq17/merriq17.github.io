/*
 * User roles
 *   admin   can add, edit, and delete trips, and can create new users.
 *   editor  can add and edit trips, but can not delete them or manage users.
 * Anyone who is not logged in can only read trips.
 */

module.exports = {
  ROLES: ['admin', 'editor'],
  DEFAULT_ROLE: 'editor' // least privilege: new accounts never start as admin
};
