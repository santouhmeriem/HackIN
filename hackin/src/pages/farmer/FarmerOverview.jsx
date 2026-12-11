import { Link } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { listings } from "../../data/mock.js";

const stats = [
  ["Available stock", "48 t", "Ready to allocate"],
  ["Reserved stock", "12 t", "Allocated to confirmed buyers"],
  ["Active listings", "3", "Across 2 wilayas"],
  ["Orders to review", "2", "Awaiting your response"],
];

export default function FarmerOverview() {
  return (
    <>
      <PageHead eyebrow="Farmer workspace" title="Your farm at a glance" subtitle="Mitidja Farm · Blida · Autumn 2025"
        action={<Link to="/farmer/add-product" className="btn btn-dark">+ Add product</Link>} />
      <div className="stats s4">
        {stats.map(([l, v, n]) => (
          <div className="panel stat" key={l}><small>{l}</small><strong>{v}</strong><span className="muted">{n}</span></div>
        ))}
      </div>
      <section className="panel">
        <h2>Product listings</h2>
        <table className="tbl">
          <thead><tr>{["Product", "Wilaya", "Available", "Reserved", "Harvest", "Price / kg", "Deadline", "Status"].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>
            {listings.map((l) => (
              <tr key={l.id}>
                <td><b>{l.product}</b></td><td>{l.wilaya}</td><td>{l.available} t</td><td>{l.reserved} t</td>
                <td>{l.harvest}</td><td>{l.price} DZD</td><td>{l.deadline}</td><td><span className="pill">Published</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Incoming orders</h2>
        <p className="muted">Atlas Foods requested 4 t of potatoes for delivery to Algiers on 22 October.</p>
        <Link to="/farmer/orders" className="btn btn-outline">Manage orders →</Link>
      </section>
    </>
  );
}
