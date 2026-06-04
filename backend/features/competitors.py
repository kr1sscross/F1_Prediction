import fastf1
import pandas as pd
from typing import Any
from backend.utils.f1_utils import get_session

# Qualification results
def qual_result(circuit: str):
    session = get_session(2025, circuit, 'Q')
    if not session: raise ValueError("Session not available")
    results = session.results[['Abbreviation', 'Position']]
    results = results.sort_values('Position', ascending=True)
    return results

"""
Historical results
+ Is Newbie
"""

def historical_results(circuit: str):
    years = [2021, 2022, 2023, 2024]

    session_2025 = get_session(2025, circuit, 'Q')
    if not session_2025: raise ValueError("Session not available")
    drivers_2025 = pd.unique(session_2025.laps['Driver'])

    data = []

    for year in years:
        try:
            race = get_session(year, circuit, 'R')
            if not race: raise ValueError("No races available")
            results = race.results[['Abbreviation', 'Position']].copy()
            results['Year'] = year
            data.append(results)
        except ValueError:
            continue

    if data:
        df_history = pd.concat(data, ignore_index=True)
        df_history = df_history[df_history['Abbreviation'].isin(drivers_2025)]
        df_pivot = df_history.pivot(index='Abbreviation', columns='Year', values='Position')
    else:
        df_pivot = pd.DataFrame(columns=years)

    for year in years:
        if year not in df_pivot.columns:
            df_pivot[year] = pd.NA

    df_pivot = df_pivot[years]

    for driver in drivers_2025:
        if driver not in df_pivot.index:
            df_pivot.loc[driver] = [pd.NA] * len(years)

    missing_years_count = df_pivot.isna().sum(axis=1)
    df_pivot['is_newbie'] = missing_years_count >= 3

    df_pivot[years] = df_pivot[years].fillna(0)

    df_pivot.columns = df_pivot.columns.astype(str)

    return df_pivot


"""
Driver and Team Form
+ additional methods
"""

# Driver form
def driver_form(circuit: str):
    name = 'Abbreviation'
    result = form_return(circuit, name)
    return result

# Team form
def team_form(circuit: str):
    name = 'TeamName'
    result = form_return(circuit, name)
    return result

# Return Form
def form_return(circuit: str, name: str):
    if circuit == 'Melbourne':
        session = get_session(2025, circuit, 'Q')
        return session.results[[name]]

    result_f = form(circuit, name)
    result_p = points(circuit, name)

    if isinstance(result_f, pd.DataFrame) and isinstance(result_p, pd.DataFrame):
        result_final = pd.merge(result_f, result_p, on=name, how='left')
    else:
        raise ValueError("Function error or no data")

    if "Avg_Pos_S" in result_final:
        result_final = result_final.drop(columns=['Avg_Pos_S'])
    return result_final

# Form
def form(circuit: str, name: str):
    schedule = pd.read_csv("backend/data/f1_races_2025.csv")

    round_info = schedule[schedule["Location"] == circuit]
    if round_info.empty: return None

    current_round = round_info.iloc[0]['RoundNumber']
    previous_events = (schedule[schedule['RoundNumber'] < current_round]
                       .sort_values('RoundNumber', ascending=False).head(5))

    event_names = previous_events['EventName'].tolist()

    data = []

    for event_name in event_names:
        for session_type in ['Q', 'R']:
            try:
                session = fastf1.get_session(2025, event_name, session_type)
                session.load(telemetry=False, weather=False, messages=False)
                res = session.results
                df_rq = res[['Abbreviation', 'TeamName', 'Position', 'Points']].copy()
                df_rq['Session'] = session_type

                if session_type == 'R':
                    classified = res.get('Status')
                    df_rq['Classified'] = classified
                    df_rq['IsClassified'] = df_rq['Classified'].isin(['Finished', 'Lapped']) | df_rq[
                        'Classified'].str.contains(r'\+')
                    df_rq.drop(columns=['Classified'], inplace=True)

                data.append(df_rq)
            except ValueError:
                continue

        try:
            session = fastf1.get_session(2025, current_round, 'S')
            session.load(telemetry=False, weather=False, messages=False)
            res = session.results
            df_s = res[['Abbreviation', 'TeamName', 'Points']].copy()
            df_s['Session'] = 'S'

            data.append(df_s)
        except ValueError:
            continue

    full_df = pd.concat(data, ignore_index=True)
    stats_df = full_df.groupby([name, 'Session'])['Position'].mean().unstack()
    stats_df.columns = [f'Avg_Pos_{col}' for col in stats_df.columns]
    stats_df = stats_df.reset_index()

    points_total = full_df.groupby(name)['Points'].sum()

    race_data = full_df[full_df['Session'] == 'R']
    if not race_data.empty:
        completion_stats = race_data.groupby(name)['IsClassified'].mean() * 100

        stats_df = stats_df.merge(points_total.rename('Total_Points'), on=name, how='left')
        stats_df = stats_df.merge(completion_stats.rename('%_Finished_R'), on=name, how='left')

    return stats_df

# Points
def points(circuit: str, name: str):
    races = pd.read_csv("backend/data/f1_races_2025.csv")
    match = races[races["Location"] == circuit]

    if match.empty:
        return "Circuit not found"

    target_round = int(match.iloc[0]['RoundNumber'])
    results = []

    for rnd in range(1, target_round):
        race: Any = fastf1.get_session(2025, rnd, 'R')
        race.load(telemetry=False, weather=False, messages=False)
        racer = race.results

        df_r = racer[[name, 'Points']].copy()
        df = df_r.groupby(name)['Points'].sum().reset_index()

        try:
            sprint: Any = fastf1.get_session(2025, rnd, 'S')
            sprint.load(telemetry=False, weather=False, messages=False)
            sprint_r = sprint.results

            df_s = sprint_r[[name, 'Points']].copy()
            df_s.rename(columns={'Points': 'SprintPoints'}, inplace=True)
            df_sprint = df_s.groupby(name)['SprintPoints'].sum().reset_index()

            df = pd.merge(df, df_sprint, on=name, how='left')
            df['Points'] = df['Points'].fillna(0) + df['SprintPoints'].fillna(0)
            df.drop(columns=['SprintPoints'], inplace=True)
        except ValueError:
            pass

        df['Race'] = name
        results.append(df)

    if not results:
        return "No data available"

    final_df = pd.concat(results, ignore_index=True)
    standing = final_df.groupby(name)['Points'].sum().reset_index()

    return standing

# Driver standings 2024
def driver_standings(_circuit: str):
    csv_file = pd.read_csv('backend/data/driver_standings_2024.csv')
    csv_file = csv_file.rename(columns={'Points': 'Points_2024'})
    return csv_file

# Team standings 2024
def team_standings(_circuit: str):
    csv_file = pd.read_csv('backend/data/team_standings_2024.csv')
    csv_file = csv_file.rename(columns={'Points': 'Points_2024'})
    return csv_file

# Race position
def race_position(circuit: str):
    race = get_session(2025, circuit, 'R')
    if not race: raise ValueError("Race not found")
    results = race.results[['Abbreviation','Position']]
    return results