import streamlit as st
import pandas as pd
import plotly.express as px

from modules.database import (
    init_db, add_assessment, get_subjects, delete_subject,
    add_exam, get_exams, update_exam_status, delete_exam,
    add_study_session, get_study_sessions, update_session_status
)
from modules.analytics import calculate_average, get_performance_label, get_weak_subjects
from modules.planner import generate_study_plan
from modules.interpreter import evaluate_command, HELP_TEXT

st.set_page_config(page_title="Smart Student Planner", page_icon="🎓", layout="wide")
init_db()

st.title("🎓 Smart Student Performance & Study Planner")
st.caption("Understand your academic performance and turn it into a practical study plan.")

pages = [
    "Dashboard",
    "Performance Analyzer",
    "Smart Study Planner",
    "Exam & Task Manager",
    "Mini-Interpreter",
]
page = st.sidebar.radio("Navigate", pages)
st.sidebar.info("Your data is stored locally in an SQLite database.")

subjects = get_subjects()
exams = get_exams()

if page == "Dashboard":
    st.header("Dashboard")
    if not subjects:
        st.info("Start by adding subjects and marks in Performance Analyzer.")
    averages = [row["average"] for row in subjects]
    overall = calculate_average(averages) if averages else 0
    upcoming = [e for e in exams if e["status"] != "Completed"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Overall average", f"{overall:.1f}%" if subjects else "—")
    c2.metric("Subjects tracked", len(subjects))
    c3.metric("Open exams/tasks", len(upcoming))

    if subjects:
        st.subheader("Subject performance")
        df = pd.DataFrame(subjects)
        fig = px.bar(df, x="name", y="average", color="average",
                     range_y=[0, 100], labels={"name": "Subject", "average": "Average (%)"})
        st.plotly_chart(fig, use_container_width=True)
        weak = get_weak_subjects(subjects)
        if weak:
            st.warning("Subjects needing attention: " + ", ".join(s["name"] for s in weak))
        else:
            st.success("No subjects are currently below the 60% support threshold.")
    if upcoming:
        st.subheader("Upcoming items")
        st.dataframe(pd.DataFrame(upcoming)[["title", "kind", "due_date", "status"]], use_container_width=True)


elif page == "Performance Analyzer":
    st.header("My Performance Analyzer")
    st.write("Add each quiz, assignment or exam separately. Your subject average updates automatically.")

    existing_subjects = get_subjects()
    subject_names = [s["name"] for s in existing_subjects]
    with st.form("assessment_form", clear_on_submit=True):
        subject_name = st.text_input("Subject name", placeholder="e.g. Mathematics")
        assessment_title = st.text_input("Assessment name", placeholder="e.g. Quiz 1")
        mark = st.number_input("Mark (%)", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
        submitted = st.form_submit_button("Save assessment")
    if submitted:
        if not subject_name.strip() or not assessment_title.strip():
            st.error("Please enter both a subject name and an assessment name.")
        else:
            try:
                add_assessment(subject_name.strip(), assessment_title.strip(), mark)
                st.success(f"Saved {assessment_title} for {subject_name}.")
                st.rerun()
            except Exception as error:
                if "UNIQUE constraint failed" in str(error):
                    st.error("That assessment name already exists for this subject. Use a different name.")
                else:
                    st.error(f"Could not save the assessment: {error}")

    subjects = get_subjects()
    if subjects:
        st.subheader("My subject results")
        for subject in subjects:
            with st.expander(f"{subject['name']} — average: {subject['average']:.1f}%"):
                if subject["assessments"]:
                    assessment_df = pd.DataFrame(subject["assessments"])
                    assessment_df = assessment_df.rename(columns={"title": "Assessment", "mark": "Mark (%)"})
                    st.dataframe(assessment_df[["Assessment", "Mark (%)"]], use_container_width=True, hide_index=True)
                    st.metric("Current subject average", f"{subject['average']:.1f}%")
                else:
                    st.info("No assessments recorded for this subject yet.")

        summary_df = pd.DataFrame([
            {"Subject": s["name"], "Average (%)": s["average"],
             "Assessments recorded": len(s["assessments"]),
             "Performance": get_performance_label(s["average"])}
            for s in subjects if s["assessments"]
        ])
        if not summary_df.empty:
            st.subheader("Performance summary")
            st.dataframe(summary_df, use_container_width=True, hide_index=True)
            fig = px.bar(summary_df, x="Subject", y="Average (%)",
                         color="Performance", range_y=[0, 100])
            st.plotly_chart(fig, use_container_width=True)

        selected = st.selectbox(
            "Choose a subject to remove",
            [s["id"] for s in subjects],
            format_func=lambda sid: next(s["name"] for s in subjects if s["id"] == sid)
        )
        if st.button("Delete selected subject and its assessments"):
            delete_subject(selected)
            st.success("Subject and its assessments deleted.")
            st.rerun()
    else:
        st.info("No subjects added yet. Add your first assessment above.")

elif page == "Smart Study Planner":
    st.header("Smart Study Planner")
    st.write("The planner gives more study time to weaker subjects and subjects with nearer deadlines.")
    subjects = get_subjects()
    if not subjects:
        st.warning("Add subjects and marks first in Performance Analyzer.")
    else:
        hours = st.slider("Available study hours per week", min_value=1, max_value=40, value=10)
        plan = generate_study_plan(subjects, hours, exams)
        st.subheader("Suggested weekly allocation")
        st.dataframe(pd.DataFrame(plan), use_container_width=True)
        if plan:
            fig = px.pie(pd.DataFrame(plan), names="subject", values="hours",
                         title="Recommended study-hour distribution")
            st.plotly_chart(fig, use_container_width=True)
        st.caption("This is a rule-based recommendation, not a guarantee of academic results.")
        if st.button("Save suggested sessions"):
            for item in plan:
                add_study_session(item["subject"], item["hours"])
            st.success("Study sessions saved. You can track them below.")
            st.rerun()

    st.subheader("Study-session tracker")
    sessions = get_study_sessions()
    if sessions:
        for session in sessions:
            col1, col2, col3 = st.columns([3, 1, 1])
            col1.write(f"**{session['subject']}** — {session['hours']} hour(s)")
            col2.write(session["status"])
            if session["status"] != "Completed" and col3.button("Complete", key=f"done_{session['id']}"):
                update_session_status(session["id"], "Completed")
                st.rerun()
    else:
        st.info("No saved study sessions yet.")

elif page == "Exam & Task Manager":
    st.header("Exam & Task Manager")
    with st.form("exam_form", clear_on_submit=True):
        title = st.text_input("Exam or task title")
        kind = st.selectbox("Type", ["Exam", "Assignment", "Quiz", "Other"])
        due = st.date_input("Due date")
        submitted = st.form_submit_button("Add item")
    if submitted:
        if not title.strip():
            st.error("Please enter a title.")
        else:
            add_exam(title.strip(), kind, due.isoformat())
            st.success("Item added.")
            st.rerun()

    exams = get_exams()
    if exams:
        st.subheader("Your deadlines")
        query = st.text_input("Search by title")
        filtered = [e for e in exams if query.lower() in e["title"].lower()]
        for item in filtered:
            a, b, c, d = st.columns([3, 1, 2, 1])
            a.write(f"**{item['title']}**")
            b.write(item["kind"])
            c.write(f"{item['due_date']} · {item['status']}")
            if item["status"] != "Completed" and d.button("Complete", key=f"exam_{item['id']}"):
                update_exam_status(item["id"], "Completed")
                st.rerun()
        if not filtered:
            st.info("No matching items.")
    else:
        st.info("No exams or tasks added yet.")

elif page == "Mini-Interpreter":
    st.header("Student Performance Language (SPL) — Mini-Interpreter")
    st.write("Enter a command in the small language supported by this project.")
    st.code(HELP_TEXT, language="text")
    command = st.text_input("Enter command", placeholder="AVERAGE(80,70,90)")
    if st.button("Evaluate command"):
        result = evaluate_command(command)
        if result["ok"]:
            st.success(f"Result: {result['value']}")
        else:
            st.error(result["error"])
    st.caption("The interpreter validates command names and arguments. It does not execute arbitrary Python code.")
