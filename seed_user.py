from werkzeug.security import generate_password_hash
from db import get_connection

conn = get_connection()
cur = conn.cursor()

# Two house parents (one per sample residence) and one maintenance account.
# These are made-up demo accounts for the portfolio.
accounts = [
    ("EMathebula@cput.ac.za", "demo1234", "Paps Mathebula", "house_parent", "Freedom Square 1"),
    ("EMkhacani@cput.ac.za", "demo1234", "Paps Mkhacani", "house_parent", "Freedom Square 2"),
    ("maint1", "demo1234", "Maintenance Team", "maintenance", None),
]

for username, password, full_name, role, residence in accounts:
    residence_id = None
    if residence:
        cur.execute("SELECT residence_id FROM residences WHERE name = %s", (residence,))
        residence_id = cur.fetchone()[0]

    cur.execute(
        """
        INSERT INTO users (username, password_hash, full_name, role, residence_id)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (username) DO NOTHING
        """,
        (username, generate_password_hash(password), full_name, role, residence_id),
    )

conn.commit()
print("Sample accounts created")
cur.close()
conn.close()