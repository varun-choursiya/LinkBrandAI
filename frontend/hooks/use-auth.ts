"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";

import { api } from "@/lib/api";
import { clearSession, getStoredUser, getToken, setSession } from "@/lib/storage";
import type { AuthResponse, UserProfile } from "@/lib/types";

const publicRoutes = ["/login", "/signup"];

export function useAuth() {
  const [user, setUser] = useState<UserProfile | null>(() => getStoredUser<UserProfile>());
  const [loading, setLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    const token = getToken();
    const isPublic = publicRoutes.includes(pathname);

    if (!token) {
      setLoading(false);
      if (!isPublic && pathname !== "/") router.replace("/login");
      return;
    }

    api.profile()
      .then((profile) => {
        setUser(profile);
        setSession(token, profile);
        if (pathname === "/") router.replace("/dashboard");
      })
      .catch(() => {
        clearSession();
        setUser(null);
        if (!isPublic) router.replace("/login");
      })
      .finally(() => setLoading(false));
  }, [pathname, router]);

  function completeAuth(response: AuthResponse) {
    setSession(response.access_token, response.user);
    setUser(response.user);
    router.replace("/dashboard");
  }

  function logout() {
    clearSession();
    setUser(null);
    router.replace("/login");
  }

  return { user, loading, completeAuth, logout };
}
