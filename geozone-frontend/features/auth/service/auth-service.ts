import {
  LoginResponseData,
  LoginPayload,
  SignUpPayload,
  SignUpResponseData,
} from "../type/types";
import { api } from "@/api/apiClient";
export const AuthService = {
  login: async ({ email, password }: LoginPayload) => {
    const response = await api.post<LoginResponseData>(
      "/auth/login",
      { email, password },
      { withCredentials: true },
    );
    return response.data;
  },
  register: async ({ email, password, name }: SignUpPayload) => {
    const resposne = await api.post<SignUpResponseData>( // Look into the api response
      "/auth/register",
      { email, password, name },
      { withCredentials: true },
    );
    console.log("AUTHSERVICE - result:", resposne);
    console.log("AUTHSERVICE - result.data:", resposne.data);
    return resposne.data;
  },
  logout: async () => {
    await api.post("/auth/logout");
  },
};
