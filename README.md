# Formula 1 race result prediction

A web-based Formula 1 race prediction application built with FastAPI, React and Random Forest. The project uses historical Formula 1 data obtained through FastF1 to predict race results and present them through an interactive user interface. Project uses 2025 race calendar for prediction and predicts 5 best drivers.

---

## Features

- Select a Formula 1 circuit from calendar
- Generate race result prediction
- View predicted finishing positions for 5 best drivers
- Access race-related data through a FastAPI backend

---

## Technologies

### Backend

- Python
- FastAPI
- FastF1
- pandas
- scikit-learn

### Frontend

- React
- TypeScript
- React Select
- CSS

---

## App interface

![Application screenshot](assets/application.png)

---

## Installation

Backend:
`pip install -r requirements.txt`
`uvicorn backend.main:app --reload`

Frontend:
`npm install`
`npm run dev`

---

## About the  Project

This project was developed as part of a Bachelor's thesis focused on Formula 1 race result prediction using machine learning methods.