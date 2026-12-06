import { create } from "zustand";
import type { AuthState } from "../type/types";

// Not persisted: the access token lives in memory only, and the session is
// restored from the httpOnly refresh cookie on load (see AuthBootstrap).
export const useAuthStore = create<AuthState>()((set) => ({
  isAuthenticated: false,
  user: null,
  token: null,

  tokenTrigger: (token) => set({ token }),
  tokenClear: () => set({ token: null }),

  signIn: (accessToken, user) =>
    set({ token: accessToken, user, isAuthenticated: true }),

  hydrate: (user) => set({ user, isAuthenticated: true }),

  signOut: () => set({ token: null, user: null, isAuthenticated: false }),
}));

// isAuthenticated is derived from status, never stored, so it can't drift.
export const useAuthUser = () => useAuthStore((s) => s.user);
