import PageHead from "../../components/PageHead.jsx";
import { buyerOrders } from "../../data/mock.js";

const steps = [["01", "Requested", "14 Oct"], ["02", "Confirmed", "15 Oct"], ["03", "In transit", "17 Oct · Current"], ["04", "Delivered", "Expected 18 Oct"]];

export default function OrderTracking() {
  return (
    <>
      <PageHead eyebrow="Buyer orders" title="Track your orders" subtitle="Follow requests from confirmation to delivery." />
      <section className="panel">
        <h2>Recent orders</h2>
        <table className="tbl">
          <thead><tr>{["Order", "Product / supplier", "Quantity", "Destination", "Status"].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>
            {buyerOrders.map((o) => (
              <tr key={o.id}><td><b>{o.id}</b></td><td>{o.product}</td><td>{o.qty}</td><td>{o.dest}</td>
                <td><span className={o.status === "In transit" ? "pill" : "pill pill-warn"}>{o.status}</span></td></tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Shipment #MZ-1038</h2>
        <p className="muted">Expected 18 Oct 2025 · Warehouse 4, Rouiba industrial zone</p>
        <div className="timeline">
          {steps.map(([n, t, d]) => (<div key={n}><b>{n} {t}</b><span className="muted">{d}</span></div>))}
        </div>
      </section>
    </>
  );
}
