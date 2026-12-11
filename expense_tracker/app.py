from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, add_expense, get_expenses, delete_expense, get_monthly_total, get_category_totals

app = Flask(__name__)
app.secret_key = "expense-tracker-secret"

# Predefined sample categories shown as quick-pick buttons in the UI
CATEGORIES = ["Food", "Transport", "Rent", "Entertainment", "Health", "Education", "Shopping", "Other"]

# Initialise the database on startup
init_db()


@app.route("/")
def index():
    month = request.args.get("month", "")
    year = request.args.get("year", "")
    category = request.args.get("category", "")

    expenses = get_expenses(
        month=month if month else None,
        year=year if year else None,
        category=category if category else None,
    )

    # Monthly total only makes sense when both month and year are set
    monthly_total = None
    if month and year:
        monthly_total = get_monthly_total(month, year)

    category_totals = get_category_totals()

    return render_template(
        "index.html",
        expenses=expenses,
        monthly_total=monthly_total,
        category_totals=category_totals,
        categories=CATEGORIES,
        filter_month=month,
        filter_year=year,
        filter_category=category,
    )


@app.route("/add", methods=["POST"])
def add():
    amount_raw = request.form.get("amount", "").strip()
    category = request.form.get("category", "").strip()
    date = request.form.get("date", "").strip()
    note = request.form.get("note", "").strip()

    # --- Validation ---
    errors = []
    try:
        amount = float(amount_raw)
        if amount <= 0:
            errors.append("Amount must be a positive number.")
    except ValueError:
        errors.append("Amount must be a valid number.")
        amount = None

    if not category:
        errors.append("Category is required.")
    if not date:
        errors.append("Date is required.")

    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("index"))

    add_expense(amount, category, date, note)
    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete(expense_id):
    delete_expense(expense_id)
    flash("Expense deleted.", "info")
    # Preserve current filters when redirecting back
    month = request.form.get("month", "")
    year = request.form.get("year", "")
    category = request.form.get("category", "")
    return redirect(url_for("index", month=month, year=year, category=category))


if __name__ == "__main__":
    app.run(debug=True)
