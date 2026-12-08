# Smart Student Performance & Study Planner

A personal-student Python web application built with Streamlit and SQLite. One student records their own assessments and plans their own study.

## Features
1. Dashboard with overall average and subject chart.
2. Personal Performance Analyzer to save each quiz/assignment/exam mark separately, calculate subject averages and identify weak subjects.
3. Smart Study Planner that prioritizes lower-performing subjects and nearby matching exam deadlines.
4. Exam & Task Manager with search and completion tracking.
5. Student Performance Language (SPL) mini-interpreter.

## Technology
- Python
- Streamlit
- SQLite
- Pandas
- Plotly

## Run locally
1. Install Python 3.10 or newer.
2. Open this project folder in VS Code.
3. Create and activate a virtual environment (optional but recommended).
4. Install dependencies:

   `pip install -r requirements.txt`

5. Start the app:

   `streamlit run app.py`

6. Open the local address shown in the terminal (usually http://localhost:8501).

## Run tests
From the project folder:

`python -m unittest discover -s tests -v`

## Database
The SQLite database file `student_data.db` is created automatically the first time the app runs. Do not commit real student personal data to a public repository.

## SPL command examples
- `AVERAGE(80,70,90)`
- `PASS(65)`
- `ELIGIBLE(45,TRUE)`
- `GRADE(85)`

## Important
This is an educational prototype, not an official university grading or advising system. The study planner uses simple transparent rules and does not guarantee results.
