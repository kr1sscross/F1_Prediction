import fastf1
import pandas as pd
from typing import Optional

csv_names = pd.read_csv("backend/data/f1_races.csv")

# Match race name
def race_names_csv(circuit: str, year: int):
    match = csv_names[(csv_names["Year"] == year) & (csv_names["Location"] == circuit)]
    result = str(match["EventName"])

    if not match.empty:
        return result
    return None

# Download result race / qualification
def get_session(year:int, circuit: str, rid: str) -> Optional[fastf1.events.Session]:
    if circuit is None:
        return None
    try:
        n_circuit = race_names_csv(circuit, year)

        if not n_circuit:
            return None

        session = fastf1.get_session(year, n_circuit, rid)
        session.load(telemetry=False)

        return session
    except (ValueError, KeyError, IndexError):
        return None

# Connect driver with team
def driver_team(circuit: str) -> Optional[fastf1.events.Session]:
    session = get_session(2025, circuit, 'Q')

    if not session:
        return None

    result = session.results[['Abbreviation', 'TeamName']]
    return result