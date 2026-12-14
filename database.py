import mysql.connector
import os

def connect_db():
        try:
            connection = mysql.connector.connect(
                host = "localhost",
                user = "root",
                password = os.getenv("BANK_DB_PASSWORD"),
                database = "banking_db"
            )
            return connection
        except mysql.connector.Error as err:
            print("database error ",err)