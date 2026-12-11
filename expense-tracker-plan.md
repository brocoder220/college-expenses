# Student Expense Tracker — Plan

## Top-Level Overview

Build a simple, single-user Student Expense Tracker that runs entirely on localhost.
The stack is Python Flask (web server + routing), SQLite (local database), and plain
HTML/CSS rendered by Jinja2 templates (browser UI). No login, no API keys, no external
libraries beyond Flask.

**Core features:**
- Add an expense (amount, category, date, note)
- View all expenses in a table
- Filter expenses by month/year AND category together
- Delete an individual expense
- See a monthly total (sum of all expenses in the currently filtered month)

**Non-goals:** Authentication, user accounts, charts, pagination, external APIs.

---

## Sub-Tasks

---

### Sub-Task 1 — Project Scaffold

- **Status:** `[x] done`
- **Intent:** Create the folder structure and install the only dependency (Flask) so every
  later sub-task has a working home.
- **Expected Outcomes:**
  - Folder layout matches the agreed structure (see below).
  - `requirements.txt` lists `flask`.
  - Running `python app.py` starts the server without errors (blank page is fine at this stage).
- **Todo List:**
  1. Create the root project folder `expense_tracker/`.
  2. Create sub-folders: `templates/`, `static/`.
  3. Create empty files: `app.py`, `database.py`, `requirements.txt`.
  4. Add `flask` to `requirements.txt`.
  5. Add a minimal Flask app in `app.py` (one route `/` returning "OK") and call `app.run(debug=True)`.
- **Relevant Context:** No existing code. Flask's built-in development server is sufficient
  for localhost use.

---

### Sub-Task 2 — Database Layer

- **Status:** `[x] done`
- **Intent:** Define the SQLite schema and helper functions so all later routes talk to the
  database through a clean, reusable interface.
- **Expected Outcomes:**
  - `expenses.db` is auto-created in the project root on first run.
  - `expenses` table exists with columns: `id`, `amount`, `date`, `category`, `note`.
  - Helper functions exist for: init DB, insert expense, fetch expenses with optional
    month/year + category filters, delete by id, sum expenses for a given month/year.
- **Todo List:**
  1. In `database.py`, write `init_db()` — connects to `expenses.db` and creates the
     `expenses` table with `CREATE TABLE IF NOT EXISTS`.
  2. Write `add_expense(amount, category, date, note)` — inserts one row using `?`
     placeholders (never string formatting, to prevent SQL injection).
  3. Write `get_expenses(month=None, year=None, category=None)` — builds a dynamic
     `WHERE` clause based on which filters are provided; returns all rows when no filters
     are given.
  4. Write `delete_expense(expense_id)` — deletes the row with the matching `id`.
  5. Write `get_monthly_total(month, year)` — returns `SUM(amount)` for the given month
     and year (returns 0 if no rows match).
  6. Call `init_db()` from `app.py` at startup.
- **Relevant Context:** SQLite stores dates as `TEXT` in `YYYY-MM-DD` format.
  Use `strftime('%m', date)` and `strftime('%Y', date)` in SQL to filter by month/year.

---

### Sub-Task 3 — Flask Routes

- **Status:** `[x] done`
- **Intent:** Wire up all HTTP routes so the browser can add, view, filter, and delete
  expenses.
- **Expected Outcomes:**
  - `GET /` — renders the expense list, honours optional `month`, `year`, `category`
    query parameters, and passes the monthly total to the template.
  - `POST /add` — validates and inserts a new expense, then redirects to `/`.
  - `POST /delete/<id>` — deletes the expense with the given id, then redirects to `/`
    (preserves current filter query string if present).
  - No route returns a raw string; all responses are either a rendered template or a redirect.
- **Todo List:**
  1. Import `request`, `render_template`, `redirect`, `url_for` from Flask.
  2. Import all database helpers from `database.py`.
  3. Implement the `GET /` route: read `month`, `year`, `category` from `request.args`;
     call `get_expenses(...)` and `get_monthly_total(...)`; render `index.html`.
  4. Implement the `POST /add` route: read form fields, call `add_expense(...)`, redirect.
  5. Implement the `POST /delete/<int:expense_id>` route: call `delete_expense(...)`, redirect.
- **Relevant Context:** Use `redirect(url_for('index'))` for all redirects so URLs stay
  consistent. Keep routes thin — no business logic, only call database helpers.

---

### Sub-Task 4 — HTML Templates

- **Status:** `[x] done`
- **Intent:** Create the browser UI — a single page that shows the add form, the filter
  controls, the expense table, and the monthly total.
- **Expected Outcomes:**
  - `templates/index.html` renders without errors.
  - Add form has fields: amount (number), category (text), date (date picker), note (text).
  - Filter bar has: month selector (1–12), year input, category text input, and a
    "Filter" submit button.
  - Expense table shows: date, category, amount, note, and a "Delete" button per row.
  - Monthly total is displayed below (or above) the table.
  - Active filters are pre-filled in the filter bar (values from query params).
- **Todo List:**
  1. Create `templates/index.html` with a standard HTML5 skeleton.
  2. Add the "Add Expense" form (`action="/add"`, `method="POST"`).
  3. Add the filter bar as a `GET` form targeting `/` with fields `month`, `year`,
     `category`.
  4. Add the expenses table using a Jinja2 `{% for expense in expenses %}` loop.
  5. Add a "Delete" button in each row as a mini `<form method="POST"
     action="/delete/{{ expense[0] }}">`.
  6. Display the monthly total (show "No filter active" or "$0.00" when no month/year
     is selected).
  7. Pre-populate filter inputs using the values passed from the route context.
- **Relevant Context:** Jinja2 is included with Flask — no extra install. Column order
  from `SELECT *` is `id[0], amount[1], category[2], date[3], note[4]`.

---

### Sub-Task 5 — Styling

- **Status:** `[x] done`
- **Intent:** Add minimal CSS so the UI is clean and readable without any external
  CSS framework.
- **Expected Outcomes:**
  - `static/style.css` exists and is linked in the template.
  - Page has a readable max-width, centred layout.
  - Table has visible borders/zebra rows.
  - Add form and filter bar are visually distinct from the table.
  - Delete button is styled in a warning colour (red/orange).
- **Todo List:**
  1. Create `static/style.css`.
  2. Add a `<link>` tag to `index.html` using `url_for('static', filename='style.css')`.
  3. Style: `body` (font, background, max-width, margin auto).
  4. Style: `table`, `th`, `td` (borders, padding, zebra stripes via `tr:nth-child(even)`).
  5. Style: forms and inputs (consistent padding, widths).
  6. Style: delete button (red/orange colour, no border).
- **Relevant Context:** Use only native CSS — no Bootstrap, Tailwind, or other frameworks.

---

## File Layout (Final)

```
expense_tracker/
├── app.py            # Flask app + all routes
├── database.py       # SQLite init + helper functions
├── requirements.txt  # flask
├── expenses.db       # auto-created at runtime
├── templates/
│   └── index.html    # single Jinja2 template
└── static/
    └── style.css     # plain CSS
```
