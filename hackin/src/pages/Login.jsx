import { Link } from "react-router-dom";
import Header from "../components/Header.jsx";

export default function Login() {
  function handleSubmit(e) {
    e.preventDefault();
    console.log("Login (not connected yet)");
  }

  return (
    <>
      <Header showLogin={false} />
      <main className="page">
        <h1>Log in to Mizan</h1>
        <p className="subtitle">You’ll be taken to the workspace assigned to your account.</p>
        <form className="box form login" onSubmit={handleSubmit}>
          <label>Email address
            <input name="email" type="email" placeholder="manager@mizan.dz" required />
          </label>
          <label>Password
            <input name="password" type="password" placeholder="••••••••••••" required />
          </label>
          <button type="button" className="link-btn">Forgot password?</button>
          <button type="submit" className="btn btn-gradient btn-block">Log in</button>
          <p className="form-foot">New to Mizan? <Link to="/get-started">Create a farmer or buyer account.</Link></p>
        </form>
      </main>
    </>
  );
}
