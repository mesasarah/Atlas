"use client";

import { create } from "zustand";

interface User {
  id: string;
  email: string;
  full_name?: string;
}

interface AuthState {
  token: string | null;
  user: User | null;
  setAuth: (token: string, user: User) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  setAuth: (token, user) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("atlas_token", token);
      localStorage.setItem("atlas_user", JSON.stringify(user));
    }
    set({ token, user });
  },
  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("atlas_token");
      localStorage.removeItem("atlas_user");
    }
    set({ token: null, user: null });
  },
  hydrate: () => {
    if (typeof window === "undefined") return;
    const token = localStorage.getItem("atlas_token");
    const userRaw = localStorage.getItem("atlas_user");
    if (token && userRaw) {
      set({ token, user: JSON.parse(userRaw) });
    }
  },
}));
