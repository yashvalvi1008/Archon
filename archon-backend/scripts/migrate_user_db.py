import sqlite3

def run():
    conn = sqlite3.connect('../archon_backup.db')
    cursor = conn.cursor()

    columns_to_add = [
        ("db_host", "VARCHAR(255)"),
        ("db_port", "INTEGER"),
        ("db_user", "VARCHAR(255)"),
        ("db_password", "VARCHAR(255)")
    ]

    for col_name, col_type in columns_to_add:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type};")
            print(f"Added column {col_name} successfully.")
        except sqlite3.OperationalError as e:
            print(f"Column {col_name} already exists or error: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    run()
