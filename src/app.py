from flask import Flask, render_template, request
import yfinance as yf
import plotly.graph_objs as go

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/dashboard", methods=["GET","POST"])
def dashboard():

    stock = "AAPL"

    if request.method == "POST":
        stock = request.form["stock"]

    data = yf.download(stock, period="1y")

    info = yf.Ticker(stock).info

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            mode="lines",
            name="Close Price"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#161b22",
        plot_bgcolor="#161b22",
        margin=dict(l=10,r=10,t=20,b=20),
        height=500
    )

    graph = fig.to_html(full_html=False)

    return render_template(
    "dashboard.html",
    graph=graph,
    company=company,
    price=price,
    high=high,
    low=low,
    volume=volume,
    recommendation=recommendation,
    confidence=confidence
)


if __name__=="__main__":
    app.run(debug=True)