import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { AuthService } from "../service/auth-service";
import { useAuthStore } from "../store/useAuthStore";
import type { LoginPayload, SignUpPayload } from "../type/types";

// Assumes AuthService.login/register return ApiResponse<LoginResponseData>,
// so the token and user are at res.data.access_token and res.data.user.

export const useLogin = () => {
  const signIn = useAuthStore((s) => s.signIn);
  const router = useRouter();

  return useMutation({
    mutationFn: (payload: LoginPayload) => AuthService.login(payload),
    onSuccess: (res) => {
      signIn(res.data.access_token, res.data.user);
      router.push("/");
    },
  });
};

export const useSignup = () => {
  const signIn = useAuthStore((s) => s.signIn);
  const router = useRouter();

  return useMutation({
    mutationFn: (payload: SignUpPayload) => AuthService.register(payload),
    onSuccess: (res) => {
      signIn(res.data.access_token, res.data.user);
      router.push("/");
    },
  });
};

export const useLogout = () => {
  const signOut = useAuthStore((s) => s.signOut);
  const queryClient = useQueryClient();
  const router = useRouter();

  return useMutation({
    mutationFn: () => AuthService.logout(), // backend clears the httpOnly cookie
    // onSettled, not onSuccess: the user must be signed out locally even if
    // the network call fails.
    onSettled: () => {
      signOut();
      queryClient.clear(); // drop cached per-user data so the next user can't see it
      router.push("/login");
    },
  });
};
