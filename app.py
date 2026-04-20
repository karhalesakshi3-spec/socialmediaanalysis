from flask import Flask, render_template, request, jsonify
import pandas as pd
import matplotlib.pyplot as plt
import os
import time

app = Flask(__name__)

os.makedirs("static", exist_ok=True)

data = pd.read_csv("data.csv")
data.columns = data.columns.str.strip()
data = data.fillna("")


def generate_graphs(filtered):

    # BAR
    plt.figure()
    filtered["Platform"].value_counts().plot(kind="bar")
    plt.title("Platform Usage")
    plt.tight_layout()
    plt.savefig("static/bar.png")
    plt.close()

    # PIE
    plt.figure()
    filtered["Platform"].value_counts().plot(kind="pie", autopct="%1.0f%%")
    plt.ylabel("")
    plt.title("Platform Share")
    plt.tight_layout()
    plt.savefig("static/pie.png")
    plt.close()

    # SCATTER
    plt.figure()
    plt.scatter(filtered["Age"], filtered["Time_Spent"])
    plt.xlabel("Age")
    plt.ylabel("Time Spent")
    plt.title("Age vs Time Spent")
    plt.tight_layout()
    plt.savefig("static/scatter.png")
    plt.close()

    # LINE
    plt.figure()
    filtered.groupby("Age")["Time_Spent"].mean().plot(marker="o")
    plt.xlabel("Age")
    plt.ylabel("Average Time")
    plt.title("Average Time by Age")
    plt.tight_layout()
    plt.savefig("static/line.png")
    plt.close()


@app.route("/")
def home():

    generate_graphs(data)

    table = data.to_html(index=False)

    return render_template(
        "index.html",
        table=table,
        user_count=data["User_ID"].nunique(),
        avg_time=round(data["Time_Spent"].astype(float).mean(),2)
    )


@app.route("/search")
def search():

    q = request.args.get("q","").lower()

    if q:
        filtered = data[
            data["Platform"].astype(str).str.lower().str.contains(q) |
            data["User_Name"].astype(str).str.lower().str.contains(q)
        ]
    else:
        filtered = data

    if filtered.empty:
        filtered = data

    generate_graphs(filtered)

    table = filtered.to_html(index=False)

    return jsonify({
        "table": table,
        "users": filtered["User_ID"].nunique(),
        "avg": round(filtered["Time_Spent"].astype(float).mean(),2),
        "time": time.time()
    })


if __name__ == "__main__":
    app.run(debug=True)