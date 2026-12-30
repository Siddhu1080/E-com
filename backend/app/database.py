from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./ecommerce.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_sqlite_columns():
    if not engine.url.drivername.startswith("sqlite"):
        return
    with engine.connect() as connection:
        for table, columns in (
            ("cart_items", (
                "session_id", "VARCHAR",
                "user_id", "INTEGER",
            )),
            ("products", ("category_id", "INTEGER")),
            ("orders", (
                "session_id", "VARCHAR",
                "customer_name", "VARCHAR",
                "customer_email", "VARCHAR",
                "phone", "VARCHAR",
                "address", "VARCHAR",
            )),
        ):
            table_exists = connection.exec_driver_sql(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=:table",
                {"table": table},
            ).first()
            if not table_exists:
                continue
            existing = {row[1] for row in connection.exec_driver_sql(f"PRAGMA table_info({table})")}
            additions = list(zip(columns[0::2], columns[1::2]))
            for name, column_type in additions:
                if name not in existing:
                    connection.exec_driver_sql(
                        f"ALTER TABLE {table} ADD COLUMN {name} {column_type}"
                    )


ensure_sqlite_columns()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
