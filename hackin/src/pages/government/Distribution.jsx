import { useState } from "react";
import { Link } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { transfers as mockTransfers } from "../../data/managerMock.js";
import "./approvals.css";

const PENDING = "Pending review";
const APPROVED = "Transfer approved";
const DECLINED = "Transfer declined";

export default function Distribution() {
  // Local copy of the mock data so the buttons can change a status.
  const [items, setItems] = useState(() => mockTransfers.map((t) => ({ ...t })));
  const [selectedId, setSelectedId] = useState(mockTransfers[0].id);
  const [note, setNote] = useState("");

  const pending = items.filter((t) => t.status === PENDING);
  const pendingQty = pending.reduce((sum, t) => sum + t.qty, 0);
  const selected = items.find((t) => t.id === selectedId);

  function decide(status) {
    // TODO (backend): PATCH /distribution-transfers/{id} with { status, decision_note: note }
    setItems((list) => list.map((t) => (t.id === selectedId ? { ...t, status } : t)));
    setNote("");
  }

  function pick(id) {
    setSelectedId(id);
    setNote("");
  }

  return (
    <div className="ap">
      <PageHead
        eyebrow="GOVERNMENT OPERATIONS"
        title="Distribution approvals"
        subtitle="Review recommended stock transfers before approving or declining an allocation."
      />

      <div className="ap-kpis ap-kpis-3">
        <div className="ap-kpi">
          <span>Pending decisions</span>
          <strong>{pending.length}</strong>
          <small>Awaiting manager review</small>
        </div>
        <div className="ap-kpi">
          <span>Proposed transfers</span>
          <strong>{pendingQty} t</strong>
          <small>Across two recommendations</small>
        </div>
        <div className="ap-kpi">
          <span>Highest priority</span>
          <strong>South</strong>
          <small>Potato coverage below target</small>
        </div>
      </div>

      <section className="ap-card">
        <h2>Recommendation queue</h2>
        <div className="ap-table-wrap">
          <table className="ap-table ap-table-transfers">
            <thead>
              <tr>
                <th>ID</th>
                <th>Commodity</th>
                <th>Transfer</th>
                <th>Quantity</th>
                <th>Rationale</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {items.map((t) => (
                <tr
                  key={t.id}
                  tabIndex={0}
                  onClick={() => pick(t.id)}
                  onKeyDown={(e) => e.key === "Enter" && pick(t.id)}
                >
                  <td className="ap-strong">{t.id}</td>
                  <td>{t.commodity}</td>
                  <td>{t.from} → {t.to}</td>
                  <td>{t.qty} t</td>
                  <td>{t.rationale}</td>
                  <td><span className="ap-pill">{t.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {selected && selected.status === PENDING && (
        <section className="ap-card">
          <h2>Review transfer {selected.id}</h2>
          <p className="ap-text">{selected.text}</p>
          <label className="ap-field">
            <span>Decision note</span>
            <textarea
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Add a reason or routing condition"
            />
          </label>
          <div className="ap-actions">
            <button className="ap-btn ap-btn-dark" onClick={() => decide(APPROVED)}>Approve transfer</button>
            <button className="ap-btn ap-btn-outline" onClick={() => decide(DECLINED)}>Decline</button>
          </div>
        </section>
      )}

      {selected && selected.status !== PENDING && (
        <section className="ap-result">
          <h2>{selected.status === APPROVED ? "Transfer approved" : "Transfer declined"}</h2>
          <p>
            {selected.status === APPROVED
              ? `${selected.qty} t of ${selected.commodity.toLowerCase()} allocated to the ${selected.to}.`
              : "This recommendation will not create an allocation."}
          </p>
          <Link to="/manager" className="ap-btn ap-btn-dark">Return to national overview</Link>
        </section>
      )}
    </div>
  );
}
