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
todo_collection = db["todo_items"]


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

# Route 5: To-Do page
@app.route("/todo", methods=["GET"])
def todo():
    return render_template("todo.html")


# Route 6: Submit To-Do item into MongoDB
@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    data = request.get_json(silent=True) or request.form
    item_name = (data.get("itemName") or "").strip()
    item_description = (data.get("itemDescription") or "").strip()

    if not item_name or not item_description:
        return jsonify({"error": "itemName and itemDescription are required"}), 400

    try:
        todo_data = {
            "itemName": item_name,
            "itemDescription": item_description
        }
        result = todo_collection.insert_one(todo_data)
        return jsonify({"message": "To-Do item saved", "id": str(result.inserted_id)}), 201
    except Exception as e:
        return jsonify({"error": f"Database error: {e}"}), 500


if __name__ == "__main__":
    app.run(debug=True)
