from flask import Flask, render_template, request, redirect, url_for, session
from predict import predict_next_day
import yfinance as yf
import plotly.graph_objects as go

from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator

company_symbols = {
    "APPLE": "AAPL",
    "MICROSOFT": "MSFT",
    "TESLA": "TSLA",
    "NETFLIX": "NFLX",
    "GOOGLE": "GOOGL",
    "ALPHABET": "GOOGL",
    "AMAZON": "AMZN",
    "META": "META",
    "FACEBOOK": "META",
    "NVIDIA": "NVDA",
    "INTEL": "INTC",
    "ADOBE": "ADBE",
    "ORACLE": "ORCL",
    "IBM": "IBM",
    "AMD": "AMD"
}

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

app.secret_key = "stock_prediction_secret"


# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return render_template("home.html")


# ---------------- DASHBOARD ---------------- #


# ---------------- PREDICTION ---------------- #
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if request.method == "POST":
        stock = request.form.get("stock", "").strip().upper()

        if not stock:
            return redirect(url_for("home"))

    else:
        stock = request.args.get("stock", "").strip().upper()

        if not stock:
            return redirect(url_for("home"))

    stock = company_symbols.get(stock, stock)
    session["stock"] = stock

    try:

        ticker = yf.Ticker(stock)
        history = ticker.history(period="1y")
        info = ticker.info

        if history.empty:
            raise Exception("No data")

        fig = go.Figure()

        fig.add_trace(
            go.Candlestick(
                x=history.index,
                open=history["Open"],
                high=history["High"],
                low=history["Low"],
                close=history["Close"],
                name="Price"
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#161b22",
            plot_bgcolor="#161b22",
            font=dict(color="white"),
            xaxis_rangeslider_visible=False,
            height=550,
            margin=dict(l=10, r=10, t=30, b=10)
        )

        graph = fig.to_html(full_html=False)

        company = info.get("longName", stock)

        current_price = info.get(
            "currentPrice",
            history["Close"].iloc[-1]
        )

        high = info.get(
            "dayHigh",
            history["High"].iloc[-1]
        )

        low = info.get(
            "dayLow",
            history["Low"].iloc[-1]
        )

        volume = info.get(
            "volume",
            history["Volume"].iloc[-1]
        )

        try:

            result = predict_next_day(stock)

            recommendation = result["recommendation"]
            predicted_price = result["predicted_price"]

            confidence = round(
                abs(predicted_price - current_price)
                / current_price * 100,
                2
            )

        except Exception:

            recommendation = "HOLD"
            predicted_price = current_price
            confidence = 0

    except Exception:

        graph = ""
        company = "Stock Not Found"

        current_price = 0
        high = 0
        low = 0
        volume = 0

        recommendation = "N/A"
        predicted_price = 0
        confidence = 0

    return render_template(
        "dashboard.html",
        graph=graph,
        company=company,
        stock=stock,
        price=round(current_price, 2),
        high=round(high, 2),
        low=round(low, 2),
        volume=f"{volume:,}",
        recommendation=recommendation,
        confidence=confidence,
        predicted_price=predicted_price
    )
@app.route("/prediction")
def prediction():

    stock = session.get("stock", "AAPL")

    result = predict_next_day(stock)

    return render_template(
        "prediction.html",
        stock=stock,
        current_price=result["current_price"],
        predicted_price=result["predicted_price"],
        recommendation=result["recommendation"]
    )


# ---------------- ANALYSIS ---------------- #

@app.route("/analysis")
def analysis():

    stock = session.get("stock", "AAPL")

    ticker = yf.Ticker(stock)

    try:
        info = ticker.info

        return render_template(
            "analysis.html",
            stock=stock,
            company=info.get("longName", stock),
            sector=info.get("sector", "N/A"),
            industry=info.get("industry", "N/A"),
            market_cap=f"${info.get('marketCap',0):,}",
            summary=info.get(
                "longBusinessSummary",
                "No company description available."
            )
        )

    except Exception:

        return render_template(
            "analysis.html",
            stock=stock,
            company="Stock Not Found",
            sector="N/A",
            industry="N/A",
            market_cap="N/A",
            summary="No information available."
        )


# ---------------- INDICATORS ---------------- #

@app.route("/indicators")
def indicators():

    stock = session.get("stock", "AAPL")

    try:
        df = yf.download(stock, period="6mo", progress=False)

        close = df["Close"]

        rsi = RSIIndicator(close).rsi().iloc[-1]
        sma20 = SMAIndicator(close, window=20).sma_indicator().iloc[-1]
        ema20 = EMAIndicator(close, window=20).ema_indicator().iloc[-1]
        macd = MACD(close).macd().iloc[-1]

        return render_template(
            "indicators.html",
            stock=stock,
            rsi=round(rsi, 2),
            sma20=round(sma20, 2),
            ema20=round(ema20, 2),
            macd=round(macd, 2)
        )

    except Exception as e:
        print(e)

       return render_template(
    "dashboard.html",
    graph=graph,
    company=company,
    stock=stock,
    price=round(current_price, 2),
    high=round(high, 2),
    low=round(low, 2),
    volume=f"{volume:,}",
    recommendation=recommendation,
    confidence=confidence,
    predicted_price=predicted_price
)
        )
if __name__ == "__main__":
    app.run(debug=True)



    