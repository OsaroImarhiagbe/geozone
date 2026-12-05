import { useMutation } from "@tanstack/react-query";
import { AuthService } from "../service/auth-service";

import { LoginPayload, SignUpPayload } from "../type/types";

export const useLogin = () => {
  return useMutation({
    mutationFn: async ({ email, password }: LoginPayload) => {
      const response = AuthService.login({ email, password });
      return response;
    },
  });
};

export const useSignup = () => {
  return useMutation({
    mutationFn: async ({ email, password, name }: SignUpPayload) => {
      const response = AuthService.register({ email, password, name });
      return response;
    },
  });
};
