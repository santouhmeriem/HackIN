import { Routes, Route } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import ChooseRole from "./pages/ChooseRole.jsx";
import Register from "./pages/Register.jsx";
import Login from "./pages/Login.jsx";
import PortalLayout from "./components/PortalLayout.jsx";
import FarmerOverview from "./pages/farmer/FarmerOverview.jsx";
import AddProduct from "./pages/farmer/AddProduct.jsx";
import IncomingOrders from "./pages/farmer/IncomingOrders.jsx";
import BuyerOverview from "./pages/buyer/BuyerOverview.jsx";
import Marketplace from "./pages/buyer/Marketplace.jsx";
import PurchaseRequest from "./pages/buyer/PurchaseRequest.jsx";
import OrderTracking from "./pages/buyer/OrderTracking.jsx";
import ManagerPortalLayout from "./pages/government/PortalLayout.jsx";
import ManagerOverview from "./pages/government/ManagerOverview.jsx";
import Distribution from "./pages/government/Distribution.jsx";
import Surplus from "./pages/government/Surplus.jsx";
import Seasons from "./pages/government/Seasons.jsx";
import AiPredictions from "./pages/government/AiPredictions.jsx";
import "./portal.css";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/get-started" element={<ChooseRole />} />
      <Route path="/register/:role" element={<Register />} />
      <Route path="/login" element={<Login />} />

      <Route path="/farmer" element={<PortalLayout role="farmer" />}>
        <Route index element={<FarmerOverview />} />
        <Route path="add-product" element={<AddProduct />} />
        <Route path="orders" element={<IncomingOrders />} />
      </Route>

      <Route path="/buyer" element={<PortalLayout role="buyer" />}>
        <Route index element={<BuyerOverview />} />
        <Route path="marketplace" element={<Marketplace />} />
        <Route path="requests" element={<PurchaseRequest />} />
        <Route path="requests/:id" element={<PurchaseRequest />} />
        <Route path="tracking" element={<OrderTracking />} />
      </Route>

      <Route path="/manager" element={<ManagerPortalLayout role="manager" />}>
        <Route index element={<ManagerOverview />} />
        <Route path="distribution" element={<Distribution />} />
        <Route path="surplus" element={<Surplus />} />
        <Route path="seasons" element={<Seasons />} />
        <Route path="ai-predictions" element={<AiPredictions />} />
      </Route>
    </Routes>
  );
}
