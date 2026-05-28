import './App.css';
import { useState } from "react";
import {circuits, flags} from "./data/circuits.ts"
import PredictionResults from "./components/PredictionResults.tsx";
import CircuitSelect from "./components/CircuitSelect.tsx";

type Prediction = {
  Abbreviation: string;
  predicted_finish: number;
};

const circuitOptions = Object.entries(circuits).map(([name, city]) => ({
  value: city,
  label: name,
}));

function App() {
  const [selectedCircuit, setSelectedCircuit] = useState("");
  const [selectedGrandPrix, setSelectedGrandPrix] = useState("");
  const [circuitSearch, setCircuitSearch] = useState("");
  const [isCircuitMenuOpen, setIsCircuitMenuOpen] = useState(false);
  const [results, setResults] = useState<Prediction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handlePredict = async () => {
    const apiCircuit = selectedCircuit;

    if (!selectedCircuit || !apiCircuit) {
      alert("Select correct Grand Prix");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResults([]);

      const response = await fetch(
        `http://127.0.0.1:8000/predict/${encodeURIComponent(apiCircuit)}`
      );

      if (!response.ok) {
        throw new Error("Prediction request failed");
      }

      const data = (await response.json()) as Prediction[];
      setResults(data);
    } catch {
      setError("Could not load prediction results.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <section id="center">
        <h1 className="site-title">
          F1 2025<br />
          Race Prediction
        </h1>

        <p className="comment">Predict the Top 5 drivers from a 2025 F1 race</p>
        <p className="select_gp">Select Grand Prix</p>

        <CircuitSelect
          circuitOptions={circuitOptions}
          selectedCircuit={selectedCircuit}
          selectedGrandPrix={selectedGrandPrix}
          circuitSearch={circuitSearch}
          isCircuitMenuOpen={isCircuitMenuOpen}
          setSelectedCircuit={setSelectedCircuit}
          setSelectedGrandPrix={setSelectedGrandPrix}
          setCircuitSearch={setCircuitSearch}
          setIsCircuitMenuOpen={setIsCircuitMenuOpen}
        />

        <button
          type="button"
          className="btn_start"
          onClick={handlePredict}
        >
          Predict race
        </button>

        {loading && (
          <div className="loading-state">
            <span className="loading-spinner"></span>
          </div>
        )}
        {error && <p>{error}</p>}

        {results.length > 0 && (
          <PredictionResults
            selectedGrandPrix={selectedGrandPrix}
            flag={flags[selectedGrandPrix]}
            results={results}
          />
        )}
      </section>

      <section id="spacer"></section>
    </>
  );
}

export default App;