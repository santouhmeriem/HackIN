import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { listings } from "../../data/mock.js";
import { WILAYAS } from "../../data/wilayas.js";

export default function PurchaseRequest() {
  const { id } = useParams();
  const navigate = useNavigate();
  const lot = listings.find((l) => String(l.id) === id) || listings[0];
  const [qty, setQty] = useState(4);
  const total = qty * 1000 * lot.price;

  function handleSubmit(e) {
    e.preventDefault();
    console.log("Purchase request (not connected yet):", { listing: lot.id, qty });
    navigate("/buyer/tracking");
  }
  return (
    <>
      <PageHead eyebrow={`Marketplace / Lot ${lot.lot}`} title={lot.title} subtitle={`${lot.farm} · ${lot.wilaya} · Harvested ${lot.harvestLong} 2025`} />
      <div className="split">
        <section className="panel">
          <img className="hero-img" src={lot.img} alt={lot.title} />
          <p className="price big">{lot.price} DZD / kg</p>
          <span className="pill">{lot.available} t available</span>
          <h2>Lot information</h2>
          <p className="muted">Graded produce supplied in 25 kg sacks. Requests close on {lot.deadline} 2025.</p>
        </section>
        <form className="panel fform" onSubmit={handleSubmit}>
          <h2>Request a quantity</h2>
          <p className="muted">The farmer must confirm before stock is reserved.</p>
          <div className="grid2">
            <label>Requested quantity (t)<input type="number" min="0.1" step="0.1" max={lot.available} value={qty} onChange={(e) => setQty(Number(e.target.value))} required /></label>
            <label>Preferred delivery<input type="date" required /></label>
          </div>
          <label>Delivery wilaya
            <select defaultValue="16">{WILAYAS.map((w, i) => <option key={w} value={i + 1}>{w}</option>)}</select>
          </label>
          <label>Delivery address<input placeholder="Warehouse 4, Rouiba industrial zone" required /></label>
          <label>Estimated total<input readOnly value={`${total.toLocaleString("en-US")} DZD`} /></label>
          <div className="row"><button className="btn btn-dark" type="submit">Send purchase request →</button></div>
        </form>
      </div>
      <button className="btn btn-dark back" onClick={() => navigate(-1)}>← Go back</button>
    </>
  );
}
