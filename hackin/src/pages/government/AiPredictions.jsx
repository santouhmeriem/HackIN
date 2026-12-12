import { useState } from "react";
import PageHead from "../../components/PageHead.jsx";
import { WILAYAS } from "../../data/wilayas.js";
import "./aiPredictions.css";

const API_URL = import.meta.env.VITE_AI_API_URL || "http://127.0.0.1:8000/predict";

const initialForm = {
  wilaya: "Béjaïa",
  month: String(new Date().getMonth() + 1),
  population: "",
  temp_max_c: "",
  humidity_pct: "",
  wind_max_ms: "",
  rain_mm: "",
};

const fields = [
  { name: "population", label: "Population at risk", unit: "people", min: 1, step: 1 },
  { name: "temp_max_c", label: "Maximum temperature", unit: "°C", min: -60, max: 60, step: 0.1 },
  { name: "humidity_pct", label: "Humidity", unit: "%", min: 0, max: 100, step: 0.1 },
  { name: "wind_max_ms", label: "Maximum wind speed", unit: "m/s", min: 0, max: 150, step: 0.1 },
  { name: "rain_mm", label: "Rainfall", unit: "mm", min: 0, max: 2000, step: 0.1 },
];

function getErrorMessage(body, status) {
  if (typeof body?.detail === "string") return body.detail;
  if (Array.isArray(body?.detail)) {
    return body.detail.map((issue) => issue.msg).filter(Boolean).join(" ");
  }
  return `Prediction request failed (HTTP ${status}).`;
}

function formatCropImpact(tonnes) {
  const value = Number(tonnes);
  if (!Number.isFinite(value)) return "—";
  if (value > 0 && value < 0.1) {
    return `${new Intl.NumberFormat("en", { maximumFractionDigits: 1 }).format(value * 1000)} kg`;
  }
  return `${new Intl.NumberFormat("en", { maximumFractionDigits: 3 }).format(value)} t`;
}

export default function AiPredictions() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function submitPrediction(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    const body = {
      wilaya: form.wilaya,
      code: WILAYAS.indexOf(form.wilaya) + 1,
      month: Number(form.month),
      population: Number(form.population),
      temp_max_c: Number(form.temp_max_c),
      humidity_pct: Number(form.humidity_pct),
      wind_max_ms: Number(form.wind_max_ms),
      rain_mm: Number(form.rain_mm),
    };

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify([body]),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(getErrorMessage(payload, response.status));
      if (!Array.isArray(payload) || !payload[0]) {
        throw new Error("The AI service returned an unexpected response.");
      }
      setResult(payload[0]);
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? `Could not connect to the AI service at ${API_URL}. Start the FastAPI service and check its URL.`
          : requestError.message,
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="ai-predictions">
      <PageHead
        eyebrow="GOVERNMENT OPERATIONS / AI"
        title="Wildfire risk & crop impact"
        subtitle="Estimate fire risk and potential staple-crop impact for a wilaya using the AI prediction service."
      />

      <section className="panel ai-notice" role="note">
        <strong>Decision-support estimate</strong>
        <p>Enter current or forecast weather values. Results depend on the supplied data and model assumptions; they are not an official warning or confirmed food-loss assessment.</p>
      </section>

      <div className="ai-layout">
        <form className="panel fform ai-form" onSubmit={submitPrediction}>
          <h2>Prediction inputs</h2>
          <label>
            Wilaya
            <select name="wilaya" value={form.wilaya} onChange={updateField} required>
              {WILAYAS.map((wilaya) => <option key={wilaya} value={wilaya}>{wilaya}</option>)}
            </select>
          </label>
          <label>
            Month
            <select name="month" value={form.month} onChange={updateField} required>
              {Array.from({ length: 12 }, (_, index) => (
                <option key={index + 1} value={index + 1}>
                  {new Intl.DateTimeFormat("en", { month: "long" }).format(new Date(2024, index, 1))}
                </option>
              ))}
            </select>
          </label>
          <div className="ai-fields">
            {fields.map((field) => (
              <label key={field.name}>
                {field.label} <span>({field.unit})</span>
                <input
                  type="number"
                  name={field.name}
                  value={form[field.name]}
                  onChange={updateField}
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  required
                />
              </label>
            ))}
          </div>
          <button className="btn btn-dark ai-submit" type="submit" disabled={loading}>
            {loading ? "Running prediction…" : "Run AI prediction"}
          </button>
        </form>

        <section className="panel ai-results" aria-live="polite">
          <div className="between">
            <div>
              <h2>Prediction results</h2>
              <p className="muted">Results from the connected wildfire models</p>
            </div>
            {result && <span className="pill">{result.wilaya}</span>}
          </div>

          {error && <p className="ai-error" role="alert">{error}</p>}
          {!result && !error && (
            <div className="ai-empty">
              <span aria-hidden="true">✦</span>
              <p>Complete the inputs and run a prediction to see estimated risk and crop impact.</p>
            </div>
          )}
          {result && (
            <>
              <div className="ai-metrics">
                <article>
                  <span>Fire probability</span>
                  <strong>{(result.fire_probability * 100).toFixed(1)}%</strong>
                </article>
                <article>
                  <span>Estimated duration if fire occurs</span>
                  <strong>{result.days_if_fire} days</strong>
                </article>
              </div>
              <h3>Estimated crop impact</h3>
              <div className="ai-crops">
                {[
                  ["Wheat", result.wheat_tonnes],
                  ["Potatoes", result.potatoes_tonnes],
                  ["Pulses", result.pulses_tonnes],
                ].map(([crop, tonnes]) => (
                  <div key={crop}><span>{crop}</span><strong>{formatCropImpact(tonnes)}</strong></div>
                ))}
              </div>
              <p className="muted ai-footnote">Impact estimates use fixed model assumptions and should be independently reviewed.</p>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
