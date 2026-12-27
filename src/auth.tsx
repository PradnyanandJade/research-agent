import Keycloak from "keycloak-js";
import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

const keycloak = new Keycloak({
  url: import.meta.env.VITE_KEYCLOAK_URL || "http://localhost:8080",
  realm: import.meta.env.VITE_KEYCLOAK_REALM || "research-agent",
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || "research-agent-frontend",
});
let initialization: Promise<boolean> | null = null;

interface AuthState {
  keycloak: Keycloak;
  ready: boolean;
  authenticated: boolean;
  error: string | null;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [authenticated, setAuthenticated] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    initialization ??= new Promise<boolean>((resolve, reject) => {
      const timeout = window.setTimeout(
        () => reject(new Error("Keycloak did not respond in time.")),
        8000,
      );
      keycloak.init({
        onLoad: "check-sso",
        silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
        pkceMethod: "S256",
        checkLoginIframe: false,
      }).then(
        (isAuthenticated) => {
          window.clearTimeout(timeout);
          resolve(isAuthenticated);
        },
        (cause: unknown) => {
          window.clearTimeout(timeout);
          reject(cause);
        },
      );
    });
    initialization
      .then((isAuthenticated) => setAuthenticated(isAuthenticated))
      .catch(() => setError("Could not connect to Keycloak. Check its URL and try again."))
      .finally(() => setReady(true));
  }, []);

  const value = useMemo(
    () => ({ keycloak, ready, authenticated, error }),
    [ready, authenticated, error],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const auth = useContext(AuthContext);
  if (!auth) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return auth;
}
