# internship tracker - flask app
# run from the project folder (mysql + mongodb need to be running):
#   .venv/bin/python app/app.py
# then go to http://127.0.0.1:5002
from datetime import date

from flask import Flask, redirect, render_template

from db import query

app = Flask(__name__)


@app.route("/")
def home():
    return redirect("/postings")


@app.route("/postings")
def postings():
    # all postings + company, skills, and my status if i applied
    rows = query("""
        SELECT p.posting_id, p.title, p.location, p.salary_per_hour, p.deadline,
               c.name AS company, a.application_id, a.status,
               GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ') AS skills
        FROM posting p
        JOIN company c ON c.company_id = p.company_id
        LEFT JOIN application a ON a.posting_id = p.posting_id
        LEFT JOIN posting_skill ps ON ps.posting_id = p.posting_id
        LEFT JOIN skill s ON s.skill_id = ps.skill_id
        GROUP BY p.posting_id, c.name, a.application_id, a.status
        ORDER BY p.deadline IS NULL, p.deadline DESC""")

    return render_template("postings.html", postings=rows, today=date.today())


if __name__ == "__main__":
    app.run(debug=True, port=5002)  # 5002 so it doesnt clash with my first version (5001)
