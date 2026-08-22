"""
A deliberately small task-list API.

The point of this app isn't the app itself — it's to give you something
real to build, test, containerize, and deploy while you learn GitHub Actions.
"""

from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# In-memory "database" — good enough for a CI/CD learning project.
# Resets every time the process restarts, which is fine here.
TASKS = {}
_next_id = 1


def _reset_state():
    """Used by tests to get a clean slate between test cases."""
    global TASKS, _next_id
    TASKS = {}
    _next_id = 1


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/tasks")
def list_tasks():
    return jsonify(list(TASKS.values()))


@app.post("/tasks")
def create_task():
    global _next_id
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    if not title:
        abort(400, description="title is required")

    task = {"id": _next_id, "title": title, "done": False}
    TASKS[_next_id] = task
    _next_id += 1
    return jsonify(task), 201


@app.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = TASKS.get(task_id)
    if task is None:
        abort(404, description="task not found")
    return jsonify(task)


@app.patch("/tasks/<int:task_id>")
def update_task(task_id):
    task = TASKS.get(task_id)
    if task is None:
        abort(404, description="task not found")

    data = request.get_json(silent=True) or {}
    if "title" in data:
        task["title"] = data["title"]
    if "done" in data:
        task["done"] = bool(data["done"])
    return jsonify(task)


@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if task_id not in TASKS:
        abort(404, description="task not found")
    del TASKS[task_id]
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
