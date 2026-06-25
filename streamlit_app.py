import streamlit as st
import pandas as pd
import os
import tempfile

from agent.schema_reader import get_schema
from agent.sql_generator import generate_sql
from agent.validator import classify_sql
from agent.executor import execute_query
from agent.explainer import explain_result
from agent.data_loader import convert_to_sqlite

st.set_page_config(
    page_title="NL to SQL Agent",
    page_icon="🗣️",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "database", "company.db")

st.markdown("""
<style>
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}
.badge-safe { background-color: #16653433; color: #4ADE80; border: 1px solid #4ADE80; }
.badge-confirm { background-color: #92400e33; color: #FBBF24; border: 1px solid #FBBF24; }
.badge-block { background-color: #7f1d1d33; color: #F87171; border: 1px solid #F87171; }
section[data-testid="stSidebar"] { border-right: 1px solid #1E293B; }
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

if "pending_sql" not in st.session_state:
    st.session_state.pending_sql = None

if "db_path" not in st.session_state:
    st.session_state.db_path = DEFAULT_DB_PATH

if "db_label" not in st.session_state:
    st.session_state.db_label = "company.db (sample)"

# ---------------------- Sidebar ----------------------
with st.sidebar:
    st.markdown("### 🗣️ NL → SQL Agent")
    st.caption("Powered by Llama 3.3-70B via Groq")
    st.divider()

    st.markdown("**📂 Your Data**")
    uploaded_file = st.file_uploader(
        "Upload CSV, Excel, or SQLite",
        type=["csv", "xlsx", "xls", "db", "sqlite", "sqlite3"],
        help="CSV and Excel are converted automatically — no SQL or database knowledge needed."
    )

    if uploaded_file is not None:
        file_ext = uploaded_file.name.split(".")[-1].lower()

        if file_ext in ("db", "sqlite", "sqlite3"):
            temp_path = os.path.join(tempfile.gettempdir(), uploaded_file.name)
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
        else:
            with st.spinner("Converting your file into a queryable database..."):
                temp_path = convert_to_sqlite(uploaded_file)

        if st.session_state.db_path != temp_path:
            st.session_state.db_path = temp_path
            st.session_state.db_label = uploaded_file.name
            st.session_state.history = []
            st.session_state.pending_sql = None
            st.rerun()

    if st.button("↩️ Reset to sample database"):
        st.session_state.db_path = DEFAULT_DB_PATH
        st.session_state.db_label = "company.db (sample)"
        st.session_state.history = []
        st.session_state.pending_sql = None
        st.rerun()

    st.caption(f"Active dataset: **{st.session_state.db_label}**")

    st.divider()

    st.markdown("**📋 Schema**")
    try:
        st.text(get_schema(st.session_state.db_path))
    except Exception as e:
        st.error(f"Could not read schema: {e}")

    st.divider()

    st.markdown("**🕘 Query History**")
    if not st.session_state.history:
        st.caption("No queries yet.")
    else:
        for item in reversed(st.session_state.history[-10:]):
            badge_class = {
                "SAFE": "badge-safe",
                "CONFIRM": "badge-confirm",
                "BLOCK": "badge-block"
            }[item["classification"]]

            st.markdown(
                f"<span class='badge {badge_class}'>{item['classification']}</span> "
                f"&nbsp; {item['query']}",
                unsafe_allow_html=True
            )

    st.divider()
    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()

DB_PATH = st.session_state.db_path

# ---------------------- Main panel ----------------------
st.title("Ask your data a question")
st.caption("Upload a spreadsheet or database, then ask questions in plain English — no SQL needed.")

for item in st.session_state.history:
    with st.chat_message("user"):
        st.write(item["query"])

    with st.chat_message("assistant"):
        st.code(item["sql"], language="sql")

        badge_class = {
            "SAFE": "badge-safe",
            "CONFIRM": "badge-confirm",
            "BLOCK": "badge-block"
        }[item["classification"]]
        st.markdown(
            f"<span class='badge {badge_class}'>{item['classification']}</span>",
            unsafe_allow_html=True
        )

        if item["classification"] == "SAFE" and item.get("rows"):
            df = pd.DataFrame(item["rows"], columns=item["columns"])
            st.dataframe(df, use_container_width=True)
            if item.get("explanation"):
                st.success(item["explanation"])
        elif item["classification"] == "SAFE":
            st.info("Query ran successfully but returned no rows.")
        elif item["classification"] == "BLOCK":
            st.error("This query was blocked — it could modify or delete data.")

user_query = st.chat_input("Ask a question about the data...")

if user_query:
    sql_query = generate_sql(user_query, DB_PATH)
    classification = classify_sql(sql_query)

    record = {
        "query": user_query,
        "sql": sql_query,
        "classification": classification,
        "columns": [],
        "rows": [],
        "explanation": None
    }

    if classification == "SAFE":
        columns, rows = execute_query(sql_query, DB_PATH)
        record["columns"] = columns
        record["rows"] = rows
        if rows:
            record["explanation"] = explain_result(user_query, columns, rows)

    elif classification == "CONFIRM":
        st.session_state.pending_sql = sql_query

    st.session_state.history.append(record)
    st.rerun()

# ---------------------- Confirm / Cancel banner ----------------------
if st.session_state.pending_sql:
    st.warning("⚠️ This query will modify the database. Confirm to proceed.")
    st.code(st.session_state.pending_sql, language="sql")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Confirm Execution", use_container_width=True):
            execute_query(st.session_state.pending_sql, DB_PATH)
            st.session_state.pending_sql = None
            st.rerun()
    with col2:
        if st.button("❌ Cancel", use_container_width=True):
            st.session_state.pending_sql = None
            st.rerun()