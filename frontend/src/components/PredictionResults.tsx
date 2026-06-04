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
        <tbody>
          {results.map((driver, index) => (
            <tr key={driver.Abbreviation}>
              <td>
                {index === 0 ? (
                  <img src="/trophies/1st-place.svg" className="trophy" alt="1st place" />
                ) : index === 1 ? (
                  <img src="/trophies/2nd-place.svg" className="trophy" alt="2nd place" />
                ) : index === 2 ? (
                  <img src="/trophies/3rd-place.svg" className="trophy" alt="3rd place" />
                ) : (
                  index + 1
                )}
              </td>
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