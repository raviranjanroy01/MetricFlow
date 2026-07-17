import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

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
      const response = await fetch("http://127.0.0.1:8000/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      setIsError(!response.ok);
      setMessage(data.message || "Could not create your account. Please try again.");
      if (response.ok) {
        window.localStorage.setItem("metricflowUser", JSON.stringify({ email }));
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
    <main className="auth-page">
      <Link className="brand auth-brand" to="/"><span className="brand-dot" />MetricFlow</Link>
      <section className="auth-card">
        <p className="eyebrow">get started</p>
        <h1>Create your workspace.</h1>
        <p className="auth-copy">Set up your local-first data pipeline in a few seconds.</p>
        <form className="auth-form" onSubmit={handleRegister}>
          <label htmlFor="register-email">Email address</label>
          <input id="register-email" type="email" placeholder="you@example.com" value={email} onChange={(event) => setEmail(event.target.value)} required />
          <label htmlFor="register-password">Password</label>
          <input id="register-password" type="password" placeholder="Create a password" minLength="6" value={password} onChange={(event) => setPassword(event.target.value)} required />
          {message && <p className={`form-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
          <button className="button button-primary auth-submit" type="submit" disabled={isSubmitting}>{isSubmitting ? "Creating account…" : "Create account →"}</button>
        </form>
        <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
      </section>
    </main>
  );
}

export default Register;
