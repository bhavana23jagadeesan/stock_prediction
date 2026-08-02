import os
import joblib
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor

print("Downloading stock data...")

df = yf.download("AAPL", period="5y")

df["Target"] = df["Close"].shift(-1)

df.dropna(inplace=True)

features = df[["Open", "High", "Low", "Close", "Volume"]].copy()
target = df["Target"].copy()

features = features.astype(float)
target = target.astype(float)

model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

print("Training model...")

model.fit(features, target)

os.makedirs("../models", exist_ok=True)

joblib.dump(model, "../models/random_forest_model.pkl")

print("✅ Model saved successfully!")