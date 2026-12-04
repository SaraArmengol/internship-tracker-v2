# internship tracker - flask app
# run from the project folder (mysql + mongodb need to be running):
#   .venv/bin/python app/app.py
# then go to http://127.0.0.1:5002
from datetime import date

from flask import Flask, redirect, render_template, request

from db import query

app = Flask(__name__)


@app.route("/")
def home():
    return redirect("/postings")


@app.route("/postings")
def postings():
    # all postings, with search and filters
    # what was picked in the form ("" = nothing picked)
    search = request.args.get("q", "")
    skill_id = request.args.get("skill", "")
    location = request.args.get("location", "")
    not_applied = request.args.get("not_applied", "")

    # one line per filter. if the filter is empty, %s = '' is true so it lets everything through
    rows = query("""
        SELECT p.posting_id, p.title, p.location, p.salary_per_hour, p.deadline,
               c.name AS company, a.application_id, a.status,
               GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ') AS skills
        FROM posting p
        JOIN company c ON c.company_id = p.company_id
        LEFT JOIN application a ON a.posting_id = p.posting_id
        LEFT JOIN posting_skill ps ON ps.posting_id = p.posting_id
        LEFT JOIN skill s ON s.skill_id = ps.skill_id
        WHERE (%s = '' OR p.title LIKE %s OR c.name LIKE %s)
          AND (%s = '' OR p.location = %s)
          AND (%s = '' OR p.posting_id IN (SELECT posting_id FROM posting_skill WHERE skill_id = %s))
          AND (%s = '' OR a.application_id IS NULL)
        GROUP BY p.posting_id, c.name, a.application_id, a.status
        ORDER BY p.deadline IS NULL, p.deadline DESC""",
        (search, "%" + search + "%", "%" + search + "%",
         location, location,
         skill_id, skill_id,
         not_applied))

    # options for the dropdowns
    skills = query("SELECT skill_id, name FROM skill ORDER BY name")
    locations = query("SELECT DISTINCT location FROM posting ORDER BY location")

    return render_template("postings.html", postings=rows, skills=skills, locations=locations,
                           today=date.today(), search=search, skill_id=skill_id,
                           location=location, not_applied=not_applied)


if __name__ == "__main__":
    app.run(debug=True, port=5002)  # 5002 so it doesnt clash with my first version (5001)
