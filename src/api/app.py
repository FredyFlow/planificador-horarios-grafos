"""
Servidor Web y API REST (FastAPI) para el Planificador de Horarios y Asignación
de Recursos mediante Coloración de Grafos, Estructuras Algebraicas (U4) y Aritmética Modular (U5).
"""

from pathlib import Path
from typing import Any, Dict, List
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.core.algebra_modular import (
    CyclicSlotGroupZk,
    compute_modular_integrity_certificate,
)
from src.core.coloring import ColoringResult, DSaturColoring, WelshPowellColoring
from src.core.graph import ConflictGraph
from src.core.verifier import verify_coloring
from src.models.course import CourseEvent
from src.utils.loader import (
    get_worked_example_6_courses,
    load_courses_from_csv,
    load_courses_from_json,
)

app = FastAPI(
    title="Planificador de Horarios mediante Coloración de Grafos - Grupo 3 ESPOCH",
    description=(
        "Sistema de Ingeniería de Software fundamentado en Teoría de Grafos (Welsh-Powell y DSatur), "
        "Grupos Abelianos Cíclicos (Z_k, +_k) y Aritmética Modular (Z_m)."
    ),
    version="1.0.0",
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "ui" / "templates" / "index.html"
DATASET_42_PATH = BASE_DIR / "data" / "dataset_espoch_42_asignaturas.json"


class CourseInputModel(BaseModel):
    id: str
    name: str
    professor: str
    semester: str
    room: str
    student_groups: List[str] = []


class ScheduleRequestModel(BaseModel):
    courses: List[CourseInputModel]
    shift_r: int = 0


def _build_algo_bundle(graph: ConflictGraph, result: ColoringResult, shift_r: int = 0) -> Dict[str, Any]:
    """Aplica rotación opcional en (Z_k, +_k), verifica propiedades y firma en Z_m."""
    active_result = result
    group_report_dict = None

    if result.num_colors >= 1:
        zk_group = CyclicSlotGroupZk(result.num_colors)
        group_report_dict = zk_group.verify_abelian_group_axioms().to_dict()
        if shift_r % result.num_colors != 0:
            active_result = zk_group.rotate_coloring(result, shift_r)

    verification = verify_coloring(graph, active_result)
    integrity = compute_modular_integrity_certificate(graph, active_result)

    return {
        "result": active_result.to_dict(),
        "verification": verification.to_dict(),
        "algebra_u4_group_zk": group_report_dict,
        "number_theory_u5_certificate": integrity.to_dict(),
    }


def execute_full_pipeline(courses: List[CourseEvent], shift_r: int = 0) -> Dict[str, Any]:
    """
    Construye G = (V, E), ejecuta Welsh-Powell y DSatur desde cero,
    aplica la acción del grupo abeliano (Z_k, +_k) y genera certificados formales y modulares.
    """
    graph = ConflictGraph.from_courses(courses)
    wp_raw = WelshPowellColoring.solve(graph)
    ds_raw = DSaturColoring.solve(graph)

    return {
        "graph": graph.to_dict(),
        "shift_r": shift_r,
        "welsh_powell": _build_algo_bundle(graph, wp_raw, shift_r),
        "dsatur": _build_algo_bundle(graph, ds_raw, shift_r),
    }


@app.get("/", response_class=HTMLResponse)
def serve_ui() -> HTMLResponse:
    """Sirve la interfaz web interactiva."""
    if not TEMPLATE_PATH.exists():
        return HTMLResponse("<h1>Plantilla UI no encontrada</h1>", status_code=404)
    return HTMLResponse(TEMPLATE_PATH.read_text(encoding="utf-8"))


@app.get("/api/example")
def get_canonical_example(shift_r: int = Query(0, description="Desplazamiento modular r en Z_k")) -> Dict[str, Any]:
    """Ejecuta el núcleo sobre el Ejemplo Mínimo Trabajado (6 asignaturas ESPOCH)."""
    courses = get_worked_example_6_courses()
    return execute_full_pipeline(courses, shift_r=shift_r)


# Endpoint /api/espoch42 se habilita en el siguiente commit
@app.get("/api/espoch42_preview")
def get_espoch_full_curriculum(shift_r: int = Query(0, description="Desplazamiento modular r en Z_k")) -> Dict[str, Any]:
    """Ejecuta el núcleo sobre la malla curricular de 42 asignaturas de Software ESPOCH."""
    if not DATASET_42_PATH.exists():
        raise HTTPException(status_code=404, detail="Dataset de 42 asignaturas no encontrado.")
    courses = load_courses_from_json(DATASET_42_PATH.read_text(encoding="utf-8"))
    return execute_full_pipeline(courses, shift_r=shift_r)


@app.post("/api/solve")
def solve_custom_schedule(payload: ScheduleRequestModel) -> Dict[str, Any]:
    """Resuelve un catálogo JSON personalizado con desplazamiento opcional en Z_k."""
    if not payload.courses:
        raise HTTPException(status_code=400, detail="La lista de asignaturas no puede estar vacía.")

    courses = [
        CourseEvent(
            id=c.id.strip(),
            name=c.name.strip(),
            professor=c.professor.strip(),
            semester=c.semester.strip(),
            room=c.room.strip(),
            student_groups=tuple(c.student_groups),
        )
        for c in payload.courses
    ]
    return execute_full_pipeline(courses, shift_r=payload.shift_r)


@app.post("/api/upload")
async def upload_schedule_file(
    file: UploadFile = File(...),
    shift_r: int = Query(0, description="Desplazamiento modular r en Z_k"),
) -> Dict[str, Any]:
    """Permite subir un archivo .json o .csv con las asignaturas y restricciones."""
    content = (await file.read()).decode("utf-8")
    filename = (file.filename or "").lower()
    try:
        if filename.endswith(".csv"):
            courses = load_courses_from_csv(content)
        else:
            courses = load_courses_from_json(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Error al procesar el archivo: {exc}") from exc

    if not courses:
        raise HTTPException(status_code=400, detail="El archivo no contiene asignaturas válidas.")

    return execute_full_pipeline(courses, shift_r=shift_r)
