import { NavLink, Outlet, useLocation } from "react-router-dom";
import PortalHeader from "../../components/PortalHeader.jsx";
import "./portal.css";

const NAV = {
  farmer: {
    label: "Farmer portal", account: ["Farmer account", "Mitidja Farm"],
    links: [["/farmer", "Overview", "⌂", true], ["/farmer/add-product", "Add product", "+"], ["/farmer/orders", "Incoming orders", "▤"]],
  },
  buyer: {
    label: "Buyer portal", account: ["Professional buyer", "Atlas Foods"],
    links: [["/buyer", "Overview", "⌂", true], ["/buyer/marketplace", "Marketplace", "▤"], ["/buyer/requests", "Purchase requests", "▤"], ["/buyer/tracking", "Order tracking", "⇄"]],
  },
  manager: {
    label: "Government portal", account: ["Government manager", "National Operations"],
    links: [["/manager", "National overview", "⌂", true], ["/manager/distribution", "Distribution approvals", "⇄"], ["/manager/surplus", "Surplus & export", "▣"], ["/manager/seasons", "Seasons", "▤"], ["/manager/ai-predictions", "AI fire risk", "✦"]],
  },
};

export default function PortalLayout({ role }) {
  const nav = NAV[role];
  const { pathname } = useLocation();
  const current = nav.links.find(([to]) => pathname === to || (to !== `/${role}` && pathname.startsWith(to)));

  return (
    <div className="portal">
      <aside className="side">
        <div className="brand"><span className="brand-logo"><img src="/logo.png" alt="" /></span>Mizan</div>
        <p className="eyebrow">{nav.label}</p>
        <nav className="nav">
          {nav.links.map(([to, label, icon, end]) => (
            <NavLink key={to} to={to} end={end} className={() => (current && current[0] === to ? "active" : "")}>
              <span className="ico">{icon}</span>{label}
            </NavLink>
          ))}
        </nav>
        <div className="account"><small>⌂ {nav.account[0]}</small><strong>{nav.account[1]}</strong></div>
      </aside>
      <div className="main">
        <PortalHeader />
        <div className="content"><Outlet /></div>
      </div>
    </div>
  );
}
