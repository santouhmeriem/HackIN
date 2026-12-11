import { Link } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";

export default function BuyerOverview() {
  return (
    <>
      <PageHead eyebrow="Buyer workspace" title="Welcome back, Atlas Foods" subtitle="Manage procurement, monitor purchase requests and stay on top of deliveries."
        action={<Link to="/buyer/marketplace" className="btn btn-dark">Browse marketplace →</Link>} />
      <div className="stats s3">
        <div className="panel stat"><small>Open requests</small><strong>1</strong><span className="muted">Awaiting farmer confirmation</span></div>
        <div className="panel stat"><small>Active deliveries</small><strong>1</strong><span className="muted">Next delivery: 18 Oct</span></div>
        <div className="panel stat"><small>Season</small><strong>Autumn 2025</strong><span className="muted">01 Sep – 30 Nov</span></div>
      </div>
      <section className="panel">
        <h2>Procurement activity</h2>
        <div className="activity"><b>In transit · #MZ-1038</b><span className="muted">8 t of Spunta potatoes · Rouiba, Algiers · Expected 18 Oct</span></div>
        <div className="activity"><b>Awaiting confirmation · #MZ-1042</b><span className="muted">4 t of Spunta potatoes · Requested delivery 22 Oct</span></div>
        <Link to="/buyer/tracking" className="btn btn-dark">Track orders →</Link>
      </section>
    </>
  );
}
