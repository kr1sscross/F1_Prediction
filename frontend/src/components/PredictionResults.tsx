type Prediction = {
  Abbreviation: string;
  predicted_finish: number;
};

type PredictionResultsProps = {
  selectedGrandPrix: string;
  flag: string;
  results: Prediction[];
};

function PredictionResults({
  selectedGrandPrix,
  flag,
  results,
}: PredictionResultsProps) {
  return (
    <div className="results-panel">
      <h2 className="results-title">
        <img
          src={flag}
          className="flag"
          alt=""
        />

        <span>{selectedGrandPrix}</span>
      </h2>

      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Driver</th>
            <th>Predicted finish</th>
          </tr>
        </thead>

        <tbody>
          {results.map((driver, index) => (
            <tr key={driver.Abbreviation}>
              <td>{index + 1}</td>
              <td>{driver.Abbreviation}</td>
              <td>{driver.predicted_finish.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default PredictionResults;