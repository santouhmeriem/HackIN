import { useState } from "react";
import { Link } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { exportLots as mockLots } from "../../data/managerMock.js";
import "./approvals.css";

const PENDING = "Pending review";
const APPROVED = "Export approved";
const HOLD = "Export on hold";

const stats = [
  ["Available stock", "128,400 t", "National stock"],
  ["Domestic demand", "112,600 t", "Allocated first"],
  ["Strategic reserves", "12,000 t", "Protected stock"],
  ["Potential export", "3,800 t", "Requires approval"],
];

const fmt = (n) => n.toLocaleString("en-US");

export default function Surplus() {
  const [lots, setLots] = useState(() => mockLots.map((l) => ({ ...l })));
  const [selectedName, setSelectedName] = useState(mockLots[0].name);

  const selected = lots.find((l) => l.name === selectedName);

  function decide(status) {
    // TODO (backend): POST /export-decisions with { product, quantity, decision }
    setLots((list) => list.map((l) => (l.name === selectedName ? { ...l, status } : l)));
  }

  return (
    <div className="ap">
      <PageHead
        eyebrow="GOVERNMENT OPERATIONS"
        title="Surplus & export"
        subtitle="Review potential exports only after domestic demand and strategic reserves are covered."
      />

      <div className="ap-kpis ap-kpis-4">
        {stats.map(([label, value, note]) => (
          <div className="ap-kpi" key={label}>
            <span>{label}</span>
            <strong>{value}</strong>
            <small>{note}</small>
          </div>
        ))}
      </div>

      <section className="ap-card">
        <h2>Potentially exportable products</h2>
        <div className="ap-table-wrap">
          <table className="ap-table ap-table-exports">
            <thead>
              <tr>
                <th>Commodity</th>
                <th>Potential quantity</th>
                <th>Review region</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {lots.map((l) => (
                <tr
                  key={l.name}
                  tabIndex={0}
                  onClick={() => setSelectedName(l.name)}
                  onKeyDown={(e) => e.key === "Enter" && setSelectedName(l.name)}
                >
                  <td className="ap-strong">{l.name}</td>
                  <td>{fmt(l.qty)} t</td>
                  <td>{l.region}</td>
                  <td><span className="ap-pill">{l.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {selected && selected.status === PENDING && (
        <section className="ap-card">
          <h2>Export decision</h2>
          <p className="ap-subtitle">Review {selected.name.toLowerCase()} · {fmt(selected.qty)} t</p>
          <p className="ap-text">
            Domestic allocation and reserve checks complete. Confirm the quantity before releasing it for export planning.
          </p>
          <div className="ap-actions">
            <button className="ap-btn ap-btn-dark" onClick={() => decide(APPROVED)}>Approve for export</button>
            <button className="ap-btn ap-btn-outline" onClick={() => decide(HOLD)}>Hold for review</button>
          </div>
        </section>
      )}

      {selected && selected.status !== PENDING && (
        <section className="ap-result">
          <h2>{selected.status === APPROVED ? "Export approved" : "Export on hold"}</h2>
          <p>
            {selected.status === APPROVED
              ? `${fmt(selected.qty)} t of ${selected.name.toLowerCase()} is cleared for export planning.`
              : "The lot stays in domestic inventory until a new decision."}
          </p>
          <Link to="/manager" className="ap-btn ap-btn-dark">Return to national overview</Link>
        </section>
      )}
    </div>
  );
}
