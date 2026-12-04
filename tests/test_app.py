import os
import pytest
from app import app, init_db, DB_NAME


@pytest.fixture
def client():
    app.config["TESTING"] = True
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    init_db()
    with app.test_client() as client:
        yield client
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)


def test_cp01_registrar_tarea(client):
    res = client.post("/agregar", data={
        "nombre": "Elaborar documentacion",
        "descripcion": "Manual DevOps",
        "prioridad": "Alta"
    }, follow_redirects=True)
    assert b"Elaborar documentacion" in res.data


def test_cp02_registrar_sin_nombre(client):
    res = client.post("/agregar", data={
        "nombre": "",
        "descripcion": "Sin titulo",
        "prioridad": "Media"
    }, follow_redirects=True)
    assert b"obligatorio" in res.data


def test_cp03_consultar_tareas(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"TaskManager" in res.data


def test_cp04_editar_tarea(client):
    client.post("/agregar", data={"nombre": "Tarea Inicial", "descripcion": "Desc", "prioridad": "Baja"})
    res = client.post("/editar/1", data={"nombre": "Tarea Editada", "descripcion": "Nueva", "prioridad": "Alta"}, follow_redirects=True)
    assert b"Tarea Editada" in res.data


def test_cp06_cambiar_estado(client):
    client.post("/agregar", data={"nombre": "Tarea Estado", "descripcion": "Desc", "prioridad": "Media"})
    res = client.post("/estado/1", data={"estado": "Terminada"}, follow_redirects=True)
    assert b"Terminada" in res.data


def test_cp05_eliminar_tarea(client):
    client.post("/agregar", data={"nombre": "Tarea Borrar", "descripcion": "Desc", "prioridad": "Baja"})
    res = client.post("/eliminar/1", follow_redirects=True)
    assert b"Tarea Borrar" not in res.data