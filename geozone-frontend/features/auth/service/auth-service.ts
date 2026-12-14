import {
  LoginResponseData,
  LoginPayload,
  SignUpPayload,
  SignUpResponseData,
} from "../type/types";
import { api } from "@/api/apiClient";

export const AuthService = {
  login: async (payload: LoginPayload) => {
    const response = await api.post<LoginResponseData>("/auth/login", payload);
    return response.data;
  },
  register: async (payload: SignUpPayload) => {
    const resposne = await api.post<SignUpResponseData>(
      "/auth/register",
      payload,
    );
    return resposne.data;
  },
  logout: async () => {
    await api.post("/auth/logout");
  },
};
