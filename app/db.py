# connections to mysql and mongodb, every page uses these
import os
from datetime import datetime, timezone

import pymysql
from dotenv import load_dotenv
from pymongo import MongoClient

# get the settings (host, user, password...) from .env
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# mongodb (one connection for the whole app)
mongo_client = MongoClient(os.getenv("MONGO_URI"))
mongo = mongo_client[os.getenv("MONGO_DATABASE")]


def mysql():
    # new mysql connection. DictCursor so i can do row["title"]
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def query(sql, params=()):
    # SELECT -> all rows
    connection = mysql()
    cursor = connection.cursor()
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    connection.close()
    return rows


def query_one(sql, params=()):
    # SELECT -> just the first row (or None)
    rows = query(sql, params)
    if rows:
        return rows[0]
    return None


def insert(sql, params=()):
    # INSERT, commit, return the new id
    connection = mysql()
    cursor = connection.cursor()
    cursor.execute(sql, params)
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return new_id


def change(sql, params=()):
    # UPDATE or DELETE, commit, return how many rows changed
    connection = mysql()
    cursor = connection.cursor()
    rows_changed = cursor.execute(sql, params)
    connection.commit()
    connection.close()
    return rows_changed


def log_event(application_id, event):
    # add an event to the application timeline in mongodb
    # event is a dict like {"type": "applied"}
    event["application_id"] = application_id
    event["ts"] = datetime.now(timezone.utc)
    mongo.activity_log.insert_one(event)
