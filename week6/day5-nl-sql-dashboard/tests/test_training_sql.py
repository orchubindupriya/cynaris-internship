
import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "crm_database.db"
EXAMPLES_PATH = BASE_DIR / "training_examples.json"

with open(EXAMPLES_PATH, "r", encoding="utf-8") as file:
    examples = json.load(file)

conn = sqlite3.connect(DB_PATH)

print("CRM SQL VALIDATION")
print("-" * 50)

for index, example in enumerate(examples, start=1):
    try:
        result = conn.execute(example["sql"]).fetchall()

        print(f"\nTest {index}: PASS")
        print("Question:", example["question"])
        print("Result:", result)

    except sqlite3.Error as error:
        print(f"\nTest {index}: FAIL")
        print("Error:", error)

conn.close()

print("\nTotal SQL examples tested:", len(examples))
