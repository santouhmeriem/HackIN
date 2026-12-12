import { Link } from "react-router-dom";
import "./Header.css";

// Logo à gauche + barre à droite (EN / العربية, Log in, et Get started sur la landing).
export default function Header({ landing = false, showLogin = true }) {
  return (
    <header className={landing ? "header header-landing" : "header"}>
      <Link to="/" className="brand">
        {/* adapte le chemin du logo à ton projet */}
        <img className="brand-logo" src="/logo.png" alt="" />
        <span>Mizan</span>
      </Link>

      <nav className="header-bar" aria-label="Main">
        <button type="button">EN / العربية</button>
        {showLogin && <Link to="/login" className="btn">Log in</Link>}
        {landing && <Link to="/get-started" className="btn">Get started ↗</Link>}
      </nav>
    </header>
  );
}