from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sqlite3, pandas as pd, anthropic
import os, shutil, json, re

app = FastAPI(title="NaturalSQL")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DB_DIR    = "./databases"
META_FILE = "./db_meta.json"
os.makedirs(DB_DIR, exist_ok=True)

client = anthropic.Anthropic()

# ── Meta helpers ──────────────────────────────────────────
def load_meta() -> dict:
    if os.path.exists(META_FILE):
        with open(META_FILE) as f: return json.load(f)
    return {}

def save_meta(m: dict):
    with open(META_FILE, "w") as f: json.dump(m, f)

def get_db_tables(path: str) -> list:
    conn = sqlite3.connect(path)
    cur  = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    conn.close()
    return tables

def get_full_schema(path: str) -> str:
    """Build a schema string for Claude to understand the DB."""
    conn = sqlite3.connect(path)
    cur  = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    schema_parts = []
    for t in tables:
        cur.execute(f"PRAGMA table_info(\"{t}\")")
        cols = cur.fetchall()
        cur.execute(f"SELECT COUNT(*) FROM \"{t}\"")
        count = cur.fetchone()[0]
        col_defs = ", ".join([f"{c[1]} {c[2]}" for c in cols])
        # Sample rows
        try:
            df = pd.read_sql_query(f"SELECT * FROM \"{t}\" LIMIT 3", conn)
            sample = df.fillna("").to_string(index=False)
        except:
            sample = "(no preview)"
        schema_parts.append(
            f"Table: {t} ({count} rows)\nColumns: {col_defs}\nSample:\n{sample}"
        )
    conn.close()
    return "\n\n".join(schema_parts)

def get_table_info(path: str, table: str) -> dict:
    conn = sqlite3.connect(path)
    df   = pd.read_sql_query(f"SELECT * FROM \"{table}\" LIMIT 5", conn)
    cur  = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM \"{table}\"")
    count = cur.fetchone()[0]
    cur.execute(f"PRAGMA table_info(\"{table}\")")
    cols = [{"name": r[1], "type": r[2]} for r in cur.fetchall()]
    conn.close()
    return {"columns": cols, "row_count": count,
            "preview": df.fillna("").to_dict(orient="records")}

def extract_sql(text: str) -> str | None:
    """Extract SQL from Claude's response."""
    # Match ```sql ... ``` blocks
    m = re.search(r"```sql\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if m: return m.group(1).strip()
    # Match ``` ... ``` blocks
    m = re.search(r"```\s*(SELECT|WITH|INSERT|UPDATE|DELETE.*?)```", text, re.DOTALL | re.IGNORECASE)
    if m: return m.group(1).strip()
    # Match raw SELECT statements
    m = re.search(r"(SELECT\s+.+?;)", text, re.DOTALL | re.IGNORECASE)
    if m: return m.group(1).strip()
    return None

def run_sql(db_path: str, sql: str):
    conn = sqlite3.connect(db_path)
    df   = pd.read_sql_query(sql, conn)
    conn.close()
    return df.fillna("").to_dict(orient="records"), list(df.columns)

# ── Models ────────────────────────────────────────────────
class QueryRequest(BaseModel):
    question: str
    db_name: str

class RunSQLRequest(BaseModel):
    sql: str
    db_name: str

# ── Upload CSV ────────────────────────────────────────────
@app.post("/upload/csv")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files supported.")
    db_name = re.sub(r'\W+', '_', os.path.splitext(file.filename)[0]) + ".db"
    db_path = os.path.join(DB_DIR, db_name)
    tmp = os.path.join(DB_DIR, "_tmp_" + file.filename)
    with open(tmp, "wb") as f: shutil.copyfileobj(file.file, f)
    try:
        df = pd.read_csv(tmp)
        df.columns = [re.sub(r'\W+', '_', c).strip('_') for c in df.columns]
        table_name = re.sub(r'\W+', '_', os.path.splitext(file.filename)[0]).strip('_')
        conn = sqlite3.connect(db_path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
        os.remove(tmp)
    except Exception as e:
        raise HTTPException(400, f"Could not parse CSV: {e}")
    tables = get_db_tables(db_path)
    meta = load_meta()
    meta[db_name] = {"type": "csv", "tables": tables, "source": file.filename}
    save_meta(meta)
    return {"db_name": db_name, "tables": tables, "rows": len(df), "columns": list(df.columns)}

# ── Upload SQLite ─────────────────────────────────────────
@app.post("/upload/sqlite")
async def upload_sqlite(file: UploadFile = File(...)):
    if not file.filename.endswith((".db", ".sqlite", ".sqlite3")):
        raise HTTPException(400, "Only .db/.sqlite files supported.")
    db_path = os.path.join(DB_DIR, file.filename)
    with open(db_path, "wb") as f: shutil.copyfileobj(file.file, f)
    try:
        tables = get_db_tables(db_path)
    except Exception as e:
        raise HTTPException(400, f"Invalid SQLite file: {e}")
    meta = load_meta()
    meta[file.filename] = {"type": "sqlite", "tables": tables, "source": file.filename}
    save_meta(meta)
    return {"db_name": file.filename, "tables": tables}

# ── List databases ────────────────────────────────────────
@app.get("/databases")
async def list_databases():
    return load_meta()

# ── Table info ────────────────────────────────────────────
@app.get("/databases/{db_name}/tables")
async def list_tables(db_name: str):
    db_path = os.path.join(DB_DIR, db_name)
    if not os.path.exists(db_path):
        raise HTTPException(404, "Database not found")
    tables = get_db_tables(db_path)
    return {t: get_table_info(db_path, t) for t in tables}

# ── Natural language → SQL → Answer ──────────────────────
@app.post("/query")
async def query(req: QueryRequest):
    db_path = os.path.join(DB_DIR, req.db_name)
    if not os.path.exists(db_path):
        raise HTTPException(404, "Database not found.")
    try:
        schema = get_full_schema(db_path)

        # Step 1: Ask Claude to write SQL
        sql_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": f"""You are an expert SQLite query writer.

Database schema:
{schema}

Write a SQLite SQL query to answer this question: {req.question}

Rules:
- Output ONLY the SQL query inside ```sql ``` code block
- Use correct SQLite syntax
- Do not explain, just write the query"""}]
        )
        sql_text = sql_response.content[0].text
        sql_used = extract_sql(sql_text)

        # Step 2: Run the SQL
        raw_results = None
        result_str  = ""
        if sql_used:
            try:
                rows, cols = run_sql(db_path, sql_used)
                raw_results = rows
                if rows:
                    df_str = pd.DataFrame(rows).to_string(index=False)
                    result_str = f"\nQuery results:\n{df_str}"
                else:
                    result_str = "\nQuery returned no results."
            except Exception as e:
                result_str = f"\nSQL execution error: {e}"

        # Step 3: Ask Claude to explain the results
        explain_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": f"""Question: {req.question}

SQL used: {sql_used or 'none'}
{result_str}

Give a clear, concise answer to the question based on these results. Be direct and specific."""}]
        )
        answer = explain_response.content[0].text

        return {"answer": answer, "sql": sql_used,
                "results": raw_results, "steps": 2}

    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

# ── Manual SQL ────────────────────────────────────────────
@app.post("/execute")
async def execute_sql(req: RunSQLRequest):
    db_path = os.path.join(DB_DIR, req.db_name)
    if not os.path.exists(db_path):
        raise HTTPException(404, "Database not found")
    try:
        conn = sqlite3.connect(db_path)
        sql  = req.sql.strip()
        if sql.upper().startswith(("SELECT","WITH","PRAGMA")):
            df = pd.read_sql_query(sql, conn)
            conn.close()
            return {"results": df.fillna("").to_dict(orient="records"),
                    "columns": list(df.columns), "rows": len(df)}
        else:
            cur = conn.cursor()
            cur.execute(sql); conn.commit(); conn.close()
            return {"results": [], "columns": [], "rows": cur.rowcount,
                    "message": f"{cur.rowcount} rows affected"}
    except Exception as e:
        raise HTTPException(400, f"SQL Error: {str(e)}")

# ── Delete DB ─────────────────────────────────────────────
@app.delete("/databases/{db_name}")
async def delete_database(db_name: str):
    db_path = os.path.join(DB_DIR, db_name)
    meta = load_meta()
    if db_name not in meta:
        raise HTTPException(404, "Not found")
    if os.path.exists(db_path): os.remove(db_path)
    del meta[db_name]; save_meta(meta)
    return {"message": f"Deleted '{db_name}'"}

app.mount("/", StaticFiles(directory="static", html=True), name="static")
