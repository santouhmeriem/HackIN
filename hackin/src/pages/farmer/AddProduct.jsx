import { useNavigate } from "react-router-dom";
import PageHead from "../../components/PageHead.jsx";
import { WILAYAS } from "../../data/wilayas.js";

export default function AddProduct() {
  const navigate = useNavigate();
  function handleSubmit(e) {
    e.preventDefault();
    console.log("Publish listing (not connected yet):", Object.fromEntries(new FormData(e.target)));
    navigate("/farmer");
  }
  return (
    <>
      <PageHead eyebrow="Product listings" title="Add a product" subtitle="Publish available stock for professional buyers to find and request." />
      <form className="panel fform add-product-form" onSubmit={handleSubmit}>
        <h2>Product and harvest</h2>
        <div className="grid2">
          <label>Product name<input name="product" placeholder="e.g. Spunta potatoes" required /></label>
          <label>Category
            <select name="category" defaultValue="" required>
              <option value="" disabled>Select category</option>
              <option>Vegetables</option><option>Cereals</option><option>Fruits</option><option>Dates</option>
            </select>
          </label>
          <label>Harvest date<input name="harvest_date" type="date" required /></label>
          <label>Wilaya
            <select name="wilaya" defaultValue="" required>
              <option value="" disabled>Select wilaya</option>
              {WILAYAS.map((w, i) => <option key={w} value={i + 1}>{w}</option>)}
            </select>
          </label>
        </div>
        <h2>Stock and terms</h2>
        <div className="grid2">
          <label>Available quantity (t)<input name="quantity" type="number" step="0.01" min="0" placeholder="0.00" required /></label>
          <span />
          <label>Price (DZD / kg)<input name="price" type="number" step="0.01" min="0" placeholder="0.00" required /></label>
          <label>Order deadline<input name="deadline" type="date" required /></label>
        </div>
        <label>Product notes<input name="notes" placeholder="Grade, packaging or collection requirements" /></label>
        <div className="row">
          <button className="btn btn-dark" type="submit">Publish listing →</button>
          <button className="btn btn-outline" type="button" onClick={() => navigate("/farmer")}>Cancel</button>
        </div>
      </form>
    </>
  );
}
