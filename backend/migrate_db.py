
from sqlalchemy import inspect, text

from backend.database import engine

inspector = inspect(engine)

if "users" in inspector.get_table_names():
    columns = [
        column["name"]
        for column in inspector.get_columns("users")
    ]

    with engine.begin() as connection:

        if "address" not in columns:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN address VARCHAR(255)")
            )
            print("Address column added")

        if "budget" not in columns:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN budget INTEGER DEFAULT 500")
            )
            print("Budget column added")

    print("Database migration completed successfully!")

else:
    print("Users table not found. Start the application first.")
