# Study Discipline Tracker

A small Python app I use to keep my study routine consistent while working and studying BSc (Hons) Computing & IT at The Open University.

Built with **Python**, **SQL (SQLite)** and **Streamlit**. Data can be exported to **CSV** for analysis in **Power BI**.

## Features

- Log study sessions: date, subject, minutes, notes, and whether I pushed work to GitHub
- Current and best streak, weekly goal progress, total hours
- 20-week activity heatmap
- Minutes per day for the last 14 days, by subject
- Time by subject
- Progress bars for the materials I'm working through
- Download all sessions as CSV for Power BI

## How it works

| File | What it does |
|---|---|
| `schema.sql` | Creates the two tables: `sessions` and `materials` |
| `db.py` | All database work: inserts, updates and SQL queries (`GROUP BY`, `SUM`, `WHERE`) |
| `app.py` | The Streamlit interface: forms, metrics and charts |

Example query from `db.py` — total minutes per subject:

```sql
SELECT subject, SUM(minutes) AS minutes
FROM sessions
GROUP BY subject
ORDER BY minutes DESC;
```

## Run it locally

```bash
git clone https://github.com/StarryMartlet/study-tracker.git
cd study-tracker
pip install -r requirements.txt
streamlit run app.py
```

The database file `study.db` is created automatically on first run and is not committed to the repo.

## Next

- Build a Power BI dashboard from the exported CSV
- Add a weekly summary view
