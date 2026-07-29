import { useCallback, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import GoogleLoginButton from "../components/GoogleLoginButton";
import { apiFetch, GOOGLE_LOGIN_CONFIGURED, readApiError, storeSession } from "../api";

function Register() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleGoogleSuccess = useCallback(() => {
    setIsError(false);
    setMessage("Google signup successful");
    window.setTimeout(() => navigate("/dashboard", { replace: true }), 300);
  }, [navigate]);

  const handleGoogleError = useCallback((errorMessage) => {
    setIsError(true);
    setMessage(errorMessage);
  }, []);

  const handleRegister = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage("");

    try {
      const response = await apiFetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      if (!response.ok) {
        throw new Error(await readApiError(response, "Could not create your account."));
      }

      const data = await response.json();
      storeSession(data);
      setIsError(false);
      setMessage(data.message);
      window.setTimeout(() => navigate("/dashboard", { replace: true }), 300);
    } catch (error) {
      setIsError(true);
      setMessage(error.message || "Could not connect to the server. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <>
      <Navbar />
      <main className="auth-page">
      <section className="auth-card">
        <p className="eyebrow">get started</p>
        <h1>Create your workspace.</h1>
        <p className="auth-copy">Set up your local-first data pipeline in a few seconds.</p>
        <form className="auth-form" onSubmit={handleRegister}>
          <label htmlFor="register-email">Email address</label>
          <input id="register-email" type="email" placeholder="you@example.com" value={email} onChange={(event) => setEmail(event.target.value)} required />
          <label htmlFor="register-password">Password</label>
          <input id="register-password" type="password" placeholder="Create a password" minLength="8" maxLength="72" value={password} onChange={(event) => setPassword(event.target.value)} required />
          {message && <p className={`form-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
          <button className="button button-primary auth-submit" type="submit" disabled={isSubmitting}>{isSubmitting ? "Creating account…" : "Create account →"}</button>
        </form>
        {GOOGLE_LOGIN_CONFIGURED && <><div className="auth-divider"><span>or</span></div><GoogleLoginButton text="signup_with" onSuccess={handleGoogleSuccess} onError={handleGoogleError} /></>}
        {!GOOGLE_LOGIN_CONFIGURED && <><div className="auth-divider"><span>or</span></div><GoogleLoginButton text="signup_with" onSuccess={handleGoogleSuccess} onError={handleGoogleError} /></>}
        <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
      </section>
      </main>
    </>
  );
}

export default Register;
