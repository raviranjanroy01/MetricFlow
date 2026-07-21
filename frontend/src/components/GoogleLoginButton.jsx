import { useEffect, useRef, useState } from "react";
import { apiFetch, GOOGLE_LOGIN_CONFIGURED, readApiError, storeSession } from "../api";

const GOOGLE_SCRIPT_ID = "google-identity-services";
const GOOGLE_SCRIPT_URL = "https://accounts.google.com/gsi/client";

function GoogleLoginButton({ onSuccess, onError, text = "signin_with" }) {
  const buttonRef = useRef(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [serverClientId, setServerClientId] = useState("");
  const [configurationError, setConfigurationError] = useState("");
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID?.trim();
  const configuredClientId = GOOGLE_LOGIN_CONFIGURED ? clientId : serverClientId;

  useEffect(() => {
    if (clientId) return undefined;

    const controller = new AbortController();
    const loadGoogleConfiguration = async () => {
      try {
        const response = await apiFetch("/auth/google/config", {
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(await readApiError(response, "Google sign-in is unavailable."));
        }
        const configuration = await response.json();
        if (!configuration.client_id) {
          throw new Error("Google sign-in is not configured.");
        }
        setServerClientId(configuration.client_id);
      } catch (error) {
        if (error.name !== "AbortError") {
          setConfigurationError(error.message || "Google sign-in is unavailable.");
        }
      }
    };

    loadGoogleConfiguration();
    return () => controller.abort();
  }, [clientId]);

  useEffect(() => {
    if (!configuredClientId) return undefined;

    let cancelled = false;

    const authenticate = async ({ credential }) => {
      if (!credential || cancelled) return;
      setIsSubmitting(true);
      try {
        const response = await apiFetch("/auth/google", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ credential }),
        });
        if (!response.ok) {
          throw new Error(await readApiError(response, "Google sign-in failed."));
        }
        const session = await response.json();
        storeSession(session);
        onSuccess(session);
      } catch (error) {
        onError(error.message || "Google sign-in failed.");
      } finally {
        if (!cancelled) setIsSubmitting(false);
      }
    };

    const renderButton = () => {
      if (cancelled || !window.google?.accounts?.id || !buttonRef.current) return;
      buttonRef.current.replaceChildren();
      window.google.accounts.id.initialize({
        client_id: configuredClientId,
        callback: authenticate,
      });
      window.google.accounts.id.renderButton(buttonRef.current, {
        type: "standard",
        theme: "outline",
        size: "large",
        text,
        shape: "rectangular",
        width: Math.min(buttonRef.current.parentElement?.clientWidth || 362, 362),
      });
    };

    let script = document.getElementById(GOOGLE_SCRIPT_ID);
    if (!script) {
      script = document.createElement("script");
      script.id = GOOGLE_SCRIPT_ID;
      script.src = GOOGLE_SCRIPT_URL;
      script.async = true;
      script.defer = true;
      document.head.appendChild(script);
    }

    if (window.google?.accounts?.id) {
      renderButton();
    } else {
      script.addEventListener("load", renderButton);
    }

    return () => {
      cancelled = true;
      script.removeEventListener("load", renderButton);
    };
  }, [configuredClientId, onError, onSuccess, text]);

  if (!configuredClientId) {
    return <p className="google-login-status">{configurationError || "Loading Google sign-in..."}</p>;
  }

  return (
    <div className={`google-login ${isSubmitting ? "submitting" : ""}`}>
      <div ref={buttonRef} aria-label="Continue with Google" />
    </div>
  );
}

export default GoogleLoginButton;
