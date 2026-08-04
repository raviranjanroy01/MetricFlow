import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import { API_BASE_URL } from "../utils/authFetch";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  useEffect(() => {
    const googleToken = searchParams.get("google_token");
    if (googleToken) {
      const completeGoogleLogin = async () => {
        window.localStorage.setItem("metricflowToken", googleToken);
        const response = await fetch(`${API_BASE_URL}/me`, {
          headers: { Authorization: `Bearer ${googleToken}` },
        });
        if (!response.ok) throw new Error("Google sign-in could not be completed.");
        window.localStorage.setItem("metricflowUser", JSON.stringify(await response.json()));
        navigate("/dashboard", { replace: true });
      };
      completeGoogleLogin().catch(() => {
        window.localStorage.removeItem("metricflowToken");
        setIsError(true);
        setMessage("Google sign-in could not be completed.");
      });
    }
  }, [navigate, searchParams]);

  const handleLogin = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage("");

    try {
      const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();

      const failed = 
      !response.ok ||
      data.message === "User not found" ||
      data.message ==="wrong password" ||
      !data.access_token;

      setIsError(failed);
      setMessage(data.message || "Login failed. Please try again.");
      if (!failed) {
        window.localStorage.setItem("metricflowUser", JSON.stringify(data.user));
        window.localStorage.setItem("metricflowToken", data.access_token);
        window.setTimeout(() => navigate("/dashboard"), 500);
      }
    } catch {
      setIsError(true);
      setMessage("Could not connect to the server. Please try again.");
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
          <div className="label-row"><label htmlFor="login-password">Password</label><span>Local accounts have no email reset.</span></div>
          <input id="login-password" type="password" placeholder="Enter your password" value={password} onChange={(event) => setPassword(event.target.value)} required />
          {message && <p className={`form-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
          <button className="button button-primary auth-submit" type="submit" disabled={isSubmitting}>{isSubmitting ? "Signing in…" : "Sign in →"}</button>
        </form>
        <button className="button" type="button" onClick={() => window.location.assign(`${API_BASE_URL}/auth/google/login`)}>Continue with Google</button>
        <p className="auth-switch">New to MetricFlow? <Link to="/register">Create an account</Link></p>
      </section>
      </main>
    </>
  );
}

export default Login;
