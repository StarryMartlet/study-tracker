"""Study Discipline Tracker — run with:  streamlit run app.py"""

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

import db

SUBJECTS = ["SQL", "Python", "Power BI", "Cyber Security", "English"]
WEEKLY_GOAL_MINUTES = 300  # 5 hours a week

st.set_page_config(page_title="Study Discipline Tracker", page_icon="📈", layout="wide")
db.init_db()


# ---------- helper: streaks ----------

def calculate_streaks(study_dates):
    """Return (current streak, best streak) in days from a list of 'YYYY-MM-DD' strings."""
    days = sorted({date.fromisoformat(d) for d in study_dates})
    if not days:
        return 0, 0

    # best streak: longest run of days that follow each other
    best = run = 1
    for previous, current in zip(days, days[1:]):
        run = run + 1 if current - previous == timedelta(days=1) else 1
        best = max(best, run)

    # current streak: count back from today (or yesterday if I haven't studied yet today)
    day_set = set(days)
    check = date.today() if date.today() in day_set else date.today() - timedelta(days=1)
    current = 0
    while check in day_set:
        current += 1
        check -= timedelta(days=1)

    return current, max(best, current)


# ---------- load data ----------

sessions = db.all_sessions()
per_day = db.minutes_per_day()
current_streak, best_streak = calculate_streaks(per_day["study_date"].tolist())

monday = date.today() - timedelta(days=date.today().weekday())
week_minutes = db.minutes_since(monday)
total_minutes = int(sessions["minutes"].sum()) if not sessions.empty else 0


# ---------- header + key numbers ----------

st.title("Karina's study discipline")
st.caption(date.today().strftime("%A, %d %B %Y") + " · every session lights a square")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Current streak", f"{current_streak} days")
col2.metric("This week", f"{week_minutes / 60:.1f} h", f"{week_minutes / WEEKLY_GOAL_MINUTES:.0%} of 5 h goal")
col3.metric("Total", f"{total_minutes / 60:.1f} h", f"{len(sessions)} sessions")
col4.metric("Best streak", f"{best_streak} days", f"{int(sessions['pushed_to_github'].sum()) if not sessions.empty else 0} GitHub pushes")


# ---------- log a session ----------

st.subheader("Log a session")
with st.form("new_session", clear_on_submit=True):
    a, b, c = st.columns(3)
    study_date = a.date_input("Date", value=date.today())
    subject = b.selectbox("Subject", SUBJECTS)
    minutes = c.number_input("Minutes", min_value=5, max_value=600, value=30, step=5)
    note = st.text_input("What I did", placeholder="e.g. practised SELECT and WHERE")
    pushed = st.checkbox("Pushed to GitHub")
    if st.form_submit_button("Add session", type="primary"):
        db.add_session(study_date, subject, int(minutes), note.strip(), pushed)
        st.rerun()


# ---------- heatmap: last 20 weeks ----------

st.subheader("Last 20 weeks")
start = monday - timedelta(weeks=19)
calendar = pd.DataFrame({"day": pd.date_range(start, date.today())})
calendar["key"] = calendar["day"].dt.strftime("%Y-%m-%d")
calendar = calendar.merge(per_day, how="left", left_on="key", right_on="study_date")
calendar["minutes"] = calendar["minutes"].fillna(0)
calendar["week"] = calendar["day"].dt.to_period("W-SUN").dt.start_time.dt.strftime("%d %b")
calendar["weekday"] = calendar["day"].dt.strftime("%a")

grid = calendar.pivot(index="weekday", columns="week", values="minutes")
grid = grid.reindex(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
grid = grid[calendar["week"].unique()]  # keep weeks in date order

heatmap = px.imshow(
    grid,
    color_continuous_scale=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    aspect="auto",
    labels={"color": "minutes"},
)
heatmap.update_traces(xgap=3, ygap=3)
heatmap.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), coloraxis_showscale=False)
st.plotly_chart(heatmap, width="stretch")


# ---------- charts ----------

left, right = st.columns(2)

with left:
    st.subheader("Last 14 days")
    recent = db.last_14_days_by_subject()
    if recent.empty:
        st.info("No sessions in the last 14 days yet.")
    else:
        chart = recent.pivot(index="study_date", columns="subject", values="minutes").fillna(0)
        st.bar_chart(chart, y_label="minutes")

with right:
    st.subheader("Time by subject")
    by_subject = db.minutes_per_subject()
    if by_subject.empty:
        st.info("No sessions yet. Log your first one above.")
    else:
        st.bar_chart(by_subject, x="subject", y="minutes", horizontal=True)


# ---------- materials ----------

st.subheader("Materials progress")
materials = db.all_materials()
for _, m in materials.iterrows():
    name_col, minus_col, plus_col, remove_col = st.columns([6, 1, 1, 1])
    name_col.progress(m["done"] / m["total"], text=f"**{m['name']}** — {m['done']} / {m['total']}")
    if minus_col.button("−", key=f"minus{m['id']}"):
        db.change_material(int(m["id"]), -1)
        st.rerun()
    if plus_col.button("+", key=f"plus{m['id']}"):
        db.change_material(int(m["id"]), 1)
        st.rerun()
    if remove_col.button("Remove", key=f"rm{m['id']}"):
        db.delete_material(int(m["id"]))
        st.rerun()

with st.form("new_material", clear_on_submit=True):
    a, b = st.columns([3, 1])
    material_name = a.text_input("Add your own material", placeholder="e.g. a course you're taking")
    material_total = b.number_input("Total parts", min_value=1, max_value=500, value=10)
    if st.form_submit_button("Add material") and material_name.strip():
        db.add_material(material_name.strip(), int(material_total))
        st.rerun()


# ---------- history + export ----------

st.subheader("Session history")
if sessions.empty:
    st.info("Your history will appear here.")
else:
    st.dataframe(sessions.drop(columns="id"), hide_index=True, width="stretch")

    with st.expander("Delete a session"):
        options = {f"{r.study_date} · {r.subject} · {r.minutes} min": r.id for r in sessions.itertuples()}
        choice = st.selectbox("Session", list(options))
        if st.button("Delete"):
            db.delete_session(int(options[choice]))
            st.rerun()

    st.download_button(
        "Download CSV for Power BI",
        sessions.to_csv(index=False).encode("utf-8"),
        file_name="study-log.csv",
        mime="text/csv",
    )
