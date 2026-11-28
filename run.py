"""Start SmartStock:  python run.py   then open http://127.0.0.1:5000"""
import os

from smartstock import create_app
from smartstock.db import init_db
from smartstock.seed import seed_sample_data

app = create_app()

if __name__ == "__main__":
    # First run: create the database with sample data automatically.
    if not os.path.exists(app.config["DATABASE"]):
        with app.app_context():
            init_db()
            seed_sample_data()
        print("New database created with sample data.")
        print("Sample accounts -> owner / owner123   staff / staff123")
    app.run(host="127.0.0.1", port=5000, debug=False)
