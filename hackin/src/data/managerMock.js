// Temporary mock data for the manager screens.
export const regions = [
  { name: "Centre", pct: 109, label: "Surplus", text: "Monitor available stocks before transferring or releasing lots." },
  { name: "East", pct: 97, label: "Near target", text: "Review the proposed 120 t wheat transfer from the West." },
  { name: "West", pct: 105, label: "Surplus", text: "Check reserve coverage before dispatching wheat to the East." },
  { name: "South", pct: 82, label: "Shortage", text: "Projected potato gap: 360 t. Review the proposed transfer from the Centre." },
];
export const supplyDemand = [["Potatoes", 48, 46], ["Onions", 33, 25], ["Durum wheat", 41, 40]];
export const transfers = [
  { id: "#D-024", commodity: "Potatoes", from: "Centre", to: "South", qty: 360, rationale: "Close forecast gap", status: "Pending review",
    text: "Moving 360 t of potatoes to the South covers the projected gap while keeping Centre stock above its reserve threshold." },
  { id: "#D-025", commodity: "Durum wheat", from: "West", to: "East", qty: 120, rationale: "Protect regional buffer", status: "Pending review",
    text: "Moving 120 t of durum wheat to the East protects its regional buffer while West stays above reserve." },
];
export const exportLots = [
  { name: "Yellow onions", qty: 1800, region: "Centre", status: "Pending review" },
  { name: "Dates", qty: 1200, region: "South", status: "Pending review" },
  { name: "Olives", qty: 800, region: "East", status: "Pending review" },
];
export const nationalSeasons = [
  ["Autumn 2025", "156,800 t", "128,400 t", "112,600 t", "68,500 t", "34,200 t"],
  ["Autumn 2024", "147,200 t", "121,100 t", "110,800 t", "65,300 t", "31,900 t"],
];
export const regionCoverage = [["Centre", 104, 109], ["East", 95, 97], ["West", 101, 105], ["South", 85, 82]];
