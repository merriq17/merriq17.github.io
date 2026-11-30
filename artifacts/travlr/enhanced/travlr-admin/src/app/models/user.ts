export type UserRole = 'admin' | 'editor';

export interface User {
  _id?: string;
  name: string;
  email: string;
  role?: UserRole;
}
