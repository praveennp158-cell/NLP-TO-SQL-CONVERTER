import sqlite3


def execute_query(sql_query, db_path):
    """
    Executes a validated SQL query against the SQLite database.
    Returns (column_names, rows) for SELECT queries,
    or ([], []) for INSERT/UPDATE queries.
    """

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(sql_query)

    if sql_query.upper().strip().startswith("SELECT"):

        rows = cursor.fetchall()

        column_names = [
            description[0]
            for description in cursor.description
        ]

        conn.close()

        return column_names, rows

    else:
        conn.commit()
        conn.close()

        return [], []
