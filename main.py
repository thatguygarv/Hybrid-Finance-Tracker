import datetime
import argparse
import json
import os

# --- Constants ---
TRANSACTIONS_FILE = "transactions.json"


# --- Class Definition ---
class Transaction:
    """Represents a single financial transaction (income or expense)."""

    def __init__(self, amount: float, category: str, transaction_type: str,
                 description: str = "", timestamp: datetime.datetime = None):
        if transaction_type not in ['income', 'expense']:
            raise ValueError("Transaction type must be 'income' or 'expense'")

        self.amount = abs(amount)
        self.category = category
        self.transaction_type = transaction_type
        self.description = description
        self.timestamp = timestamp or datetime.datetime.now()

    def __str__(self):
        """Provides a user-friendly string representation of the transaction."""
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {self.transaction_type.capitalize()}: ${self.amount:.2f} - {self.category} ({self.description or 'No description'})"

    def to_dict(self):
        """Converts the Transaction object into a dictionary for JSON serialization."""
        return {
            "amount": self.amount,
            "category": self.category,
            "transaction_type": self.transaction_type,
            "description": self.description,
            "timestamp": self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Creates a Transaction object from a dictionary."""
        try:
            timestamp = datetime.datetime.fromisoformat(data['timestamp'])
            return cls(
                amount=data['amount'],
                category=data['category'],
                transaction_type=data['transaction_type'],
                description=data.get('description', ""),
                timestamp=timestamp
            )
        except KeyError as e:
            print(f"Error loading transaction: missing data {e}")
            return None
        except Exception as e:
            print(f"Error processing transaction: {e}")
            return None


# --- File Handling Functions ---
def load_transactions():
    """Loads transactions from the JSON file and returns a list of Transaction objects."""
    if not os.path.exists(TRANSACTIONS_FILE):
        return []

    try:
        with open(TRANSACTIONS_FILE, 'r') as f:
            transactions_data = json.load(f)
            transactions = [Transaction.from_dict(item) for item in transactions_data]
            return [t for t in transactions if t is not None]

    except json.JSONDecodeError:
        print("Warning: transactions.json is corrupted or empty. Starting fresh.")
        return []
    except IOError as e:
        print(f"Error reading file: {e}")
        return []


def save_transactions(transactions: list):
    """Saves a list of Transaction objects to the JSON file."""
    try:
        transactions_data = [t.to_dict() for t in transactions]

        with open(TRANSACTIONS_FILE, 'w') as f:
            json.dump(transactions_data, f, indent=4)
    except IOError as e:
        print(f"Error writing to file: {e}")
    except TypeError as e:
        print(f"Error serializing transaction: {e}")


# --- Main Logic ---
def main():
    """Main function to handle command-line arguments."""
    parser = argparse.ArgumentParser(description="A simple command-line finance tracker.")
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    # 'add' command parser
    add_parser = subparsers.add_parser('add', help='Add a new transaction')
    add_parser.add_argument('--amount', type=float, required=True, help='The amount of the transaction.')
    add_parser.add_argument('--category', type=str, required=True, help='The category of the transaction.')
    add_parser.add_argument('--type', type=str, choices=['income', 'expense'], required=True,
                            help='The type of transaction.')
    add_parser.add_argument('--desc', type=str, default="", help='An optional description for the transaction.')

    list_parser = subparsers.add_parser('list', help='List all transactions')

    args = parser.parse_args()

    # --- Command Handling ---

    if args.command == 'add':
        transactions = load_transactions()

        new_transaction = Transaction(
            amount=args.amount,
            category=args.category,
            transaction_type=args.type,
            description=args.desc
        )

        transactions.append(new_transaction)

        save_transactions(transactions)

        print("Successfully added transaction:")
        print(new_transaction)

    elif args.command == 'list':
        transactions = load_transactions()

        if not transactions:
            print("No transactions found.")
            return

        print("--- All Transactions (Newest First) ---")
        for t in reversed(transactions):
            print(t)
        print("---------------------------------------")


if __name__ == "__main__":
    main()