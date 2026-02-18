import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
#instead of a mockdatabase use SQL database
DB_FILE = "tasks.db"

def init_db():
    """Creates the database table if it doesn't exist."""
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, done BOOLEAN NOT NULL)''')

@app.route('/tasks', methods=['GET'])
def get_task():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks")
        rows = cursor.fetchall()
        tasks = [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]
    return jsonify(tasks), 200

@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    title = data.get('title')
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (title, False))
        task_id = cursor.lastrowid
    return jsonify({"id": task_id, "title": title, "done": False}), 201

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    done = data.get('done')
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET done = ? WHERE id = ?", (done, task_id))
        if cursor.rowcount == 0:
            return jsonify({"error": "Task not found"}), 404
    return jsonify({"message": "Updated successfully"}), 200

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return jsonify({"result": True}), 200

if __name__ == '__main__':
    init_db()  # Initialize DB before starting
    app.run(debug=True)
