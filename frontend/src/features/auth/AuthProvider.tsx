import { useCallback, useEffect, useState, type ReactNode } from "react";

import * as authApi from "../../api/endpoints/auth";
import type { RegisterRequest, User } from "../../types/auth";
import { AuthContext } from "./auth-context";

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const applyToken = useCallback(async (token: string): Promise<User> => {
    setAccessToken(token);
    const profile = await authApi.me(token);
    setUser(profile);
    return profile;
  }, []);

  const bootstrap = useCallback(async () => {
    try {
      const token = await authApi.refresh();
      await applyToken(token.access_token);
    } catch {
      setUser(null);
      setAccessToken(null);
    } finally {
      setIsLoading(false);
    }
  }, [applyToken]);

  useEffect(() => {
    void bootstrap();
  }, [bootstrap]);

  const login = useCallback(
    async (email: string, password: string): Promise<User> => {
      const token = await authApi.login({ email, password });
      return applyToken(token.access_token);
    },
    [applyToken],
  );

  const register = useCallback(
    async (payload: RegisterRequest): Promise<void> => {
      await authApi.register(payload);
      await login(payload.email, payload.password);
    },
    [login],
  );

  const logout = useCallback(async (): Promise<void> => {
    try {
      await authApi.logout();
    } finally {
      setUser(null);
      setAccessToken(null);
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{ user, accessToken, isLoading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}
