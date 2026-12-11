import { Link } from "react-router-dom";
import Header from "../components/Header.jsx";
import "./Landing.css";

const cards = [
  ["01", "For farmers", "List your harvest, reserve stock and manage incoming orders."],
  ["02", "For professional buyers", "Source produce by wilaya, request quantities and track deliveries."],
  ["03", "For public managers", "Spot regional gaps, coordinate distribution and protect reserves."],
];

export default function Landing() {
  return (
    <div className="landing">
      <Header landing />
      <main>
        <section className="hero">
          <p className="pill">ALGERIA’S AGRICULTURAL NETWORK</p>
          <h1>Better balance.<br />From farm to market.</h1>
          <p className="lead">
            Mizan connects Algeria’s farmers, professional buyers and public managers
            to bring supply and demand into balance.
          </p>
          <div className="hero-actions">
            <Link to="/get-started" className="btn btn-yellow">Get started ↗</Link>
            <Link to="/login" className="btn btn-outline">Log in →</Link>
          </div>
        </section>
        <section className="perspectives">
          <h2>One platform, three perspectives.</h2>
          <div className="perspective-grid">
            {cards.map(([num, title, text]) => (
              <article key={num} className="perspective">
                <span>{num}</span>
                <h3>{title}</h3>
                <p>{text}</p>
              </article>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
