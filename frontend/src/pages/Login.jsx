import { useCallback, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import GoogleLoginButton from "../components/GoogleLoginButton";
import { apiFetch, GOOGLE_LOGIN_CONFIGURED, readApiError, storeSession } from "../api";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const destination = location.state?.from || "/dashboard";

  const handleGoogleSuccess = useCallback(() => {
    setIsError(false);
    setMessage("Google login successful");
    window.setTimeout(() => navigate(destination, { replace: true }), 300);
  }, [destination, navigate]);

  const handleGoogleError = useCallback((errorMessage) => {
    setIsError(true);
    setMessage(errorMessage);
  }, []);

  const handleLogin = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage("");

    try {
      const response = await apiFetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      if (!response.ok) {
        throw new Error(await readApiError(response, "Login failed. Please try again."));
      }

      const data = await response.json();
      storeSession(data);
      setIsError(false);
      setMessage(data.message);
      window.setTimeout(() => navigate(destination, { replace: true }), 300);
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
        <p className="eyebrow">welcome back</p>
        <h1>Sign in to your workspace.</h1>
        <p className="auth-copy">Continue where your data pipeline left off.</p>
        <form className="auth-form" onSubmit={handleLogin}>
          <label htmlFor="login-email">Email address</label>
          <input id="login-email" type="email" placeholder="you@example.com" value={email} onChange={(event) => setEmail(event.target.value)} required />
          <div className="label-row"><label htmlFor="login-password">Password</label><a href="#forgot-password">Forgot password?</a></div>
          <input id="login-password" type="password" placeholder="Enter your password" value={password} onChange={(event) => setPassword(event.target.value)} required />
          {message && <p className={`form-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
          <button className="button button-primary auth-submit" type="submit" disabled={isSubmitting}>{isSubmitting ? "Signing in…" : "Sign in →"}</button>
        </form>
        {GOOGLE_LOGIN_CONFIGURED && <><div className="auth-divider"><span>or</span></div><GoogleLoginButton onSuccess={handleGoogleSuccess} onError={handleGoogleError} /></>}
        {!GOOGLE_LOGIN_CONFIGURED && <><div className="auth-divider"><span>or</span></div><GoogleLoginButton onSuccess={handleGoogleSuccess} onError={handleGoogleError} /></>}
        <p className="auth-switch">New to MetricFlow? <Link to="/register">Create an account</Link></p>
      </section>
      </main>
    </>
  );
}

export default Login;
