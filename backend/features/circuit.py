import pandas as pd
from backend.utils.f1_utils import race_names_csv, get_session

# Pole Position win probability
def pp_win_probability(circuit: str):
    years = range(2010, 2025)

    def get_pole_and_winner(year):
        official_name = race_names_csv(circuit, year)
        if not official_name:
            return year, None, None

        try:
            qual = get_session(year, circuit, 'Q')
            race = get_session(year, circuit, 'R')
            if not qual or not hasattr(qual, 'results') or qual.results.empty:
                return year, None, None

            if not race or not hasattr(race, 'results') or race.results.empty:
                pole_driver = qual.results.loc[qual.results["Position"] == 1, "Abbreviation"].values[0]
                return year, pole_driver, None

            pole_driver = qual.results.loc[qual.results["Position"] == 1, "Abbreviation"].values[0]
            winner_driver = race.results.loc[race.results["Position"] == 1, "Abbreviation"].values[0]

            return year, pole_driver, winner_driver
        except (IndexError, AttributeError):
            return year, None, None

    data = [get_pole_and_winner(year) for year in years]
    df = pd.DataFrame(data, columns=pd.Index(["Year", "PolePosition", "Winner"])).dropna()

    if df.empty:
        return df, 0.0

    df["PoleWin"] = df["PolePosition"] == df["Winner"]
    percent_wins_from_pole = df["PoleWin"].mean() * 100

    return df, percent_wins_from_pole

# Overtakes
def overtakes(circuit: str):
    years = [2021, 2022, 2023, 2024]

    data = []

    for year in years:
        try:
            race = get_session(year, circuit, 'R')

            if not race: continue

            laps = race.laps[['Driver', 'LapNumber', 'Position', 'PitInTime', 'PitOutTime']].copy()
            laps = laps.sort_values(['Driver', 'LapNumber'])
            laps['Prev_Pos'] = laps.groupby('Driver')['Position'].shift(1)
            laps['Pos_Change'] = laps['Position'] - laps['Prev_Pos']
            laps['PitLap'] = laps['PitInTime'].notna() | laps['PitOutTime'].notna()

            gains = laps[(laps['Pos_Change'] < 0) & (~laps['PitLap'])]
            gains['GainCount'] = gains['Pos_Change'].abs()

            total_overtakes = gains['GainCount'].sum()
            data.append({'Year': year, 'Overtakes': total_overtakes})

        except Exception as e:
            print(f"Error for year {year}: {e}")
            data.append({'Year': year, 'Overtakes': None})

    df = pd.DataFrame(data)
    avg_overtakes = round(df['Overtakes'].mean(),2)

    return df, avg_overtakes

# Tire degradation
def tire_deg(circuit: str):
    years = [2021, 2022, 2023, 2024]

    data = []

    for year in years:
        try:
            race = get_session(year, circuit, 'R')

            if not race: continue

            laps = race.laps

            if "PitInTime" in laps.columns:
                total_pitstop = laps["PitInTime"].notna().sum()
            else:
                total_pitstop = None

            data.append({ "Year": year, "PitStopsTotal": total_pitstop })

        except (KeyError, TypeError, IndexError):
            data.append({ "Year": year, "PitStopsTotal": None })

    df = pd.DataFrame(data)
    avg_pitstop = round(df["PitStopsTotal"].dropna().mean(), 2) if not df["PitStopsTotal"].dropna().empty else None

    return df, avg_pitstop

# Weather
def weather(circuit: str):
    years = [2021, 2022, 2023, 2024]

    data = []
    for year in years:
        try:
            race = get_session(year, circuit, 'R')
            if not race: continue

            weather_data = race.weather_data
            rain_count = weather_data['Rainfall'].sum()
            has_rain = rain_count > 0

            data.append({
                "Year": year,
                "Circuit": circuit,
                "Rain": bool(has_rain),
                "Rain_samples": int(rain_count)
            })
        except ValueError:
            continue

    if data:
        df = pd.DataFrame(data)
        rain_probability = df['Rain'].mean()
    else:
        rain_probability = 0

    return data, rain_probability

# Safety cars
def safety_cars(circuit: str):
    years = [2021, 2022, 2023, 2024]

    data = []
    for year in years:
        try:
            session = get_session(year, circuit, 'R')
            if not session: continue
            race = session.race_control_messages

            sc = len(race[race['Status'] == 'DEPLOYED'])

            data.append({'Year' : year, 'SC_num' : sc})
        except ValueError:
            continue

    df = pd.DataFrame(data)

    if not df.empty:
        avg_sc = df['SC_num'].mean()
    else:
        avg_sc = 0
        
    return df, avg_sc