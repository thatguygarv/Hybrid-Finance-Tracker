import datetime
from flask import Flask, request, jsonify
import database
import sqlite3

app = Flask(__name__)


database.init_db()
print("Database initialized for API.")


# --- API Endpoints ---

@app.route('/transaction', methods=['POST'])
def add_transaction():
    """
    Endpoint to add a new transaction.
    Expects a JSON payload with:
    { "amount": <float>, "category": <str>, "type": <str>, "description": <str> }
    """
    data = request.get_json()

    if not data or 'amount' not in data or 'category' not in data or 'type' not in data:
        return jsonify({"error": "Missing required fields"}), 400
    if data['type'] not in ['income', 'expense']:
        return jsonify({"error": "Invalid transaction type"}), 400

    try:
        with database.get_db_connection() as conn:
            sql = """
                  INSERT INTO transactions (amount, category, transaction_type, description, timestamp)
                  VALUES (?, ?, ?, ?, ?) \
                  """
            conn.execute(sql, (
                data['amount'],
                data['category'],
                data['type'],
                data.get('description', ""),
                datetime.datetime.now()
            ))
            conn.commit()

            new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

            return jsonify({
                "message": "Transaction added successfully",
                "id": new_id
            }), 201

    except sqlite3.Error as e:
        return jsonify({"error": f"Database error: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"An error occurred: {e}"}), 500


@app.route('/transactions', methods=['GET'])
def list_transactions():
    """Endpoint to get all transactions."""
    try:
        with database.get_db_connection() as conn:
            sql = "SELECT * FROM transactions ORDER BY timestamp DESC"
            cursor = conn.execute(sql)
            rows = cursor.fetchall()

            transactions = [dict(row) for row in rows]

            return jsonify(transactions)

    except sqlite3.Error as e:
        return jsonify({"error": f"Database error: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"An error occurred: {e}"}), 500


# --- Run the App ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)