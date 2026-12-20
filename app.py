import json
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient

# Load variables from the .env file
load_dotenv()

app = Flask(__name__)

# Connect to MongoDB Atlas
mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri)
db = client["flask_assignment"]
collection = db["form_submissions"]


# Route 1: Read data.json and return it as an API
@app.route("/api", methods=["GET"])
def api():
    try:
        with open("data.json", "r") as file:
            data = json.load(file)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Route 2: Show the HTML form
@app.route("/", methods=["GET"])
def index():
    return render_template("form.html", error=None)


# Route 3: Handle form submission
@app.route("/submit", methods=["POST"])
def submit():
    # Get data from the form
    name = request.form.get("name")
    email = request.form.get("email")
    course = request.form.get("course")

    # Simple validation check
    if not name or not email or not course:
        return render_template("form.html", error="Please fill in all fields.")

    # Save data to MongoDB
    try:
        user_data = {
            "name": name,
            "email": email,
            "course": course
        }
        collection.insert_one(user_data)
        return redirect(url_for("success"))
    except Exception as e:
        return render_template("form.html", error=f"Database error: {e}")


# Route 4: Success page
@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)
