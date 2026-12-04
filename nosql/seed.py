# sample data for mongodb: interview notes + activity log
# run it after the mysql sample data, because the activity log uses the applications in mysql
# running it again starts over (it empties both collections first)
#   .venv/bin/python nosql/seed.py
import os
from datetime import datetime, timedelta

import pymysql
from dotenv import load_dotenv
from pymongo import MongoClient

# get the settings from .env
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

mongo = MongoClient(os.getenv("MONGO_URI"))[os.getenv("MONGO_DATABASE")]
connection = pymysql.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT")),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE"),
    cursorclass=pymysql.cursors.DictCursor,
)


# 1. interview notes - one document per past interview
# the ids match sql/02_seed.sql
# the notes dont all have the same fields (questions, coding problem, take-home, salary...)
# thats why they go in mongodb and not in a mysql table
notes = [
    {"interview_id": 1, "application_id": 2, "company_id": 6,
     "written_at": datetime(2026, 9, 22, 20), "rating": 3,
     "tags": ["recruiter-screen", "behavioral"],
     "questions": ["Why risk analysis?", "Walk me through your resume"],
     "tips": "Have a clear story for why finance."},
    {"interview_id": 2, "application_id": 3, "company_id": 3,
     "written_at": datetime(2026, 9, 25, 20), "rating": 4,
     "tags": ["recruiter-screen", "statistics"],
     "questions": ["What is a p-value?", "Favorite class and why"]},
    {"interview_id": 3, "application_id": 3, "company_id": 3,
     "written_at": datetime(2026, 10, 6, 20), "rating": 2,
     "tags": ["python", "statistics", "data-structures"],
     "coding_problem": {"title": "Rolling average of stock prices", "language": "Python", "solved": False},
     "tips": "Practice sliding-window problems."},
    {"interview_id": 4, "application_id": 4, "company_id": 10,
     "written_at": datetime(2026, 9, 29, 20), "rating": 5,
     "tags": ["recruiter-screen", "aws"],
     "questions": ["Have you used any cloud services?"],
     "interviewers": ["Recruiter"]},
    {"interview_id": 5, "application_id": 4, "company_id": 10,
     "written_at": datetime(2026, 10, 9, 20), "rating": 4,
     "tags": ["python", "aws", "system-design"],
     "coding_problem": {"title": "Design a URL shortener", "language": "Python", "solved": True},
     "questions": ["How would you scale the database?"]},
    {"interview_id": 6, "application_id": 4, "company_id": 10,
     "written_at": datetime(2026, 10, 20, 20), "rating": 5,
     "tags": ["behavioral"],
     "questions": ["Tell me about a team conflict", "A time you missed a deadline"],
     "salary_discussed": {"hourly": 46, "housing_stipend": True}},
    {"interview_id": 7, "application_id": 5, "company_id": 5,
     "written_at": datetime(2026, 10, 2, 20), "rating": 2,
     "tags": ["data-structures", "c++"],
     "coding_problem": {"title": "Shortest path on a grid", "language": "C++", "solved": False},
     "tips": "Review BFS and Dijkstra."},
    {"interview_id": 8, "application_id": 6, "company_id": 1,
     "written_at": datetime(2026, 10, 7, 20), "rating": 4,
     "tags": ["recruiter-screen", "sql"],
     "questions": ["Rate your SQL from 1 to 10"]},
    {"interview_id": 9, "application_id": 6, "company_id": 1,
     "written_at": datetime(2026, 10, 21, 20), "rating": 5,
     "tags": ["behavioral", "sql", "resume"],
     "questions": ["Explain a dashboard you built", "Who was your audience?"],
     "interviewers": ["Analytics manager", "Senior analyst"]},
    {"interview_id": 10, "application_id": 7, "company_id": 3,
     "written_at": datetime(2026, 10, 13, 20), "rating": 4,
     "tags": ["recruiter-screen", "behavioral"],
     "questions": ["Why New York?"]},
    {"interview_id": 12, "application_id": 10, "company_id": 8,
     "written_at": datetime(2026, 10, 28, 20), "rating": 3,
     "tags": ["react", "take-home"],
     "take_home": {"task": "Build a filterable product list", "hours_spent": 5},
     "tips": "They cared about accessibility."},
    {"interview_id": 13, "application_id": 11, "company_id": 10,
     "written_at": datetime(2026, 10, 30, 20), "rating": 3,
     "tags": ["recruiter-screen", "sql"],
     "questions": ["What is an index?", "When would you denormalize?"]},
    {"interview_id": 14, "application_id": 12, "company_id": 1,
     "written_at": datetime(2026, 11, 4, 20), "rating": 4,
     "tags": ["recruiter-screen", "behavioral"],
     "questions": ["What project are you proudest of?"]},
    {"interview_id": 15, "application_id": 12, "company_id": 1,
     "written_at": datetime(2026, 11, 18, 20), "rating": 4,
     "tags": ["sql", "data-structures", "python"],
     "coding_problem": {"title": "Top 3 customers per region", "language": "SQL", "solved": True},
     "tips": "Window functions came up again."},
    {"interview_id": 16, "application_id": 15, "company_id": 5,
     "written_at": datetime(2026, 11, 13, 20), "rating": 4,
     "tags": ["recruiter-screen", "python", "statistics"],
     "questions": ["Explain overfitting to a non-technical person"]},
]

# interviews that have a note (for the "note_added" events)
interviews_with_notes = []
for note in notes:
    interviews_with_notes.append(note["interview_id"])


# 2. activity log - a timeline of events for each application in mysql
# rules i used to make it:
#   - "applied" on the day i applied
#   - each interview: "interview_scheduled" a week before, and "note_added" that night if it has a note
#   - first interview changes the status from Applied to Interview
#   - Offer / Rejected: final status change 5 days after the last interview
#     (or 10 days after applying if there were no interviews)
#   - still Applied after 2 weeks: a follow up email
events = []
cursor = connection.cursor()
cursor.execute("SELECT application_id, applied_on, status FROM application ORDER BY application_id")
applications = cursor.fetchall()

for app in applications:
    app_id = app["application_id"]
    applied = datetime.combine(app["applied_on"], datetime.min.time())  # date -> datetime (midnight)

    events.append({"application_id": app_id, "type": "applied",
                   "ts": applied + timedelta(hours=9)})

    cursor.execute("""SELECT interview_id, scheduled_on, round_number, interview_type
                      FROM interview WHERE application_id = %s ORDER BY round_number""", (app_id,))
    interviews = cursor.fetchall()

    for interview in interviews:
        interview_day = datetime.combine(interview["scheduled_on"], datetime.min.time())
        scheduled_at = interview_day - timedelta(days=7) + timedelta(hours=12)
        events.append({"application_id": app_id, "type": "interview_scheduled",
                       "ts": scheduled_at,
                       "interview_id": interview["interview_id"],
                       "round": interview["round_number"],
                       "interview_type": interview["interview_type"],
                       "scheduled_on": interview_day})

        if interview["round_number"] == 1:
            events.append({"application_id": app_id, "type": "status_change",
                           "ts": scheduled_at + timedelta(minutes=1),
                           "from": "Applied", "to": "Interview"})

        if interview["interview_id"] in interviews_with_notes:
            events.append({"application_id": app_id, "type": "note_added",
                           "ts": interview_day + timedelta(hours=20),
                           "interview_id": interview["interview_id"]})

    if app["status"] == "Offer" or app["status"] == "Rejected":
        if len(interviews) > 0:
            last_interview = datetime.combine(interviews[-1]["scheduled_on"], datetime.min.time())
            decided_at = last_interview + timedelta(days=5, hours=15)
            old_status = "Interview"
        else:
            decided_at = applied + timedelta(days=10, hours=15)
            old_status = "Applied"
        events.append({"application_id": app_id, "type": "status_change",
                       "ts": decided_at, "from": old_status, "to": app["status"]})

    if app["status"] == "Applied" and applied + timedelta(days=14) < datetime.now():
        events.append({"application_id": app_id, "type": "follow_up",
                       "ts": applied + timedelta(days=14, hours=10), "channel": "email"})

connection.close()


# 3. save - empty both collections and insert everything
mongo.interview_notes.delete_many({})
mongo.activity_log.delete_many({})
mongo.interview_notes.insert_many(notes)
mongo.activity_log.insert_many(events)

print("interview_notes:", mongo.interview_notes.count_documents({}), "documents")
print("activity_log:   ", mongo.activity_log.count_documents({}), "documents")
