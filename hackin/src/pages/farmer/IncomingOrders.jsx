import { useState } from "react";
import PageHead from "../../components/PageHead.jsx";
import { farmerOrders } from "../../data/mock.js";

export default function IncomingOrders() {
  const [orders, setOrders] = useState(farmerOrders);
  const [selectedId, setSelectedId] = useState("#MZ-1042");
  const sel = orders.find((o) => o.id === selectedId);

  function decide(status) {
    setOrders(orders.map((o) => (o.id === selectedId ? { ...o, status } : o)));
  }
  const pillClass = (s) => (s === "Pending" ? "pill pill-warn" : "pill");

  return (
    <>
      <PageHead eyebrow="Order management" title="Incoming orders" subtitle="Review purchase requests, confirm available stock, and coordinate dispatch." />
      <section className="panel">
        <h2>Order queue</h2>
        <table className="tbl clickable">
          <thead><tr>{["Order", "Buyer", "Product", "Quantity", "Delivery", "Status"].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id} onClick={() => setSelectedId(o.id)} className={o.id === selectedId ? "selected" : ""}>
                <td><b>{o.id}</b></td><td>{o.buyer}</td><td>{o.product}</td><td>{o.qty} t</td><td>{o.delivery}</td>
                <td><span className={pillClass(o.status)}>{o.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Review request {sel.id}</h2>
        <p className="muted">{sel.qty} t requested · {sel.available} t available · {sel.price} DZD/kg · total {(sel.qty * 1000 * sel.price).toLocaleString("en-US")} DZD</p>
        <label className="field">Message to buyer<input placeholder="Optional collection or delivery note" /></label>
        <div className="row">
          <button className="btn btn-dark" onClick={() => decide("Confirmed")} disabled={sel.status !== "Pending"}>Accept and reserve {sel.qty} t</button>
          <button className="btn btn-outline" onClick={() => decide("Declined")} disabled={sel.status !== "Pending"}>Decline request</button>
        </div>
      </section>
    </>
  );
}
