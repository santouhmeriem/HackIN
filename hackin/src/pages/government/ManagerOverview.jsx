import { useState } from "react";
import { Link } from "react-router-dom";
import { regions, supplyDemand } from "../../data/managerMock.js";

const stats = [
  ["Available stock", "128,400 t", "Across monitored products", "▣"],
  ["Domestic demand", "112,600 t", "Current season estimate", "↗"],
  ["Strategic reserves", "12,000 t", "Excluded from export", "✓"],
  ["Exportable surplus", "3,800 t", "After demand and reserves", "⇄"],
];
const cls = (r) => (r.label === "Shortage" ? "short" : r.label === "Near target" ? "near" : "surplus");

export default function ManagerOverview() {
  const [sel, setSel] = useState(null);
  const region = regions.find((r) => r.name === sel);
  const hot = sel === "South";

  return (
    <>
      <section className="banner">
        <div>
          <p className="eyebrow">GOVERNMENT OPERATIONS / ALGERIA</p>
          <h1>National supply overview</h1>
          <p>Monitor stock, demand and regional coverage across Algeria.</p>
        </div>
        <select className="season-pick" defaultValue="a25"><option value="a25">Autumn 2025</option><option value="a24">Autumn 2024</option></select>
      </section>

      <div className="stats s4">
        {stats.map(([l, v, n, i]) => (
          <div className="panel stat" key={l}><small>{l} <span className="stat-ico">{i}</span></small><strong>{v}</strong><span className="muted">{n}</span></div>
        ))}
      </div>

      <div className="two-col">
        <section className="panel">
          <div className="between"><div><h2>Regional balance</h2><p className="muted">Domestic demand coverage by region</p></div><span className="pill">● 4 regions</span></div>
          <div className="map-row">
            <div className="map-box">
              {/* Placeholder outline: replace with a real Algeria SVG if you have one. */}
              <svg viewBox="0 0 360 200">
                <path d="M70 60 L120 40 L200 34 L260 44 L292 70 L284 104 L338 128 L322 162 L262 176 L196 166 L128 150 L44 132 Z"
                  fill="#dbe8bf" stroke="#9db36a" strokeWidth="1.5" strokeDasharray="4 3" />
                <circle cx="130" cy="62" r="6" fill="#8fa632" /><circle cx="176" cy="58" r="6" fill="#365203" /><circle cx="228" cy="60" r="6" fill="#8fa632" />
                <circle cx="176" cy="118" r="6" fill="#9a5a05" />
              </svg>
            </div>
            <div className="region-list">
              {regions.map((r) => (
                <button key={r.name} className={`region ${cls(r)} ${sel === r.name ? "on" : ""}`} onClick={() => setSel(r.name)}>
                  <b>{r.name}</b><b>{r.pct}%</b><small>{r.label}</small>
                </button>
              ))}
            </div>
          </div>
          <p className="muted tiny">Dashed boundaries are indicative. Select a region to inspect its coverage.</p>
        </section>

        <section className="panel">
          <div className="between"><div><h2>Priority alerts</h2><p className="muted">Signals that need a decision</p></div><span className="pill pill-warn">2 open</span></div>
          <div className={`alert ${hot ? "hot" : "warn"}`}><small>SHORTAGE</small><b>Potato shortfall in South</b><span>360 t below expected demand. Review a transfer from available Centre stock.</span></div>
          <div className="alert ok"><small>SURPLUS</small><b>Onion surplus in Centre</b><span>1,800 t is potentially exportable after domestic demand and reserve checks.</span></div>
          <Link to="/manager/distribution" className="btn btn-outline">Review approvals →</Link>
        </section>
      </div>

      {region ? (
        <section className="panel">
          <div className="between"><h2>{region.name} · {region.pct}% coverage</h2><b className="muted">{region.label}</b></div>
          <p className="muted">{region.text}</p>
          <div className="row">
            <Link to="/manager/distribution" className="btn btn-dark">Review distribution →</Link>
            <button className="btn btn-dark" onClick={() => setSel(null)}>Back to national data</button>
          </div>
        </section>
      ) : (
        <section className="panel">
          <div className="between">
            <div><h2>Supply vs. domestic demand</h2><p className="muted">Selected products by volume · Thousand tonnes</p></div>
            <div className="legend"><span className="pill">● Available stock</span><span className="pill pill-warn">● Domestic demand</span></div>
          </div>
          {supplyDemand.map(([name, stock, demand]) => (
            <div className="bars" key={name}>
              <span>{name}</span>
              <div><i className="bar g" style={{ width: `${(stock / 48) * 100}%` }} /><i className="bar y" style={{ width: `${(demand / 48) * 100}%` }} /></div>
              <b>{stock} / {demand} kt</b>
            </div>
          ))}
        </section>
      )}
    </>
  );
}
