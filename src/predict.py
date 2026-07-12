import joblib
import yfinance as yf

MODEL_PATH = "../models/random_forest_model.pkl"


def predict_next_day(symbol="AAPL"):

    model = joblib.load(MODEL_PATH)

    df = yf.download(symbol, period="5d", progress=False)

    # Handle MultiIndex columns if present
    if hasattr(df.columns, "nlevels") and df.columns.nlevels > 1:
        df.columns = df.columns.get_level_values(0)

    latest = df[["Open", "High", "Low", "Close", "Volume"]].tail(1)

    prediction = float(model.predict(latest)[0])

    current_price = float(latest.iloc[0]["Close"])

    if prediction > current_price * 1.01:
        recommendation = "BUY"
    elif prediction < current_price * 0.99:
        recommendation = "SELL"
    else:
        recommendation = "HOLD"

    return {
        "current_price": round(current_price, 2),
        "predicted_price": round(prediction, 2),
        "recommendation": recommendation,
    }