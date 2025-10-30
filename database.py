import sqlite3
import datetime

# Define the database file name
DATABASE_FILE = "finance.db"

def get_db_connection():
    """Creates and returns a connection to the database."""
    conn = sqlite3.connect(DATABASE_FILE, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates the 'transactions' table if it doesn't exist."""

    with get_db_connection() as conn:
        print("Database connection established.")

        # This is the SQL command to create table
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('income', 'expense')),
            description TEXT,
            timestamp TIMESTAMP NOT NULL
        );
        """


        conn.execute(create_table_sql)

        conn.commit()
        print("Table 'transactions' is ready.")

# --- Test Function ---
def add_test_transaction():
    """Adds a simple test transaction to the database."""
    try:
        with get_Tdb_connection() as conn:
            sql = """
            INSERT INTO transactions (amount, category, transaction_type, description, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """
            conn.execute(sql, (
                25.50,
                "Lunch",
                "expense",
                "Test transaction",
                datetime.datetime.now()
            ))
            conn.commit()
            print("Test transaction added.")
    except Exception as e:
        print(f"Error adding test transaction: {e}")

if __name__ == '__main__':
    print("Initializing database...")
    init_db()
