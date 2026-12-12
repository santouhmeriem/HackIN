import { Link, Navigate, useParams } from "react-router-dom";
import Header from "../components/Header.jsx";
import { WILAYAS } from "../data/wilayas.js";
import "./Pages.css";

export default function Register() {
  const { role } = useParams();
  if (role !== "farmer" && role !== "buyer") return <Navigate to="/get-started" replace />;

  function handleSubmit(e) {
    e.preventDefault();
    const data = { ...Object.fromEntries(new FormData(e.target)), role };
    console.log("Register (not connected yet):", data.email, data.role);
  }

  return (
    <>
      <Header />
      <main className="page">
        <h1>Create your {role} account</h1>
        <form className="box form register" onSubmit={handleSubmit} key={role}>
          <label>Full name
            <input name="full_name" placeholder="e.g. Amel Benali" required />
          </label>
          <label>{role === "farmer" ? "Farm name" : "Business name"}
            <input name="organization_name" required
              placeholder={role === "farmer" ? "Enter your farm name" : "Enter your business name"} />
          </label>
          <label>Wilaya
            <select name="wilaya_code" defaultValue="" required>
              <option value="" disabled>Select your wilaya</option>
              {WILAYAS.map((name, i) => <option key={name} value={i + 1}>{name}</option>)}
            </select>
          </label>
          <label>Email address
            <input name="email" type="email" placeholder="name@example.dz" required />
          </label>
          <label>Password
            <input name="password" type="password" placeholder="••••••••••••" minLength={8} required />
          </label>
          <button type="submit" className="btn-gradient btn-block">Create account →</button>
          <p className="form-foot">Already have an account? <Link to="/login">Log in</Link></p>
        </form>
      </main>
    </>
  );
}