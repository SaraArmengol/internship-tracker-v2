# Internship Tracker

CS4400 Phase IV project. A website to keep track of my internship applications.

- **MySQL** stores companies, postings, skills, applications and interviews.
- **MongoDB** stores my interview notes and a timeline of what happened with each application.
- **Flask** (Python) runs the website. **Plotly** draws the charts.

This is a step-by-step rebuild of my first version
(https://github.com/SaraArmengol/internship-tracker), which I built over several days
with Claude. I rebuilt it in small steps by myself so I understand each part and push every commit by myself.

I also used ChatGPT to walk me through the project. I attached my project files so it would keep
my existing schema, names and sample data and explain them, instead of changing them.

## Software needed

- Python 3.13
- MySQL 9.5 and MySQL Workbench
- MongoDB 8.0
- A web browser (connected to the internet, for the charts)

## How to set it up

Run every command from the `internship-tracker-v2` folder.

**Step 1. Install the Python packages.**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

**Step 2. Create the MySQL database.**
Open `sql/00_create_database.sql` in MySQL Workbench. Change `CHANGE_ME` to a password
you choose, then run it.

**Step 3. Save the password for the app.**
Make a copy of `.env.example` called `.env`, and write the same password after
`MYSQL_PASSWORD=`.

```bash
cp .env.example .env
```

**Step 4. Start MongoDB.**
Download MongoDB 8.0 from https://www.mongodb.com/try/download/community and unpack it
in this folder. Then, in a new terminal window that you leave open:

```bash
mkdir -p mongo-data
./mongodb-macos-aarch64--8.0.38/bin/mongod --dbpath mongo-data --bind_ip 127.0.0.1 --port 27017
```

**Step 5. Check that the app can reach both databases.**

```bash
.venv/bin/python check_setup.py
```

Both lines should say `OK`.

**Step 6. Create the MySQL tables and sample data.**
In MySQL Workbench, open and run these two files, in this order:

1. `sql/01_schema.sql` (creates the tables)
2. `sql/02_seed.sql` (adds the sample data)

**Step 7. Create the MongoDB sample data and indexes.**

```bash
.venv/bin/python nosql/seed.py
.venv/bin/python nosql/indexes.py
```

**Step 8. Start the website.**

```bash
.venv/bin/python app/app.py
```

Then open http://127.0.0.1:5002 in your browser. Press Ctrl+C in the terminal to stop it.

To start over with the original sample data, do steps 6 and 7 again.

## Where everything is

| What | File |
|---|---|
| Website code (backend) | `app/app.py` |
| Database connections | `app/db.py` |
| Web pages (frontend) | `app/templates/` and `app/static/style.css` |
| Create the MySQL database | `sql/00_create_database.sql` |
| MySQL tables | `sql/01_schema.sql` |
| MySQL sample data | `sql/02_seed.sql` |
| MongoDB sample data | `nosql/seed.py` |
| MongoDB indexes | `nosql/indexes.py` |
| Index results (before and after) | `docs/index-results.md` |
| Decision log (my design choices) | `docs/decision-log.pdf` |

## The databases

**MySQL tables:** `company`, `posting`, `skill`, `posting_skill`, `application`, `interview`.

**MongoDB collections:**

- `activity_log`: one document per event (applied, status changed, interview scheduled...).
  Index on `application_id` and `ts`, to show one application's timeline quickly.
- `interview_notes`: one document per interview, with my notes.
  Index on `tags` and `written_at`, to find the notes with a tag quickly.

## If something goes wrong

- **"No module named pymysql"**: run the files with `.venv/bin/python`, not another Python.
- **"Access denied for user tracker_app"**: the password in `.env` is not the one from step 2.
- **"Connection refused" for MongoDB**: MongoDB is not running. Do step 4.
