# Natural Language to SQL Agent

A Streamlit app that lets users query a SQLite database using plain English.
It uses the Groq API (Llama 3.3-70B Versatile) to convert questions into SQL,
validates the SQL for safety, executes it, and explains the results in
plain English.

## How it works

```
streamlit_app.py
      ↓
schema_reader.py   -> reads table/column structure from the database
      ↓
sql_generator.py   -> converts the user's question into SQL using Groq/Llama
      ↓
validator.py       -> classifies the SQL as SAFE / CONFIRM / BLOCK
      ↓
executor.py        -> runs the SQL against the SQLite database
      ↓
explainer.py       -> turns the raw result into a plain-English summary
```

- **SAFE** (SELECT) queries run automatically.
- **CONFIRM** (INSERT, UPDATE) queries require the user to click a confirm button.
- **BLOCK** (DELETE, DROP, ALTER, TRUNCATE, CREATE) queries are never executed.

## Project structure

```
nl2sql-agent/
├── streamlit_app.py
├── agent/
│   ├── __init__.py
│   ├── schema_reader.py
│   ├── sql_generator.py
│   ├── validator.py
│   ├── executor.py
│   └── explainer.py
├── database/
│   └── company.db
├── requirements.txt
├── .env.example
├── .gitignore
└── Procfile
```

## Setup (local)

1. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate        (Windows)
   source venv/bin/activate     (Mac/Linux)
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Get a free API key from https://console.groq.com/keys

4. Copy `.env.example` to `.env` and add your key:
   ```
   GROQ_API_KEY=your_actual_key_here
   ```

5. Run the app:
   ```
   streamlit run streamlit_app.py
   ```

## Deploying on Render

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0`
- Add `GROQ_API_KEY` as an environment variable in the Render dashboard.

## Sample questions to try

- "Show all employees"
- "Show employees earning above 70000"
- "Which department has the highest paid employee?"
- "List all departments"
