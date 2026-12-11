import { Link } from "react-router-dom";

export default function Header({ showLogin = true, landing = false }) {
  return (
    <header className="header">
      <Link to="/" className="brand">
        <span className="brand-logo"><img src="/logo.png" alt="" /></span>
        Mizan
      </Link>
      <nav className="header-actions">
        <button type="button" className="btn btn-outline">EN / العربية</button>
        {showLogin && (
          <Link to="/login" className={landing ? "btn btn-outline" : "btn btn-dark"}>Log in</Link>
        )}
        {landing && <Link to="/get-started" className="btn btn-dark">Get started ↗</Link>}
      </nav>
    </header>
  );
}
