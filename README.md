---

# NaturalSQL – Chat with Your Database

NaturalSQL is an AI-powered application that allows users to interact with databases and CSV files using **natural language**. Instead of writing SQL manually, users can ask questions in plain English, and the system automatically generates SQL queries, executes them, and returns results with explanations.

---

## Features

* Ask questions in natural language
* Automatic **SQL query generation using Claude AI**
* Supports **CSV and SQLite database uploads**
* Built-in **SQL Editor** for manual queries
* **Schema Viewer** to explore tables and columns
* Clean and interactive UI

---

## Tech Stack

* Python, FastAPI
* SQLite
* Pandas
* Anthropic Claude API
* HTML, CSS, JavaScript

---

##  Model Used

* **Claude Sonnet 4.5 (Anthropic API)** for:

  * SQL query generation
  * Result explanation in plain English

---

##  How It Works

1. Upload CSV or database
2. System reads schema (tables, columns, sample data)
3. AI generates SQL query
4. Query is executed
5. Results are explained clearly

---

##  Output

### Chat Output
<img width="1909" height="908" alt="image" src="https://github.com/user-attachments/assets/a4ca2769-f53a-4ffa-aac8-21e37b597139" />

* User question in natural language
* Generated SQL query
* Query results (table format)
* AI-generated explanation

### SQL Editor Output
<img width="1914" height="888" alt="image" src="https://github.com/user-attachments/assets/259a74fe-2c35-4fdf-8d25-f99a60707b35" />

* Execute custom SQL queries
* Displays results or affected rows

### Schema Output
<img width="1908" height="917" alt="image" src="https://github.com/user-attachments/assets/17f4b6fd-76f1-41c6-9323-62fec7864971" />

* Tables and column details
* Data types and row counts
* Sample data preview

---

## Run the Project

```bash
python -m venv venv
venv\Scripts\activate
pip install --prefer-binary -r requirements.txt
$env:ANTHROPIC_API_KEY="your-api-key"
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Open: [http://localhost:8000](http://localhost:8000)

---

## Notes

* The project uses **Claude Sonnet 4.5 (Anthropic API)**
* Make sure your API key is valid and active
* Ensure all dependencies are installed properly
* Can be extended to support OpenAI or local LLMs

---

## Purpose

To simplify data analysis by enabling users to query databases using **plain English instead of SQL**, making it accessible for everyone.

---
