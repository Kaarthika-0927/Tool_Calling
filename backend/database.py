
import os
from dotenv import load_dotenv

from langchain_community.utilities import SQLDatabase

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing in .env")


# Connect to Supabase PostgreSQL
db = SQLDatabase.from_uri(
    DATABASE_URL,
    schema="public",
    include_tables=["students"],
    sample_rows_in_table_info=2,
    engine_args={
        "pool_pre_ping": True,
        "connect_args": {
            "connect_timeout": 10,
            "options": "-c statement_timeout=10000"
        }
    }
)


# Test database connection
def test_database_connection():

    try:
        tables = db.get_usable_table_names()

        print("Supabase connected successfully!")
        print("Available tables:", tables)

        return True

    except Exception as e:
        print("Database connection failed:", str(e))
        return False
