import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";

// Fixed local dev account. Change these if you want, or leave as-is —
// this is only meant for solo local development, not a real deployment.
const DEV_EMAIL = "dev@example.com";
const DEV_PASSWORD = "devpassword123";
const DEV_NAME = "Dev User";

/**
 * Ensures there's a valid session before rendering any protected page.
 * Tries login first; if the account doesn't exist yet, signs it up.
 * Safe to call on every mount - it no-ops once a token is already stored.
 */
export async function ensureDevSession(): Promise<void> {
  const { token, setAuth } = useAuthStore.getState();
  if (token) return;

  const stored = typeof window !== "undefined" ? localStorage.getItem("atlas_token") : null;
  if (stored) return;

  try {
    const res = await api.post("/api/auth/login", {
      email: DEV_EMAIL,
      password: DEV_PASSWORD,
    });
    setAuth(res.data.access_token, res.data.user);
    return;
  } catch {
    // account doesn't exist yet - fall through to signup
  }

  const res = await api.post("/api/auth/signup", {
    email: DEV_EMAIL,
    password: DEV_PASSWORD,
    full_name: DEV_NAME,
  });
  setAuth(res.data.access_token, res.data.user);
}
