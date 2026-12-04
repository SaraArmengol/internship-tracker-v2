# internship tracker - flask app
# run from the project folder (mysql + mongodb need to be running):
#   .venv/bin/python app/app.py
# then go to http://127.0.0.1:5002
from datetime import date, datetime

import pymysql
from flask import Flask, abort, flash, redirect, render_template, request

from db import change, insert, log_event, mongo, query, query_one

app = Flask(__name__)
app.secret_key = "local-only"  # flash() needs this

STATUSES = ["Applied", "Interview", "Offer", "Rejected"]
INTERVIEW_TYPES = ["Phone", "Technical", "Behavioral"]

# if a date filter is left empty we use these, so it means all dates
FIRST_DAY = "2000-01-01"
LAST_DAY = "2100-12-31"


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


@app.route("/postings/<int:posting_id>/apply", methods=["POST"])
def apply(posting_id):
    # apply = add a row to application
    try:
        application_id = insert("INSERT INTO application (posting_id) VALUES (%s)", (posting_id,))
    except pymysql.IntegrityError:
        # posting_id is UNIQUE so i cant apply twice
        flash("You have already applied to this posting.")
        return redirect("/postings")

    log_event(application_id, {"type": "applied"})  # first event on the timeline
    flash("Application added.")
    return redirect(f"/applications/{application_id}")


@app.route("/applications")
def applications():
    # my applications, filter by status and dates
    status = request.args.get("status", "")
    date_from = request.args.get("from", "")
    date_to = request.args.get("to", "")

    rows = query("""
        SELECT a.application_id, a.applied_on, a.status, p.title, p.location,
               c.name AS company, COUNT(i.interview_id) AS interviews
        FROM application a
        JOIN posting p ON p.posting_id = a.posting_id
        JOIN company c ON c.company_id = p.company_id
        LEFT JOIN interview i ON i.application_id = a.application_id
        WHERE (%s = '' OR a.status = %s)
          AND a.applied_on BETWEEN %s AND %s
        GROUP BY a.application_id, p.title, p.location, c.name
        ORDER BY a.applied_on DESC""",
        (status, status, date_from or FIRST_DAY, date_to or LAST_DAY))

    return render_template("applications.html", applications=rows, statuses=STATUSES,
                           status=status, date_from=date_from, date_to=date_to)


@app.route("/applications/<int:application_id>")
def application_detail(application_id):
    # page for one application: details, skills, interviews
    application = query_one("""
        SELECT a.application_id, a.applied_on, a.status, p.title, p.location,
               p.salary_per_hour, p.deadline, c.name AS company, c.industry
        FROM application a
        JOIN posting p ON p.posting_id = a.posting_id
        JOIN company c ON c.company_id = p.company_id
        WHERE a.application_id = %s""", (application_id,))
    if application is None:
        abort(404)

    skills = query("""
        SELECT s.name
        FROM application a
        JOIN posting_skill ps ON ps.posting_id = a.posting_id
        JOIN skill s ON s.skill_id = ps.skill_id
        WHERE a.application_id = %s
        ORDER BY s.name""", (application_id,))

    interviews = query("""
        SELECT interview_id, scheduled_on, round_number, interview_type
        FROM interview
        WHERE application_id = %s
        ORDER BY round_number""", (application_id,))

    # timeline from mongodb, newest first
    timeline = mongo.activity_log.find({"application_id": application_id}).sort("ts", -1)

    return render_template("application_detail.html", app_row=application, skills=skills,
                           interviews=interviews, timeline=list(timeline), statuses=STATUSES,
                           interview_types=INTERVIEW_TYPES, today=date.today())


@app.route("/applications/<int:application_id>/status", methods=["POST"])
def update_status(application_id):
    # change the status
    new_status = request.form["status"]
    if new_status not in STATUSES:
        abort(400)

    old = query_one("SELECT status FROM application WHERE application_id = %s", (application_id,))
    if old is None:
        abort(404)

    # only save it if it actually changed
    if old["status"] != new_status:
        change("UPDATE application SET status = %s WHERE application_id = %s",
               (new_status, application_id))
        log_event(application_id, {"type": "status_change", "from": old["status"], "to": new_status})
        flash("Status changed to " + new_status + ".")
    return redirect(f"/applications/{application_id}")


@app.route("/applications/<int:application_id>/interviews", methods=["POST"])
def add_interview(application_id):
    # add the next interview round
    # first interview also changes status from Applied to Interview
    interview_type = request.form["interview_type"]
    if interview_type not in INTERVIEW_TYPES:
        abort(400)
    try:
        scheduled_on = datetime.strptime(request.form["scheduled_on"], "%Y-%m-%d")
    except ValueError:
        flash("Pick a date for the interview.")
        return redirect(f"/applications/{application_id}")

    application = query_one("SELECT status FROM application WHERE application_id = %s",
                            (application_id,))
    if application is None:
        abort(404)

    # round = how many interviews there are already + 1
    count = query_one("SELECT COUNT(*) AS n FROM interview WHERE application_id = %s",
                      (application_id,))
    round_number = count["n"] + 1

    interview_id = insert("""
        INSERT INTO interview (application_id, scheduled_on, round_number, interview_type)
        VALUES (%s, %s, %s, %s)""", (application_id, scheduled_on, round_number, interview_type))
    log_event(application_id, {"type": "interview_scheduled", "interview_id": interview_id,
                               "round": round_number, "interview_type": interview_type,
                               "scheduled_on": scheduled_on})

    if application["status"] == "Applied":
        change("UPDATE application SET status = 'Interview' WHERE application_id = %s",
               (application_id,))
        log_event(application_id, {"type": "status_change", "from": "Applied", "to": "Interview"})

    flash("Round " + str(round_number) + " added.")
    return redirect(f"/applications/{application_id}")


@app.route("/applications/<int:application_id>/delete", methods=["POST"])
def delete_application(application_id):
    # delete an application (interviews get deleted too because of ON DELETE CASCADE)
    # and its timeline in mongodb, so both databases match
    deleted = change("DELETE FROM application WHERE application_id = %s", (application_id,))
    if deleted == 0:
        abort(404)

    mongo.activity_log.delete_many({"application_id": application_id})
    flash("Application deleted.")
    return redirect("/applications")


if __name__ == "__main__":
    app.run(debug=True, port=5002)  # 5002 so it doesnt clash with my first version (5001)
