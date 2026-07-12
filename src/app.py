from predict import predict_next_day
from flask import Flask, render_template, request
import yfinance as yf
import plotly.graph_objects as go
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


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/dashboard", methods=["GET", "POST"])

def dashboard():

        stock = "AAPL"

        if request.method == "POST":

            stock = request.form.get("stock", "AAPL").strip().upper()

            stock = company_symbols.get(stock, stock)

        try:
            ticker = yf.Ticker(stock)

            history = ticker.history(period="1y")

            info = ticker.info

            if history.empty:
                raise Exception("No data found")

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
                margin=dict(l=10, r=10, t=30, b=10),
                xaxis_rangeslider_visible=False,
                height=550
            )

            graph = fig.to_html(full_html=False)

            company = info.get("longName", stock)

            current_price = info.get("currentPrice", history["Close"].iloc[-1])

            high = info.get("dayHigh", history["High"].iloc[-1])

            low = info.get("dayLow", history["Low"].iloc[-1])

            volume = info.get("volume", history["Volume"].iloc[-1])

        except Exception:

            graph = ""

            company = "Stock Not Found"

            current_price = 0

            high = 0

            low = 0

            volume = 0

        return render_template(
            "dashboard.html",
            graph=graph,
            company=company,
            stock=stock,
            price=round(current_price, 2),
            high=round(high, 2),
            low=round(low, 2),
            volume=f"{volume:,}"
        )   
@app.route("/prediction")
def prediction():

    result = predict_next_day("AAPL")

    return render_template(
        "prediction.html",
        current_price=result["current_price"],
        predicted_price=result["predicted_price"],
        recommendation=result["recommendation"]
    )


@app.route("/analysis")
def analysis():

    ticker = yf.Ticker("AAPL")

    info = ticker.info

    return render_template(

        "analysis.html",

        company=info.get("longName"),

        sector=info.get("sector"),

        industry=info.get("industry"),

        market_cap=f"${info.get('marketCap',0):,}",

        summary=info.get("longBusinessSummary")

    )


@app.route("/indicators")
def indicators():
    return render_template("indicators.html")


@app.route("/news")
def news():
    return render_template("news.html")


@app.route("/settings")
def settings():
    return render_template("settings.html")


if __name__ == "__main__":
    app.run(debug=True)