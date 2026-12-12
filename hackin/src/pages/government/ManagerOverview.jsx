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
const regionPoints = {
  West: [102.1, 31.6],
  Centre: [142.6, 18.5],
  East: [181.5, 23.3],
  South: [169.5, 191.7],
};

export default function ManagerOverview() {
  const [sel, setSel] = useState(null);
  const [selectedStat, setSelectedStat] = useState(null);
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
          <button
            className={`panel stat stat-card ${selectedStat === l ? "selected" : ""}`}
            type="button"
            key={l}
            aria-pressed={selectedStat === l}
            onClick={() => setSelectedStat(selectedStat === l ? null : l)}
          >
            <small>{l} <span className="stat-ico">{i}</span></small>
            <strong>{v}</strong>
            <span className="muted">{n}</span>
          </button>
        ))}
      </div>

      <div className="two-col">
        <section className="panel">
          <div className="between"><div><h2>Regional balance</h2><p className="muted">Domestic demand coverage by region</p></div><span className="pill">● 4 regions</span></div>
          <div className="map-row">
            <div className="map-box">
              <svg className="algeria-map" viewBox="0 0 254 252" role="img" aria-labelledby="algeria-map-title algeria-map-desc">
                <title id="algeria-map-title">Regional supply coverage across Algeria</title>
                <desc id="algeria-map-desc">Map of Algeria with regional markers for West, Centre, East and South.</desc>
                <path className="algeria-outline" d="M240.5 183.2 L202.9 206.9 L171.2 231.2 L155.8 236.7 L143.7 238 L143.5 230.1 L138.5 228.1 L131.6 224.5 L129 218.7 L92.1 191.6 L55.2 164.6 L14 134.6 L14.2 132.2 L14.2 131.3 L14.1 116.6 L31.8 107.5 L42.7 105.6 L51.7 102.3 L55.9 96.1 L68.7 91.1 L69.1 82 L75.5 80.9 L80.4 76.3 L94.8 74.2 L96.8 69.4 L93.9 66.8 L90.1 53.7 L89.5 46.1 L85.3 38.2 L95.8 31.4 L107.7 29.2 L114.6 24.1 L125.1 20.4 L143.7 18.1 L161.8 17.1 L167.3 19 L177.6 14.1 L189.3 14 L193.8 16.9 L201.3 16.1 L199.1 22.5 L200.8 34.3 L198.2 44.5 L191.5 51.5 L192.4 60.8 L201.4 68.2 L201.5 71.2 L208.2 76.2 L212.9 98.5 L216.4 109.4 L217 115.2 L215.1 125.3 L215.9 130.9 L214.5 137.7 L215.5 145.5 L211.1 150.7 L217.6 159.7 L218 165 L221.9 172 L227 169.7 L235.7 175.5 L240.5 183.2 Z" />
                {regions.map((r) => {
                  const [cx, cy] = regionPoints[r.name];
                  return (
                    <g className={`map-marker ${cls(r)} ${sel === r.name ? "selected" : ""}`} key={r.name}>
                      <title>{`${r.name}: ${r.pct}% coverage, ${r.label}`}</title>
                      <circle className="marker-halo" cx={cx} cy={cy} r="10" />
                      <circle className="marker-ring" cx={cx} cy={cy} r="6" />
                      <circle className="marker-core" cx={cx} cy={cy} r="3" />
                    </g>
                  );
                })}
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
          <p className="muted tiny">Select a region to inspect its coverage. Markers show each region’s current status.</p>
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
