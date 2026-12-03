import { create } from "zustand";

export interface UserProfile {
  user_id: string;
  email: string;
  role: string;
  full_name: string;
}

interface AuthState {
  token: string | null;
  user: UserProfile | null;
  hydrated: boolean;
  login: (token: string, user: UserProfile) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  hydrated: false,
  login: (token: string, user: UserProfile) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("iot_auth_token", token);
      localStorage.setItem("iot_auth_user", JSON.stringify(user));
    }
    set({ token, user, hydrated: true });
  },
  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("iot_auth_token");
      localStorage.removeItem("iot_auth_user");
    }
    set({ token: null, user: null, hydrated: true });
  },
  hydrate: () => {
    if (typeof window !== "undefined") {
      const storedToken = localStorage.getItem("iot_auth_token");
      const storedUser = localStorage.getItem("iot_auth_user");
      let parsedUser: UserProfile | null = null;
      if (storedUser) {
        try {
          parsedUser = JSON.parse(storedUser);
        } catch {
          parsedUser = null;
        }
      }
      set({
        token: storedToken,
        user: parsedUser,
        hydrated: true,
      });
    } else {
      set({ hydrated: true });
    }
  },
}));
