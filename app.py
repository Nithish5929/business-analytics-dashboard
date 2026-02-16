from flask import Flask
import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

def get_data():
    conn = psycopg2.connect(
        dbname="business_db",
        user="postgres",
        password="StrongPassword123",
        host="localhost"
    )

    query = """
    SELECT day,
           SUM(total_bill) as revenue,
           AVG(total_bill) as avg_bill,
           COUNT(*) as transactions
    FROM sales
    GROUP BY day
    ORDER BY revenue DESC;
    """

    df = pd.read_sql(query, conn)
    conn.close()
    return df


@app.route("/")
def dashboard():
    df = get_data()

    total_revenue = df["revenue"].sum()
    total_transactions = df["transactions"].sum()
    avg_bill_overall = df["avg_bill"].mean()

    # Create Bar Chart
    plt.figure()
    plt.bar(df["day"], df["revenue"])
    plt.title("Revenue by Day")
    plt.xlabel("Day")
    plt.ylabel("Revenue")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    chart = base64.b64encode(img.getvalue()).decode()

    table_html = df.to_html(index=False)

    return f"""
    <html>
    <head>
        <title>Business Analytics Dashboard</title>
        <style>
            body {{
                font-family: Arial;
                background-color: #f4f6f9;
                text-align: center;
            }}
            .kpi-container {{
                display: flex;
                justify-content: center;
                gap: 40px;
                margin: 20px;
            }}
            .kpi {{
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0px 2px 5px rgba(0,0,0,0.1);
                font-size: 18px;
            }}
            table {{
                margin: auto;
                border-collapse: collapse;
                width: 60%;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 8px;
            }}
            th {{
                background-color: #2c3e50;
                color: white;
            }}
        </style>
    </head>
    <body>
        <h1>📊 Business Analytics Dashboard</h1>

        <div class="kpi-container">
            <div class="kpi">💰 Total Revenue<br><b>{total_revenue:.2f}</b></div>
            <div class="kpi">🧾 Total Transactions<br><b>{int(total_transactions)}</b></div>
            <div class="kpi">📈 Avg Bill<br><b>{avg_bill_overall:.2f}</b></div>
        </div>

        <h2>Revenue by Day</h2>
        <img src="data:image/png;base64,{chart}"/>
        <br><br>
        {table_html}
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
