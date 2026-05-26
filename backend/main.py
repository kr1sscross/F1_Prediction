from fastapi import FastAPI
from backend.model.model import tree_model

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "F1 Prediction API is running"}


@app.get("/predict/{circuit}")
async def predict(circuit: str):
    result = tree_model(circuit)
    return result.to_dict(orient="records")
