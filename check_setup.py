# checks that python can connect to mysql and mongodb (doesnt change anything)
# run: .venv/bin/python check_setup.py
import os

import pymysql
from dotenv import load_dotenv
from pymongo import MongoClient

# get the settings from .env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# 1. mysql - connect and get the version
try:
    connection = pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
    )
    cursor = connection.cursor()
    cursor.execute("SELECT VERSION()")
    print("OK    MySQL", cursor.fetchone()[0])
    connection.close()
except Exception as error:
    print("FAIL  MySQL:", error)

# 2. mongodb - same thing
try:
    client = MongoClient(os.getenv("MONGO_URI"), serverSelectionTimeoutMS=3000)
    print("OK    MongoDB", client.server_info()["version"])
except Exception as error:
    print("FAIL  MongoDB:", error)
