export interface LoginPayload {
  email: string;
  password: string;
}

export interface SignUpPayload extends LoginPayload {
  firstName: string;
  lastName: string;
}

// One user type everywhere (wire and store). The backend must serialize
// `id`, not `user_id`: in Pydantic use Field(serialization_alias="id") or
// rename the field, otherwise user.id is undefined on the client.
export interface AuthenticatedUser {
  id: string;
  email: string;
  name?: string | null;
  role?: "resident" | "staff" | "admin";
  orgId?: string | null;
}

// refresh_token is intentionally absent: it travels only in the httpOnly cookie.
export interface LoginResponseData {
  access_token: string;
  user: AuthenticatedUser;
}
export interface SignUpResponseData {
  access_token: string;
  user: AuthenticatedUser;
}

export interface AuthState {
  isAuthenticated: boolean;
  user: AuthenticatedUser | null;

  token: string | null;
  tokenTrigger: (value: string) => void;
  tokenClear: () => void;

  // After login/signup: token and user together.
  signIn: (accessToken: string, user: AuthenticatedUser) => void;
  // After bootstrap: the interceptor already stored the refreshed token.
  hydrate: (user: AuthenticatedUser) => void;
  // Clears client state. The backend logout call must clear the cookie.
  signOut: () => void;
}
