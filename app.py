import os
import mysql.connector
from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME"),
        ssl_disabled=False
    )

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to FitBite Backend!",
        "status": "Running"
    })

@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        cursor.close()
        connection.close()
        return jsonify({"connected": True, "tables": tables})
    except Exception as error:
        return jsonify({"connected": False, "error": str(error)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
