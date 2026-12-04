# makes the 2 mongodb indexes and shows what each one changes
# for each index i run the same query twice: without the index and with it
# explain() tells me the plan mongodb used and how many documents it had to read
# results get printed and saved in docs/index-results.md
# run after nosql/seed.py:
#   .venv/bin/python nosql/indexes.py
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
mongo = MongoClient(os.getenv("MONGO_URI"))[os.getenv("MONGO_DATABASE")]


def explain(collection, query_filter, sort_field):
    # run the query with explain() and keep the numbers i need
    result = collection.find(query_filter).sort(sort_field, -1).explain()

    # the plan has a top stage and one under it, like "SORT > COLLSCAN" or "FETCH > IXSCAN"
    plan = result["queryPlanner"]["winningPlan"]
    stages = plan["stage"]
    if "inputStage" in plan:
        stages = stages + " > " + plan["inputStage"]["stage"]

    stats = result["executionStats"]
    return {
        "plan": stages,
        "returned": stats["nReturned"],
        "docs_examined": stats["totalDocsExamined"],
        "keys_examined": stats["totalKeysExamined"],
    }


def table_row(label, numbers):
    # one row of the results table (markdown)
    return (f"| {label} | {numbers['plan']} | {numbers['returned']} | "
            f"{numbers['docs_examined']} | {numbers['keys_examined']} |")


report = ["# MongoDB index results", "",
          "Made by `nosql/indexes.py` from the current sample data.", ""]
table_header = ["| | Plan | Returned | Documents examined | Index keys examined |",
                "|---|---|---|---|---|"]


# index 1 on activity_log: {application_id: 1, ts: -1}
# for: showing one application's timeline, newest first (application page)
log = mongo.activity_log
if "application_timeline" in log.index_information():
    log.drop_index("application_timeline")  # start without the index

before = explain(log, {"application_id": 7}, "ts")
log.create_index([("application_id", 1), ("ts", -1)], name="application_timeline")
after = explain(log, {"application_id": 7}, "ts")

report += ["## `activity_log`: `{application_id: 1, ts: -1}`", "",
           "- Access pattern: show one application's timeline, newest event first",
           "- Query: `find({application_id: 7}).sort({ts: -1})`",
           f"- Documents in the collection: {log.count_documents({})}", ""]
report += table_header
report += [table_row("Without index", before), table_row("With index", after), ""]


# index 2 on interview_notes: {tags: 1, written_at: -1}
# for: finding the notes with a tag, newest first (notes page when you click a tag)
# tags is a list so mongodb makes one entry per tag (multikey index)
notes = mongo.interview_notes
if "notes_by_tag" in notes.index_information():
    notes.drop_index("notes_by_tag")

before = explain(notes, {"tags": "sql"}, "written_at")
notes.create_index([("tags", 1), ("written_at", -1)], name="notes_by_tag")
after = explain(notes, {"tags": "sql"}, "written_at")

report += ["## `interview_notes`: `{tags: 1, written_at: -1}`", "",
           "- Access pattern: find the notes with a given tag, newest first",
           "- Query: `find({tags: \"sql\"}).sort({written_at: -1})`",
           f"- Documents in the collection: {notes.count_documents({})}", ""]
report += table_header
report += [table_row("Without index", before), table_row("With index", after), ""]


# print the results and save them for the design doc
text = "\n".join(report)
print(text)
results_file = os.path.join(os.path.dirname(__file__), "..", "docs", "index-results.md")
with open(results_file, "w") as f:
    f.write(text)
