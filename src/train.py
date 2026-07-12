import os
import joblib
import numpy as np
import pandas as pd
import yfinance as yf

from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense

print("Downloading stock data...")

df = yf.download("AAPL", period="5y")

data = df[["Close"]]

scaler = MinMaxScaler()

scaled = scaler.fit_transform(data)

X = []
y = []

window = 60

for i in range(window, len(scaled)):
    X.append(scaled[i-window:i])
    y.append(scaled[i])

X = np.array(X)
y = np.array(y)

print("Building LSTM Model...")

model = Sequential()

model.add(LSTM(64, return_sequences=True, input_shape=(60,1)))
model.add(LSTM(64))
model.add(Dense(25))
model.add(Dense(1))

model.compile(
    optimizer="adam",
    loss="mean_squared_error"
)

print("Training Model...")

model.fit(
    X,
    y,
    epochs=10,
    batch_size=32
)

os.makedirs("../models", exist_ok=True)

model.save("../models/lstm_model.keras")

joblib.dump(
    scaler,
    "../models/scaler.pkl"
)

print("Model Saved Successfully!")