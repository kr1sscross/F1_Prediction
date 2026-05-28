from fastapi import FastAPI
from backend.model.model import tree_model
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "F1 Prediction API is running"}


@app.get("/predict/{circuit}")
async def predict(circuit: str):
    result = tree_model(circuit)
    return result.to_dict(orient="records")
