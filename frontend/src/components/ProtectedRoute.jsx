import { useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { apiFetch, clearSession, getAuthToken, updateStoredUser } from "../api";

function ProtectedRoute({ children }) {
  const location = useLocation();
  const [status, setStatus] = useState(getAuthToken() ? "checking" : "unauthenticated");

  useEffect(() => {
    if (!getAuthToken()) return undefined;

    const controller = new AbortController();
    const validateSession = async () => {
      try {
        const response = await apiFetch("/me", { signal: controller.signal }, true);
        if (!response.ok) {
          clearSession();
          setStatus("unauthenticated");
          return;
        }
        updateStoredUser(await response.json());
        setStatus("authenticated");
      } catch (error) {
        if (error.name !== "AbortError") {
          clearSession();
          setStatus("unauthenticated");
        }
      }
    };

    validateSession();
    return () => controller.abort();
  }, []);

  if (status === "checking") {
    return <main className="route-loading" role="status">Checking your session...</main>;
  }

  if (status !== "authenticated") {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }

  return children;
}

export default ProtectedRoute;
