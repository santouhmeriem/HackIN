import { useState } from "react";
import { Link } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { listings } from "../../data/mock.js";
import { WILAYAS } from "../../data/wilayas.js";

export default function Marketplace() {
  const [applied, setApplied] = useState({ q: "", wilaya: "" });
  function apply(e) {
    e.preventDefault();
    const f = new FormData(e.target);
    setApplied({ q: f.get("q").toLowerCase(), wilaya: f.get("wilaya") });
  }
  const shown = listings.filter((l) => l.title.toLowerCase().includes(applied.q) && (!applied.wilaya || l.wilaya === applied.wilaya));

  return (
    <>
      <PageHead eyebrow="Agricultural marketplace" title="Source Algerian produce" subtitle="Browse in-season lots posted by farmers, then request the quantity you need." />
      <form className="panel filters" onSubmit={apply}>
        <label>Search products<input name="q" placeholder="Search by product or variety" /></label>
        <label>Wilaya
          <select name="wilaya" defaultValue=""><option value="">All wilayas</option>{WILAYAS.map((w) => <option key={w}>{w}</option>)}</select>
        </label>
        <label>Category
          <select defaultValue=""><option value="">All categories</option><option>Vegetables</option><option>Cereals</option></select>
        </label>
        <button className="btn btn-dark" type="submit">Apply filters</button>
      </form>
      <div className="stats s3">
        {shown.map((l) => (
          <article className="panel lot" key={l.id}>
            <img src={l.img} alt={l.title} />
            <h3>{l.title}</h3>
            <p className="muted">{l.farm} · {l.wilaya}</p>
            <p className="price">{l.price} DZD/kg</p>
            <span className="pill">{l.available} t available</span>
            <p className="muted">Harvested {l.harvest}</p>
            <Link to={`/buyer/requests/${l.id}`} className="btn btn-outline">View lot →</Link>
          </article>
        ))}
      </div>
    </>
  );
}
