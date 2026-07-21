import { Link, useNavigate } from "react-router-dom";
import { useState } from "react";

function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [user] = useState(() => {
    try {
      return JSON.parse(window.localStorage.getItem("metricflowUser"));
    } catch {
      return null;
    }
  });
  const navigate = useNavigate();

  const closeMenu = () => setMenuOpen(false);
  const handleLogout = () => {
    window.localStorage.removeItem("metricflowUser");
    window.localStorage.removeItem("metricflowToken");
    navigate("/");
  };

  return (
    <nav className="site-nav shared-navbar">
      <div className="wrap nav-content">
        <Link className="brand" to="/" onClick={closeMenu}><span className="brand-dot" />MetricFlow</Link>
        <button className="nav-menu-toggle" type="button" onClick={() => setMenuOpen(!menuOpen)} aria-expanded={menuOpen} aria-controls="main-navigation">Menu</button>
        <div className={`nav-links ${menuOpen ? "open" : ""}`} id="main-navigation">
          <Link to="/" onClick={closeMenu}>Home</Link>
          <Link to="/dashboard" onClick={closeMenu}>Dashboard</Link>
          <Link to="/reports" onClick={closeMenu}>Reports</Link>
          <Link to="/upload" onClick={closeMenu}>Upload</Link>
          <Link to="/about" onClick={closeMenu}>About</Link>
        </div>
        <div className="nav-actions">
          {user ? <><Link className="profile-nav-link" to="/profile" title="Open profile" aria-label="Open profile"><span>{user.email?.charAt(0).toUpperCase() || "M"}</span><b>Profile</b></Link><button className="button logout-button" type="button" onClick={handleLogout}>Log out</button></> : <><Link className="button" to="/login">Log in</Link><Link className="button button-primary" to="/register">Get started</Link></>}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
