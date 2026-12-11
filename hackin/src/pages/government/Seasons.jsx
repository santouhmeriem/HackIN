import { useState } from "react";
import PageHead from "../../components/PageHead.jsx";
import { nationalSeasons, regionCoverage } from "../../data/managerMock.js";

export default function Seasons() {
  const [region, setRegion] = useState("");
  const rows = regionCoverage.filter(([r]) => !region || r === region);

  function handleSubmit(e) {
    e.preventDefault();
    console.log("Create season (not connected yet):", Object.fromEntries(new FormData(e.target)));
    e.target.reset();
  }

  return (
    <>
      <PageHead eyebrow="Government operations" title="Seasons" subtitle="Set custom season dates and compare national and regional outcomes over time." />
      <div className="two-col even">
        <section className="panel fform">
          <h2>Autumn 2025</h2>
          <p className="muted">01 Sep – 30 Nov 2025</p>
          <span className="pill">Active season</span>
          <label>Reporting region
            <select value={region} onChange={(e) => setRegion(e.target.value)}>
              <option value="">All regions</option>{regionCoverage.map(([r]) => <option key={r}>{r}</option>)}
            </select>
          </label>
        </section>
        <form className="panel fform" onSubmit={handleSubmit}>
          <h2>Create a season</h2>
          <label>Season name<input name="name" placeholder="e.g. Winter 2025–26" required /></label>
          <div className="grid2">
            <label>Start date<input name="start_date" type="date" required /></label>
            <label>End date<input name="end_date" type="date" required /></label>
          </div>
          <div className="row"><button className="btn btn-dark" type="submit">Create season</button></div>
        </form>
      </div>
      <section className="panel">
        <h2>Historical comparison · national</h2>
        <table className="tbl">
          <thead><tr>{["Season", "Production", "Stock", "Demand", "Sales", "Distributed"].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>{nationalSeasons.map((r) => <tr key={r[0]}>{r.map((c, i) => <td key={i}>{i === 0 ? <b>{c}</b> : c}</td>)}</tr>)}</tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Historical comparison · regional coverage</h2>
        <p className="muted">Share of expected demand covered by deployable stock</p>
        <table className="tbl">
          <thead><tr>{["Region", "Autumn 2024", "Autumn 2025", "Change"].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>
            {rows.map(([r, a, b]) => (
              <tr key={r} className={b < 90 ? "warn-row" : ""}>
                <td>{r}</td><td>{a}%</td><td>{b}%</td><td>{b - a > 0 ? "+" : "−"}{Math.abs(b - a)} pp</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
