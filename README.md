# SmartStock: Go-Mart Inventory Management System

## 1. Overview
Go-Mart, a small convenience store near Caraga State University Main Campus, used to record all of its stock in one paper record book. The owner often did not notice a product was almost out until a customer asked for it, and staff sometimes forgot to log a sale when the store was busy.

SmartStock replaces the record book. It runs on one computer at the counter (no internet needed). Staff log in, add products and record Stock In / Stock Out in three actions. The system updates the quantity, saves a history row with the date and the account that made the change, and flags a product as **LOW STOCK** when it reaches its own reorder level. The owner also gets a stock report by category and manages staff accounts.

CSC 106 – Software Engineering 1 project of **Team NINJAS** (Section DLEU1), Caraga State University.

## 2. Features (implemented)
- Log in / log out; pages blocked without login (FR-001)
- Owner adds, edits and deactivates staff accounts (FR-002, NFR-001)
- Add and edit products with name, category, starting quantity (FR-003)
- Record Stock In with automatic quantity increase (FR-004)
- Record Stock Out with automatic decrease; refuses more than the quantity on hand (FR-005)
- LOW STOCK flag when quantity <= the product's own reorder level (FR-006)
- Search by name and filter by category / low stock only (FR-007)
- Read-only transaction history: date, product, type, quantity, balance, user (FR-008)
- Stock report grouped by category, printable (FR-009)
- Owner can add categories without code changes (NFR-004)

## 3. Technologies and versions
- Python 3.10 or newer (tested on 3.13)
- Flask 3.1 (includes Jinja2 and Werkzeug)
- SQLite 3 (built into Python; the database is one file)
- pytest 8+ for the automated tests

## 4. Installation and setup
1. Install **Python 3.10+** from https://www.python.org (Windows: tick "Add Python to PATH").
2. Get the code: unzip `CSC106_DLEU1_NINJAS_Source_v1.zip`, or `git clone <repository URL>`, then open a terminal in the `smartstock` folder.
3. (Recommended) Create a virtual environment:
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
   - macOS / Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install the packages: `pip install -r requirements.txt`
5. (Optional, for real use) Copy `config.example.py` to `instance/config.py` and put your own `SECRET_KEY`. Never commit this file.
6. Start the app: `python run.py`
   The first time, it creates `instance/smartstock.sqlite` with sample data.
7. Open **http://127.0.0.1:5000** in a browser.

To reset to fresh sample data: `flask --app smartstock seed-db`

## 5. Sample accounts / test data
| Role  | Username | Password | Note |
|-------|----------|----------|------|
| Owner | owner    | owner123 | full access |
| Staff | staff    | staff123 | daily stock recording |
| Staff | staff2   | staff456 | deactivated on purpose (cannot log in) |

These are sample accounts only. The sample products, quantities and reorder levels are made up (no real Go-Mart data).

## 6. Running the tests
```
python -m pytest -v
```
Expected: **66 passed** (59 test cases; one case checks 8 pages). Each test name starts with its test case ID (e.g. `test_TC_FR_005_2_...`), which matches the test case table in LW11 of our portfolio.

Style check (team style guide): `python tools/check_style.py` (expected: 0 problems).

## 7. Project structure
```
smartstock/
├── run.py                 start the app (creates sample DB on first run)
├── config.example.py      settings template (copy to instance/config.py)
├── requirements.txt
├── smartstock/
│   ├── __init__.py        create_app()
│   ├── auth.py            login, logout, owner-only check, form token
│   ├── db.py, schema.sql  database connection and tables
│   ├── seed.py            sample data
│   ├── views/             presentation layer (one blueprint per screen group)
│   ├── services/          business rules (no SQL, no Flask)
│   ├── repositories/      data access layer (all SQL is here)
│   ├── templates/         HTML pages (Jinja2)
│   └── static/style.css
├── tests/                 pytest test cases traced to FR/NFR IDs
└── tools/check_style.py   checks the team style guide rules
```

## 8. Team
| Member | Role |
|--------|------|
| Ej D. Galanida | System Analyst / Documentation (Team Lead) |
| Rex C. Faelnar | Project Manager / System Developer |
| Bernabe Udarbe II | Database Developer |
| Marc Joven Gauran | UI/UX Designer / Tester |

Instructor: Elbert Moyon. AI assistance (Claude, by Anthropic) was used for parts of the code and tests; see the Integrity Declaration in our portfolio.

## 9. Known limitations
- Reorder levels in the sample data are placeholders until the owner confirms the real values.
- One computer only, no automatic backup (copy `instance/smartstock.sqlite` to back up).
- No password reset by email; sessions do not expire automatically; no login attempt limit.
- Products cannot be deleted/archived; category names cannot be edited.
- Report shows current stock only (no sales-by-date report).
- Not yet tested with real Go-Mart staff or on the store computer.

## 10. Final version
Version: v1.1.0 (see the "v1.1.0" release on GitHub)
Code completed in commit c23d22a (28 Nov 2026). This README update is the final commit, tagged v1.1.0.
