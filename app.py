
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to FitBite Backend!",
        "status": "Running"
    })

@app.route("/test")
def test():
    return jsonify({
        "project": "FitBite",
        "message": "Backend is working successfully!"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
