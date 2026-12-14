import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest } from "../api.js";

export default function Login({ onAuthChange }) {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const fillDemoUser = () => {
    setEmail("user@shop.com");
    setPassword("User@123");
    setError("");
  };

  const fillDemoAdmin = () => {
    setEmail("admin@shop.com");
    setPassword("Admin@123");
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await apiRequest("/login", {
        method: "POST",
        body: { email, password },
      });
      localStorage.setItem("token", data.access_token);
      localStorage.setItem("is_admin", String(data.is_admin));
      if (onAuthChange) onAuthChange();
      navigate(data.is_admin ? "/admin/dashboard" : "/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="card">
      <h2>Login</h2>
      <div className="demo-buttons">
        <button type="button" className="btn btn-secondary" onClick={fillDemoUser}>
          Use demo user
        </button>
        <button type="button" className="btn btn-secondary" onClick={fillDemoAdmin}>
          Use demo admin
        </button>
      </div>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="login-email">Email</label>
          <input
            id="login-email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="login-password">Password</label>
          <input
            id="login-password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>
        {error && <div className="error">{error}</div>}
        <button type="submit" className="btn">
          Login
        </button>
      </form>
      <p>
        Don&apos;t have an account? <Link to="/register">Register</Link>
      </p>
    </div>
  );
}
