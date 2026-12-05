import { create } from "zustand";
import { useTokenStore } from "@/api/store/useTokenStore";
import { AuthUser, AuthStatus } from "../type/types";

// "loading" is the state on first page load, before we know whether the
// httpOnly refresh cookie gives us a session. Without it, logged-in users
// see a logged-out UI flash on every refresh.

interface AuthState {
  status: AuthStatus;
  user: AuthUser | null;

  // After login: store the access token and the user together.
  signIn: (accessToken: string, user: AuthUser) => void;
  // After bootstrap: the token is already in useTokenStore (the 401
  // interceptor set it during refresh), so only the user is needed.
  hydrate: (user: AuthUser) => void;
  // Clears client state. Logout must also call your backend to clear the
  // httpOnly refresh cookie; this alone cannot touch it.
  signOut: () => void;
}

// Deliberately NOT persisted. The access token lives in memory only and the
// session is restored from the refresh cookie, so nothing sensitive sits in
// localStorage.
export const useAuthStore = create<AuthState>()((set) => ({
  status: "unauthenticated",
  user: null,

  signIn: (accessToken, user) => {
    useTokenStore.getState().tokenTrigger(accessToken);
    set({ status: "authenticated", user });
  },

  hydrate: (user) => set({ status: "authenticated", user }),

  signOut: () => {
    useTokenStore.getState().tokenClear();
    set({ status: "unauthenticated", user: null });
  },
}));

// Selectors: components subscribe to exactly what they need, so a
// profile change doesn't re-render everything that only checks login state.
// isAuthenticated is derived, never stored, so it can't drift from status.
export const useIsAuthenticated = () =>
  useAuthStore((s) => s.status === "authenticated");
export const useAuthStatus = () => useAuthStore((s) => s.status);
export const useAuthUser = () => useAuthStore((s) => s.user);
