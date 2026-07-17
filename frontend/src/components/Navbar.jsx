import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="fixed top-0 left-0 w-full z-50 backdrop-blur-lg bg-slate-950/70 border-b border-slate-800">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">

        {/* Logo */}
        <Link
          to="/"
          className="text-2xl font-bold bg-gradient-to-r from-blue-500 to-purple-500 bg-clip-text text-transparent"
        >
          MetricFlow
        </Link>

        {/* Center Links */}
        <div className="hidden md:flex items-center gap-8 text-slate-300">
          <Link to="/" className="hover:text-white transition">
            Home
          </Link>

          <Link to="/dashboard" className="hover:text-white transition">
            Dashboard
          </Link>

          <Link to="/upload" className="hover:text-white transition">
            Upload
          </Link>

          <Link to="/reports" className="hover:text-white transition">
            Reports
          </Link>
        </div>

        {/* Right Buttons */}
        <div className="flex items-center gap-4">
          <Link
            to="/login"
            className="text-slate-300 hover:text-white transition"
          >
            Login
          </Link>

          <Link
            to="/upload"
            className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 transition text-white font-medium"
          >
            Get Started
          </Link>
        </div>

      </div>
    </nav>
  );
}

export default Navbar;