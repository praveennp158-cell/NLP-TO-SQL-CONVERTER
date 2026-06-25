import sqlite3


def get_schema(db_path):
    """
    Reads the SQLite database structure and returns it as a
    human-readable text block that can be fed into the LLM prompt.
    """

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    )
    tables = [row[0] for row in cursor.fetchall()]

    schema_text = ""

    for table in tables:
        schema_text += f"Table: {table}\n"

        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()

        for column in columns:
            column_name = column[1]
            column_type = column[2]
            schema_text += f"  - {column_name} ({column_type})\n"

        schema_text += "\n"

    conn.close()

    return schema_text
