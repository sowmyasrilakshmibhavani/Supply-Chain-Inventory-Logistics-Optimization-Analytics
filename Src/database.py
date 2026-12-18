
import os
from sqlalchemy import create_engine
from urllib.parse import quote_plus

def get_database_engine():

    password = os.getenv("DB_PASSWORD")

    if not password:
        raise ValueError(
            "Database password not found. Check your .env file."
        )

    connection_string = (
        f"postgresql+psycopg2://postgres:{quote_plus(password)}"
        "@127.0.0.1:5432/supply_chain_analytics"
    )

    return create_engine(connection_string)
