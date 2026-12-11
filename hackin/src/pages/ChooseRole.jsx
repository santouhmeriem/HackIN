import { Link } from "react-router-dom";
import Header from "../components/Header.jsx";

const roles = [
  ["farmer", "Farmer", "List your harvest, reserve stock and manage incoming orders."],
  ["buyer", "Professional buyer", "Source produce by wilaya, request quantities and track deliveries."],
];

export default function ChooseRole() {
  return (
    <>
      <Header />
      <main className="page">
        <h1>How will you use Mizan?</h1>
        <p className="subtitle">Choose a role to get started.</p>
        <div className="role-grid">
          {roles.map(([id, title, text]) => (
            <article key={id} className="box role-card">
              <h2>{title}</h2>
              <p>{text}</p>
              <Link to={`/register/${id}`} className="btn btn-gradient">Continue as {id} →</Link>
            </article>
          ))}
        </div>
        <p className="subtitle note">Government manager? Use your issued account to log in.</p>
        <Link to="/login" className="btn btn-light">Manager log in →</Link>
      </main>
    </>
  );
}
