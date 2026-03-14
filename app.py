from flask import Flask, render_template, request, redirect
from datetime import date
import sqlite3
from database import create_table, connect_db

app = Flask(__name__)

DAILY_BUDGET = 100
TOTAL_DAYS = 30

create_table()


@app.route("/", methods=["GET", "POST"])
def index():

    conn = connect_db()
    cursor = conn.cursor()

    if request.method == "POST":

        selected_date = request.form["date"]
        category = request.form["category"]
        amount = int(request.form["amount"])

        cursor.execute(
            "INSERT INTO expenses(date, category, amount) VALUES (?, ?, ?)",
            (selected_date, category, amount)
        )

        conn.commit()
        return redirect("/")

    cursor.execute("""
    SELECT date, SUM(amount)
    FROM expenses
    GROUP BY date
    ORDER BY date
    """)

    daily_expenses = cursor.fetchall()

    cursor.execute("SELECT * FROM expenses ORDER BY date")
    expenses = cursor.fetchall()

    total_spent = sum(e[1] for e in daily_expenses)

    days_passed = len(daily_expenses)

    expected_spent = days_passed * DAILY_BUDGET

    balance = expected_spent - total_spent

    remaining_money = (TOTAL_DAYS * DAILY_BUDGET) - total_spent
    remaining_days = TOTAL_DAYS - days_passed if TOTAL_DAYS - days_passed > 0 else 1

    recommended = remaining_money / remaining_days

    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        daily_expenses=daily_expenses,
        balance=balance,
        recommended=round(recommended,2),
        daily_budget=DAILY_BUDGET
    )

@app.route("/delete/<int:id>")
def delete(id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):

    conn = connect_db()
    cursor = conn.cursor()

    if request.method == "POST":

        date = request.form["date"]
        category = request.form["category"]
        amount = request.form["amount"]

        cursor.execute(
        "UPDATE expenses SET date=?, category=?, amount=? WHERE id=?",
        (date,category,amount,id)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    cursor.execute("SELECT * FROM expenses WHERE id=?", (id,))
    expense = cursor.fetchone()

    conn.close()

    return render_template("edit.html",expense=expense)

@app.route("/chill")
def chill():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT date, SUM(amount)
    FROM expenses
    WHERE category IN ('Food','Entertainment')
    GROUP BY date
    ORDER BY date
    """)

    chill_expenses = cursor.fetchall()

    total_spent = sum(e[1] for e in chill_expenses)

    days_passed = len(chill_expenses)

    expected_spent = days_passed * DAILY_BUDGET

    balance = expected_spent - total_spent

    remaining_money = (TOTAL_DAYS * DAILY_BUDGET) - total_spent
    remaining_days = TOTAL_DAYS - days_passed if TOTAL_DAYS - days_passed > 0 else 1

    recommended = remaining_money / remaining_days

    conn.close()

    return render_template(
        "chill.html",
        chill_expenses=chill_expenses,
        balance=balance,
        recommended=round(recommended,2),
        daily_budget=DAILY_BUDGET
    )

@app.route("/reset")
def reset():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses")

    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)