from pyexpat import features
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from backend.features.circuit import *
from backend.features.competitors import *
from backend.utils.f1_utils import driver_team

features = [
    # Driver features
        "Avg_Pos_Q",
        "Avg_Pos_R",
        "Total_Points",
        "%_Finished_R",
        "Points",
        "Q_Position",
        "2021",
        "2022",
        "2023",
        "2024",
        "is_newbie",
        "Points_2024",
    # Team features
        "Team_Avg_Q",
        "Team_Avg_R",
        "Team_Total_Points",
        "Team_%_Finished_R",
        "Team_Points",
        "Team_Points_2024",
    # Circuit features
        "PP_Win_Chance",
        "Avg_Overtakes",
        "Avg_Pit_Stops",
        "Avg_Rain_Chance",
        "Avg_Safety_Cars"
    ]

# Model data
def model_data(circuit: str):
    # Driver data
    if circuit == 'Melbourne':
        driver_f = driver_form(circuit)
        driver_f['Avg_Pos_Q'] = 0
        driver_f['Avg_Pos_R'] = 0
        driver_f['Total_Points'] = 0
        driver_f['%_Finished_R'] = 0
        driver_f['Points'] = 0
    else:
        driver_f = driver_form(circuit)

    quali = qual_result(circuit)
    quali = quali.rename(columns={'Position':'Q_Position'})
    df = driver_f.merge(quali, on='Abbreviation', how='left')
    df = df.dropna(subset=['Q_Position'])

    his_res = historical_results(circuit)
    historical_columns = ['2021', '2022', '2023', '2024', 'is_newbie']
    his_res[historical_columns] = his_res[historical_columns].fillna(0)
    df = df.merge(his_res, on='Abbreviation', how='left')

    driver_stan_2024 = driver_standings(circuit)
    df = df.merge(driver_stan_2024, on='Abbreviation', how='left')
    df['Points_2024'] = df['Points_2024'].fillna(0)

    #Team data
    team = driver_team(circuit)
    df = df.merge(team, on='Abbreviation', how='left')

    if circuit == 'Melbourne':
        team_f = team_form(circuit)
        team_f['Avg_Pos_Q'] = 0
        team_f['Avg_Pos_R'] = 0
        team_f['Total_Points'] = 0
        team_f['%_Finished_R'] = 0
        team_f['Points'] = 0
    else:
        team_f = team_form(circuit)

    team_f.rename(columns={'Avg_Pos_Q':'Team_Avg_Q',
                           'Avg_Pos_R':'Team_Avg_R',
                           'Total_Points':'Team_Total_Points',
                           '%_Finished_R':'Team_%_Finished_R',
                           'Points':'Team_Points'}, inplace=True)
    df = df.merge(team_f, on='TeamName', how='left')

    team_stan_2024 = team_standings(circuit)
    team_stan_2024['TeamName'] = team_stan_2024['TeamName'].replace('RB', 'Racing Bulls')
    team_stan_2024.rename(columns={'Points_2024':'Team_Points_2024'}, inplace=True)
    df = df.merge(team_stan_2024, on='TeamName', how='left')

    # Circuit data
    _ , pp = pp_win_probability(circuit)
    df['PP_Win_Chance'] = pp

    _ , ovt = overtakes(circuit)
    df['Avg_Overtakes'] = ovt

    _ , pit = tire_deg(circuit)
    df['Avg_Pit_Stops'] = pit

    _ , wx = weather(circuit)
    df['Avg_Rain_Chance'] = wx

    _ , sc = safety_cars(circuit)
    df['Avg_Safety_Cars'] = sc

    # Final race position
    pos = race_position(circuit)
    df = df.merge(pos, on='Abbreviation', how='left')
    df = df.dropna(subset=['Position'])

    return df

# Model training
def train_model(circuit: str):
    df = model_data(circuit)

    X = df[features]
    Y = df["Position"]

    model = RandomForestRegressor(n_estimators=150, random_state=42, min_samples_split=2, min_samples_leaf=1)
    model.fit(X, Y)
    return model

# Model prediction
def predict_race(model, circuit: str):
    df = model_data(circuit)

    X = df[features]

    preds = model.predict(X)

    df = df.copy()
    df["predicted_finish"] = preds.round(2)

    result = df[['Abbreviation', 'predicted_finish']]
    result = result.sort_values("predicted_finish", ascending=True)

    return result.head(5)

# Model launch
def tree_model(circuit: str):
    model = train_model(circuit)
    result = predict_race(model, circuit)
    return result