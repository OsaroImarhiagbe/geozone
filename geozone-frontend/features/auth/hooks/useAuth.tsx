"use client";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { AuthService } from "../service/auth-service";
import { useAuthStore } from "../store/useAuthStore";
import type { LoginPayload, SignUpPayload } from "../type/types";
import { toast } from "sonner";

export const useLogin = () => {
  const signIn = useAuthStore((s) => s.signIn);
  const router = useRouter();

  return useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const response = await AuthService.login(payload);
      return response;
    },
    onSuccess: (res) => {
      signIn(res.data.access_token, res.data.user);
      router.push("/");
      toast.success("Welcome Back!", { position: "top-center" });
    },
  });
};

export const useSignup = () => {
  const signIn = useAuthStore((s) => s.signIn);
  const router = useRouter();
  return useMutation({
    mutationFn: async (payload: SignUpPayload) => {
      const response = await AuthService.register(payload);
      return response;
    },
    onSuccess: (res) => {
      signIn(res.data.access_token, res.data.user);
      router.push("/");
      toast.success("Welcome to Munora.ai", {
        position: "top-center",
      });
    },
    onError: (error) => {
      toast.error(`Error: ${error.message}`);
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
