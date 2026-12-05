export interface LoginPayload {
  email: string;
  password: string;
}

export interface SignUpPayload extends LoginPayload {
  name: string;
}

export type AuthUser = {
  id: string;
  email: string;
  name: string | null;
  role: "resident" | "staff" | "admin";
  orgId: string | null;
};

export type AuthStatus = "authenticated" | "unauthenticated";

// export type AuthUser = {
//   user_id: string | undefined;
//   email: string | undefined;
// };
export type Token = {
  access_token: string;
  user: AuthUser;
};
