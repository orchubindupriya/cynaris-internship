
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "crm_database.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create Customers table
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city TEXT,
    industry TEXT,
    signup_date TEXT
)
""")

# Create Leads table
cursor.execute("""
CREATE TABLE IF NOT EXISTS leads (
    lead_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    lead_source TEXT,
    lead_status TEXT,
    lead_value REAL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
""")

# Create Deals table
cursor.execute("""
CREATE TABLE IF NOT EXISTS deals (
    deal_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    deal_name TEXT,
    deal_amount REAL,
    deal_stage TEXT,
    close_date TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
""")

# Insert sample customers
customers = [
    (1, "Aarav Technologies", "Bengaluru", "IT", "2026-01-10"),
    (2, "Sunrise Healthcare", "Hyderabad", "Healthcare", "2026-02-15"),
    (3, "Green Energy Solutions", "Chennai", "Energy", "2026-03-20"),
    (4, "Bright Retail", "Mumbai", "Retail", "2026-04-05"),
    (5, "Digital World", "Pune", "IT", "2026-05-12"),
    (6, "Smart Finance", "Delhi", "Finance", "2026-06-18"),
    (7, "Global Logistics", "Bengaluru", "Logistics", "2026-07-22"),
    (8, "EduTech India", "Hyderabad", "Education", "2026-08-14"),
    (9, "Fresh Foods", "Chennai", "Food", "2026-09-09"),
    (10, "Cloud Systems", "Pune", "IT", "2026-10-11")
]

cursor.executemany("""
INSERT OR REPLACE INTO customers
VALUES (?, ?, ?, ?, ?)
""", customers)

# Insert sample leads
leads = [
    (1, 1, "Website", "Qualified", 500000),
    (2, 2, "Referral", "Converted", 750000),
    (3, 3, "Social Media", "New", 300000),
    (4, 4, "Website", "Lost", 200000),
    (5, 5, "Email", "Qualified", 450000),
    (6, 6, "Referral", "Converted", 900000),
    (7, 7, "Website", "Qualified", 600000),
    (8, 8, "Social Media", "New", 350000),
    (9, 9, "Email", "Lost", 250000),
    (10, 10, "Referral", "Converted", 800000)
]

cursor.executemany("""
INSERT OR REPLACE INTO leads
VALUES (?, ?, ?, ?, ?)
""", leads)

# Insert sample deals
deals = [
    (1, 1, "Software Contract", 500000, "Closed Won", "2026-11-01"),
    (2, 2, "Healthcare Platform", 750000, "Closed Won", "2026-11-05"),
    (3, 3, "Energy Dashboard", 300000, "Negotiation", "2026-11-10"),
    (4, 4, "Retail Analytics", 200000, "Closed Lost", "2026-11-12"),
    (5, 5, "Cloud Migration", 450000, "Proposal", "2026-11-15"),
    (6, 6, "Finance Automation", 900000, "Closed Won", "2026-11-18"),
    (7, 7, "Logistics Software", 600000, "Negotiation", "2026-11-20"),
    (8, 8, "Learning Platform", 350000, "Proposal", "2026-11-22"),
    (9, 9, "Food Management", 250000, "Closed Lost", "2026-11-25"),
    (10, 10, "Cloud Services", 800000, "Closed Won", "2026-11-28")
]

cursor.executemany("""
INSERT OR REPLACE INTO deals
VALUES (?, ?, ?, ?, ?, ?)
""", deals)

conn.commit()

print("CRM database created successfully!")
print("Database:", DB_PATH)

for table in ["customers", "leads", "deals"]:
    count = cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    print(f"{table}: {count} records")

conn.close()
