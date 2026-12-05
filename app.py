import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "taskmanager_secret_key"
DB_NAME = "tareas.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            prioridad TEXT NOT NULL DEFAULT 'Media',
            estado TEXT NOT NULL DEFAULT 'Pendiente'
        )
    """)
    conn.commit()
    conn.close()


init_db()


@app.route("/", methods=["GET"])
def index():
    conn = get_db_connection()
    tareas = conn.execute("SELECT * FROM tareas ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["POST"])
def agregar_tarea():
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    prioridad = request.form.get("prioridad", "Media")

    if not nombre:
        flash("Error: El nombre de la tarea es obligatorio.", "error")
        return redirect(url_for("index"))

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO tareas (nombre, descripcion, prioridad, estado) VALUES (?, ?, ?, ?)",
        (nombre, descripcion, prioridad, "Pendiente"),
    )
    conn.commit()
    conn.close()
    flash("Tarea registrada correctamente.", "success")
    return redirect(url_for("index"))


@app.route("/editar/<int:id>", methods=["POST"])
def editar_tarea(id):
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    prioridad = request.form.get("prioridad", "Media")

    if not nombre:
        flash("Error: El nombre de la tarea no puede estar vacío.", "error")
        return redirect(url_for("index"))

    conn = get_db_connection()
    conn.execute(
        "UPDATE tareas SET nombre = ?, descripcion = ?, prioridad = ? WHERE id = ?",
        (nombre, descripcion, prioridad, id),
    )
    conn.commit()
    conn.close()
    flash("Tarea actualizada correctamente.", "success")
    return redirect(url_for("index"))


@app.route("/estado/<int:id>", methods=["POST"])
def cambiar_estado(id):
    nuevo_estado = request.form.get("estado", "Pendiente")
    conn = get_db_connection()
    conn.execute("UPDATE tareas SET estado = ? WHERE id = ?", (nuevo_estado, id))
    conn.commit()
    conn.close()
    flash("Estado actualizado.", "success")
    return redirect(url_for("index"))


@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar_tarea(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tareas WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Tarea eliminada.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)