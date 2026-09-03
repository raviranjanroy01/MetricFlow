import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import { API_BASE_URL } from "../utils/authFetch";

function Register() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleRegister = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage("");

    try {
      const response = await fetch(`${API_BASE_URL}/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      setIsError(!response.ok);
      setMessage(data.message || "Could not create your account. Please try again.");
      if (response.ok) {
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
        <p className="eyebrow">get started</p>
        <h1>Create your workspace.</h1>
        <p className="auth-copy">Set up your local-first data pipeline in a few seconds.</p>
        <form className="auth-form" onSubmit={handleRegister}>
          <label htmlFor="register-email">Email address</label>
          <input id="register-email" type="email" placeholder="you@example.com" value={email} onChange={(event) => setEmail(event.target.value)} required />
          <label htmlFor="register-password">Password</label>
          <input id="register-password" type="password" placeholder="Create a password" minLength="8" value={password} onChange={(event) => setPassword(event.target.value)} required />
          {message && <p className={`form-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
          <button className="button button-primary auth-submit" type="submit" disabled={isSubmitting}>{isSubmitting ? "Creating account…" : "Create account →"}</button>
        </form>
        <button className="button" type="button" onClick={() => window.location.assign(`${API_BASE_URL}/auth/google/login`)}>Continue with Google</button>
        <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
      </section>
      </main>
    </>
  );
}

export default Register;
