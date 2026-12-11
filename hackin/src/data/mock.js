// Temporary mock data. Replace with API calls when the backend is ready.
export const listings = [
  { id: 1, product: "Potatoes", title: "Spunta potatoes", wilaya: "Blida", available: 24, reserved: 8, harvest: "08 Oct", harvestLong: "08 October", price: 60, deadline: "28 Oct", img: "/potatoes.jpg", farm: "Mitidja Farm", lot: "MZ-2207" },
  { id: 2, product: "Yellow onions", title: "Yellow onions", wilaya: "Blida", available: 16, reserved: 4, harvest: "02 Oct", harvestLong: "02 October", price: 45, deadline: "05 Nov", img: "/onions.jpg", farm: "Mitidja Farm", lot: "MZ-2208" },
  { id: 3, product: "Durum wheat", title: "Durum wheat", wilaya: "Médéa", available: 8, reserved: 0, harvest: "25 Sep", harvestLong: "25 September", price: 90, deadline: "15 Nov", img: "/wheat.jpg", farm: "Mitidja Farm", lot: "MZ-2209" },
];
export const farmerOrders = [
  { id: "#MZ-1042", buyer: "Atlas Foods", product: "Spunta potatoes", qty: 4, delivery: "22 Oct · Algiers", status: "Pending", price: 60, available: 24 },
  { id: "#MZ-1043", buyer: "Tell Produce", product: "Yellow onions", qty: 2, delivery: "24 Oct · Tipaza", status: "Pending", price: 45, available: 16 },
  { id: "#MZ-1038", buyer: "Atlas Foods", product: "Spunta potatoes", qty: 8, delivery: "18 Oct · Algiers", status: "Confirmed", price: 60, available: 24 },
];
export const buyerOrders = [
  { id: "#MZ-1042", product: "Spunta potatoes · Mitidja Farm", qty: "4 t", dest: "Rouiba, Algiers", status: "Pending confirmation" },
  { id: "#MZ-1038", product: "Spunta potatoes · Mitidja Farm", qty: "8 t", dest: "Rouiba, Algiers", status: "In transit" },
];
