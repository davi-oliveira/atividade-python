import re
import threading

from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# In-memory storage for users
users = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
]
next_id = 3
_lock = threading.Lock()

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@app.route("/")
def index():
    return jsonify({"message": "Welcome to the Flask API!"})


@app.route("/about")
def about():
    return jsonify({"app": "Flask Basic Routes", "version": "1.0.0"})


@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(users)


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = next((u for u in users if u["id"] == user_id), None)
    if user is None:
        abort(404, description="User not found")
    return jsonify(user)


@app.route("/users", methods=["POST"])
def create_user():
    global next_id
    data = request.get_json()
    if not data or "name" not in data or "email" not in data:
        abort(400, description="'name' and 'email' are required")
    name = data["name"]
    email = data["email"]
    if not isinstance(name, str) or not name.strip():
        abort(400, description="'name' must be a non-empty string")
    if not isinstance(email, str) or not EMAIL_RE.match(email):
        abort(400, description="'email' must be a valid email address")
    with _lock:
        user = {"id": next_id, "name": name.strip(), "email": email}
        next_id += 1
    users.append(user)
    return jsonify(user), 201


if __name__ == "__main__":
    app.run()
