import importlib

import pytest
from fastapi.testclient import TestClient

api_module = importlib.import_module("src.api.app")

client = TestClient(api_module.app)


def test_serve_ui_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr(
        api_module,
        "TEMPLATE_PATH",
        tmp_path / "missing.html"
    )

    response = client.get("/")

    assert response.status_code == 404
    assert "Plantilla UI no encontrada" in response.text


def test_serve_ui_success(monkeypatch, tmp_path):
    template = tmp_path / "index.html"
    template.write_text("<h1>Planificador</h1>", encoding="utf-8")

    monkeypatch.setattr(api_module, "TEMPLATE_PATH", template)

    response = client.get("/")

    assert response.status_code == 200
    assert "Planificador" in response.text


def test_get_canonical_example(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "get_worked_example_6_courses",
        lambda: ["curso1", "curso2"]
    )

    monkeypatch.setattr(
        api_module,
        "execute_full_pipeline",
        lambda courses, shift_r=0: {
            "total": len(courses),
            "shift_r": shift_r
        }
    )

    response = client.get("/api/example?shift_r=2")

    assert response.status_code == 200
    assert response.json() == {
        "total": 2,
        "shift_r": 2
    }


def test_espoch42_dataset_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr(
        api_module,
        "DATASET_42_PATH",
        tmp_path / "missing.json"
    )

    response = client.get("/api/espoch42")

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Dataset de 42 asignaturas no encontrado."
    )


def test_espoch42_success(monkeypatch, tmp_path):
    dataset = tmp_path / "dataset.json"
    dataset.write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        api_module,
        "DATASET_42_PATH",
        dataset
    )

    monkeypatch.setattr(
        api_module,
        "load_courses_from_json",
        lambda content: ["curso1", "curso2"]
    )

    monkeypatch.setattr(
        api_module,
        "execute_full_pipeline",
        lambda courses, shift_r=0: {
            "total": len(courses),
            "shift_r": shift_r
        }
    )

    response = client.get("/api/espoch42?shift_r=3")

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert response.json()["shift_r"] == 3


def test_solve_empty_courses():
    response = client.post(
        "/api/solve",
        json={"courses": []}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "La lista de asignaturas no puede estar vacía."
    )


def test_solve_custom_schedule(monkeypatch):
    created_courses = []

    def fake_course_event(**kwargs):
        created_courses.append(kwargs)
        return kwargs

    monkeypatch.setattr(
        api_module,
        "CourseEvent",
        fake_course_event
    )

    monkeypatch.setattr(
        api_module,
        "execute_full_pipeline",
        lambda courses, shift_r=0: {
            "total": len(courses),
            "shift_r": shift_r
        }
    )

    response = client.post(
        "/api/solve",
        json={
            "courses": [
                {
                    "id": " C01 ",
                    "name": " Matemática ",
                    "professor": " Profesor 1 ",
                    "semester": " Primero ",
                    "room": " Aula 1 ",
                    "student_groups": ["G1", "G2"]
                }
            ],
            "shift_r": 2
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["shift_r"] == 2

    assert created_courses[0]["id"] == "C01"
    assert created_courses[0]["name"] == "Matemática"
    assert created_courses[0]["student_groups"] == ("G1", "G2")


def test_upload_csv_success(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "load_courses_from_csv",
        lambda content: ["curso1", "curso2"]
    )

    monkeypatch.setattr(
        api_module,
        "execute_full_pipeline",
        lambda courses, shift_r=0: {
            "total": len(courses),
            "shift_r": shift_r
        }
    )

    response = client.post(
        "/api/upload?shift_r=1",
        files={
            "file": (
                "courses.csv",
                b"id,name\nC01,Matematica",
                "text/csv"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert response.json()["shift_r"] == 1


def test_upload_json_success(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "load_courses_from_json",
        lambda content: ["curso1"]
    )

    monkeypatch.setattr(
        api_module,
        "execute_full_pipeline",
        lambda courses, shift_r=0: {
            "total": len(courses),
            "shift_r": shift_r
        }
    )

    response = client.post(
        "/api/upload",
        files={
            "file": (
                "courses.json",
                b'{"courses": []}',
                "application/json"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_upload_invalid_file(monkeypatch):
    def invalid_json(content):
        raise ValueError("JSON invalido")

    monkeypatch.setattr(
        api_module,
        "load_courses_from_json",
        invalid_json
    )

    response = client.post(
        "/api/upload",
        files={
            "file": (
                "courses.json",
                b"contenido invalido",
                "application/json"
            )
        }
    )

    assert response.status_code == 400
    assert "Error al procesar el archivo" in (
        response.json()["detail"]
    )


def test_upload_empty_courses(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "load_courses_from_json",
        lambda content: []
    )

    response = client.post(
        "/api/upload",
        files={
            "file": (
                "courses.json",
                b"{}",
                "application/json"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "El archivo no contiene asignaturas válidas."
    )
