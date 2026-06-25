import pandas as pd
import sqlite3
import os
import re
import tempfile


def convert_to_sqlite(uploaded_file):
    """
    Converts an uploaded CSV or Excel file into a temporary SQLite
    database so non-technical users never have to provide a .db file
    themselves. Each Excel sheet becomes its own table.

    Returns the path to the resulting SQLite database.
    """

    file_name = uploaded_file.name
    file_ext = file_name.split(".")[-1].lower()

    base_name = os.path.splitext(file_name)[0]
    safe_base_name = re.sub(r'[^a-zA-Z0-9_]', '_', base_name).lower()

    temp_db_path = os.path.join(
        tempfile.gettempdir(),
        f"{safe_base_name}_converted.db"
    )

    # Remove any stale database left over from a previous upload
    # with the same file name, so old tables don't linger.
    if os.path.exists(temp_db_path):
        os.remove(temp_db_path)

    conn = sqlite3.connect(temp_db_path)

    if file_ext == "csv":
        df = pd.read_csv(uploaded_file)
        df.to_sql(safe_base_name, conn, if_exists="replace", index=False)

    elif file_ext in ("xlsx", "xls"):
        sheets = pd.read_excel(uploaded_file, sheet_name=None)

        for sheet_name, df in sheets.items():
            table_name = re.sub(r'[^a-zA-Z0-9_]', '_', sheet_name).lower()
            df.to_sql(table_name, conn, if_exists="replace", index=False)

    conn.close()

    return temp_db_path
