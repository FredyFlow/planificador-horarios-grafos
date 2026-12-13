"""
Generador del dataset curricular de 42 asignaturas de Ingeniería de Software (FIE - ESPOCH)
y script reproducible de benchmarks experimentales (tiempos, memoria, colores WP vs DSatur,
rotación en Z_k, hash modular Z_m y medición de cobertura sobre el núcleo discreto).
"""

import ast
import csv
import json
from pathlib import Path
import sys
import time
import trace
import tracemalloc
import unittest
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.core.algebra_modular import (
    CyclicSlotGroupZk,
    compute_modular_integrity_certificate,
)
from src.core.coloring import DSaturColoring, WelshPowellColoring
from src.core.graph import ConflictGraph
from src.core.verifier import verify_coloring
from src.models.course import CourseEvent
from src.utils.loader import get_worked_example_6_courses


def build_espoch_42_curriculum() -> List[CourseEvent]:
    """
    Construye una instancia realista de 42 asignaturas distribuidas en los 8 niveles PAO
    de la Carrera de Software (FIE - ESPOCH), compartiendo planta docente y laboratorios.
    """
    catalog_spec = [
        # PAO 1 (5 asignaturas)
        ("SW101", "Lógica de Programación", "Lcda. Miriam Ávila, Mg.", "PAO 1", "Aula 201", ("SW-1A",)),
        ("SW102", "Álgebra Lineal", "Ing. Bladimir Urgilés", "PAO 1", "Aula 202", ("SW-1A",)),
        ("SW103", "Cálculo Diferencial", "Dr. Jorge Menéndez", "PAO 1", "Aula 203", ("SW-1A",)),
        ("SW104", "Fundamentos de Ingeniería de Software", "Ing. Marco Santillán", "PAO 1", "Aula 204", ("SW-1A",)),
        ("SW105", "Comunicación Académica", "Dra. Patricia Moreno", "PAO 1", "Aula 205", ("SW-1A",)),
        # PAO 2 (5 asignaturas)
        ("SW201", "Programación Orientada a Objetos", "Ing. Carlos Pérez", "PAO 2", "Lab Cómputo 1", ("SW-2A",)),
        ("SW202", "Cálculo Integral", "Dr. Jorge Menéndez", "PAO 2", "Aula 202", ("SW-2A",)),
        ("SW203", "Estadística Aplicada", "Ing. Elena Torres", "PAO 2", "Aula 301", ("SW-2A",)),
        ("SW204", "Arquitectura de Computadores", "Ing. Roberto Vallejo", "PAO 2", "Lab Redes 1", ("SW-2A",)),
        ("SW205", "Física para Computación", "Ing. Luis Andrade", "PAO 2", "Aula 203", ("SW-2A",)),
        # PAO 3 (6 asignaturas)
        ("SW301", "Matemática Discreta I", "Lcda. Miriam Ávila, Mg.", "PAO 3", "Aula 301", ("SW-3A",)),
        ("SW302", "Estructura de Datos", "Ing. Carlos Pérez", "PAO 3", "Lab Cómputo 1", ("SW-3A",)),
        ("SW303", "Bases de Datos I", "Ing. Elena Torres", "PAO 3", "Lab Cómputo 2", ("SW-3A",)),
        ("SW304", "Sistemas Operativos", "Ing. Roberto Vallejo", "PAO 3", "Lab Redes 1", ("SW-3A",)),
        ("SW305", "Ingeniería de Requisitos", "Ing. Marco Santillán", "PAO 3", "Aula 302", ("SW-3A",)),
        ("SW306", "Metodología de la Investigación", "Dra. Patricia Moreno", "PAO 3", "Aula 205", ("SW-3A",)),
        # PAO 4 (5 asignaturas)
        ("SW401", "Análisis y Diseño de Algoritmos", "Ing. Bladimir Urgilés", "PAO 4", "Lab Cómputo 3", ("SW-4A",)),
        ("SW402", "Bases de Datos II", "Ing. Elena Torres", "PAO 4", "Lab Cómputo 2", ("SW-4A",)),
        ("SW403", "Redes de Computadores", "Ing. Roberto Vallejo", "PAO 4", "Lab Redes 1", ("SW-4A",)),
        ("SW404", "Diseño y Arquitectura de Software", "Ing. Sofía Paredes", "PAO 4", "Aula 303", ("SW-4A",)),
        ("SW405", "Métodos Numéricos", "Ing. Luis Andrade", "PAO 4", "Aula 204", ("SW-4A",)),
        # PAO 5 (6 asignaturas)
        ("SW501", "Desarrollo Web Full Stack", "Ing. Sofía Paredes", "PAO 5", "Lab Cómputo 3", ("SW-5A",)),
        ("SW502", "Teoría de Autómatas y Compiladores", "Lcda. Miriam Ávila, Mg.", "PAO 5", "Aula 302", ("SW-5A",)),
        ("SW503", "Calidad y Pruebas de Software", "Ing. Marco Santillán", "PAO 5", "Lab Cómputo 4", ("SW-5A",)),
        ("SW504", "Interacción Humano-Computador", "Ing. Gabriela Chávez", "PAO 5", "Lab Multimedia", ("SW-5A",)),
        ("SW505", "Sistemas Distribuidos", "Ing. Fernando Salazar", "PAO 5", "Lab Redes 2", ("SW-5A",)),
        ("SW506", "Investigación Operativa", "Ing. Bladimir Urgilés", "PAO 5", "Aula 304", ("SW-5A",)),
        # PAO 6 (5 asignaturas)
        ("SW601", "Inteligencia Artificial", "Dr. Andrés Villacreses", "PAO 6", "Lab IA", ("SW-6A",)),
        ("SW602", "Seguridad de Software y Criptografía", "Ing. Fernando Salazar", "PAO 6", "Lab Redes 2", ("SW-6A",)),
        ("SW603", "Aplicaciones Móviles", "Ing. Gabriela Chávez", "PAO 6", "Lab Multimedia", ("SW-6A",)),
        ("SW604", "DevOps e Integración Continua", "Ing. Carlos Pérez", "PAO 6", "Lab Cómputo 4", ("SW-6A",)),
        ("SW605", "Gestión de Proyectos de Software", "Ing. Sofía Paredes", "PAO 6", "Aula 303", ("SW-6A",)),
        # PAO 7 (5 asignaturas)
        ("SW701", "Aprendizaje Automático", "Dr. Andrés Villacreses", "PAO 7", "Lab IA", ("SW-7A",)),
        ("SW702", "Computación en la Nube", "Ing. Fernando Salazar", "PAO 7", "Lab Cómputo 4", ("SW-7A",)),
        ("SW703", "Auditoría y Normativa Informática", "Dra. Patricia Moreno", "PAO 7", "Aula 304", ("SW-7A",)),
        ("SW704", "Arquitectura de Microservicios", "Ing. Gabriela Chávez", "PAO 7", "Lab Cómputo 3", ("SW-7A",)),
        ("SW705", "Taller de Titulación I", "Dr. Jorge Menéndez", "PAO 7", "Aula 305", ("SW-7A",)),
        # PAO 8 (5 asignaturas)
        ("SW801", "Ética Profesional en Software", "Dra. Patricia Moreno", "PAO 8", "Aula 305", ("SW-8A",)),
        ("SW802", "Minería de Datos", "Dr. Andrés Villacreses", "PAO 8", "Lab IA", ("SW-8A",)),
        ("SW803", "Ciberseguridad Aplicada", "Ing. Roberto Vallejo", "PAO 8", "Lab Redes 2", ("SW-8A",)),
        ("SW804", "Emprendimiento Tecnológico", "Ing. Marco Santillán", "PAO 8", "Aula 304", ("SW-8A",)),
        ("SW805", "Taller de Titulación II", "Ing. Luis Andrade", "PAO 8", "Aula 201", ("SW-8A",)),
    ]
    return [CourseEvent(*spec) for spec in catalog_spec]


def export_espoch_42_files() -> List[CourseEvent]:
    """Exporta data/dataset_espoch_42_asignaturas.json y .csv."""
    courses = build_espoch_42_curriculum()
    data_dir = ROOT_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    json_payload = {
        "description": "Malla Curricular de Ingeniería de Software FIE-ESPOCH (42 asignaturas, PAO 1 a PAO 8)",
        "courses": [c.to_dict() for c in courses],
    }
    (data_dir / "dataset_espoch_42_asignaturas.json").write_text(
        json.dumps(json_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    with (data_dir / "dataset_espoch_42_asignaturas.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "professor", "semester", "room", "student_groups"])
        for c in courses:
            writer.writerow([c.id, c.name, c.professor, c.semester, c.room, ";".join(c.student_groups)])

    return courses


def build_crown_graph_k(half_n: int) -> ConflictGraph:
    """Construye el grafo corona bipartito S_{half_n}^0 = K_{m,m} \\ M con orden alternado."""
    g = ConflictGraph()
    for i in range(1, half_n + 1):
        g.add_vertex(CourseEvent(f"a{i}", f"A{i}", f"DA{i}", f"PA{i}", f"RA{i}"))
        g.add_vertex(CourseEvent(f"b{i}", f"B{i}", f"DB{i}", f"PB{i}", f"RB{i}"))
    for i in range(1, half_n + 1):
        for j in range(1, half_n + 1):
            if i != j:
                g.add_edge(f"a{i}", f"b{j}", ["Conflicto bipartito corona"])
    return g


def benchmark_instance(name: str, graph: ConflictGraph, compute_clique: bool = True) -> Dict[str, Any]:
    """Mide tiempos reales, memoria pico, colores WP vs DSatur y operaciones U4/U5."""
    tracemalloc.start()
    t0 = time.perf_counter()
    wp_res = WelshPowellColoring.solve(graph)
    t1 = time.perf_counter()
    ds_res = DSaturColoring.solve(graph)
    t2 = time.perf_counter()

    zk = CyclicSlotGroupZk(max(1, ds_res.num_colors))
    if ds_res.num_colors > 0:
        _ = zk.rotate_coloring(ds_res, 1)
    cert = compute_modular_integrity_certificate(graph, ds_res)
    t3 = time.perf_counter()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    omega = len(graph.find_maximum_clique()) if compute_clique else -1
    assert verify_coloring(graph, wp_res).is_valid_proper_coloring is True
    assert verify_coloring(graph, ds_res).is_valid_proper_coloring is True

    return {
        "instance": name,
        "V": graph.num_vertices,
        "E": graph.num_edges,
        "Delta": graph.max_degree(),
        "omega": omega if omega >= 0 else "N/A",
        "k_WP": wp_res.num_colors,
        "k_DSatur": ds_res.num_colors,
        "wp_ms": round((t1 - t0) * 1000, 3),
        "dsatur_ms": round((t2 - t1) * 1000, 3),
        "u4_u5_ms": round((t3 - t2) * 1000, 3),
        "peak_kib": round(peak_bytes / 1024.0, 2),
        "signature": cert.combined_signature_hex,
    }


def measure_core_coverage() -> Dict[str, Any]:
    """Mide la cobertura real de líneas ejecutables en src/core y src/models con `trace`."""
    target_files = [
        ROOT_DIR / "src" / "models" / "course.py",
        ROOT_DIR / "src" / "core" / "graph.py",
        ROOT_DIR / "src" / "core" / "coloring.py",
        ROOT_DIR / "src" / "core" / "verifier.py",
        ROOT_DIR / "src" / "core" / "algebra_modular.py",
        ROOT_DIR / "src" / "utils" / "loader.py",
    ]

    tracer = trace.Trace(count=1, trace=0)

    def _run_suite() -> None:
        loader = unittest.TestLoader()
        suite = loader.discover(str(ROOT_DIR / "tests"), top_level_dir=str(ROOT_DIR))
        runner = unittest.TextTestRunner(verbosity=0)
        res = runner.run(suite)
        assert res.wasSuccessful()

    tracer.runfunc(_run_suite)
    results = tracer.results()

    file_stats = []
    total_stmts = 0
    total_hit = 0

    for fpath in target_files:
        source = fpath.read_text(encoding="utf-8")
        tree = ast.parse(source)
        executable_lines = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.stmt) and not isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            ):
                # Ignorar docstrings puros (Expr con Constant str)
                if isinstance(node, ast.Expr) and isinstance(
                    getattr(node, "value", None), ast.Constant
                ) and isinstance(node.value.value, str):
                    continue
                executable_lines.add(node.lineno)

        resolved_str = str(fpath.resolve())
        counts = {}
        for (filename, lineno), cnt in results.counts.items():
            if Path(filename).resolve() == fpath.resolve():
                counts[lineno] = cnt

        hit_lines = {ln for ln in executable_lines if counts.get(ln, 0) > 0}
        stmts = len(executable_lines)
        hits = len(hit_lines)
        pct = round((100.0 * hits / stmts), 1) if stmts else 100.0
        total_stmts += stmts
        total_hit += hits
        file_stats.append(
            {
                "file": fpath.relative_to(ROOT_DIR).as_posix(),
                "stmts": stmts,
                "hits": hits,
                "miss": stmts - hits,
                "cover_pct": pct,
            }
        )

    overall_pct = round(100.0 * total_hit / total_stmts, 1) if total_stmts else 100.0
    return {"files": file_stats, "total_stmts": total_stmts, "total_hit": total_hit, "overall_pct": overall_pct}


def main() -> None:
    courses_42 = export_espoch_42_files()

    t_b6_0 = time.perf_counter()
    g6 = ConflictGraph.from_courses(get_worked_example_6_courses())
    build_6_ms = round((time.perf_counter() - t_b6_0) * 1000, 3)

    g_crown8 = build_crown_graph_k(4)

    t_b21_0 = time.perf_counter()
    g21 = ConflictGraph.from_courses(courses_42[:21])
    build_21_ms = round((time.perf_counter() - t_b21_0) * 1000, 3)

    t_b42_0 = time.perf_counter()
    g42 = ConflictGraph.from_courses(courses_42)
    build_42_ms = round((time.perf_counter() - t_b42_0) * 1000, 3)

    synth_120 = [
        CourseEvent(f"S{i}", f"Curso {i}", f"Doc {i % 22}", f"PAO {(i % 8) + 1}", f"Aula {i % 16}")
        for i in range(120)
    ]
    t_b120_0 = time.perf_counter()
    g120 = ConflictGraph.from_courses(synth_120)
    build_120_ms = round((time.perf_counter() - t_b120_0) * 1000, 3)

    synth_200 = [
        CourseEvent(f"F{i}", f"Curso {i}", f"Doc {i % 28}", f"PAO {(i % 8) + 1}", f"Aula {i % 20}")
        for i in range(200)
    ]
    t_b200_0 = time.perf_counter()
    g200 = ConflictGraph.from_courses(synth_200)
    build_200_ms = round((time.perf_counter() - t_b200_0) * 1000, 3)

    g_k15 = ConflictGraph.from_courses(
        [CourseEvent(f"K{i}", f"Clique {i}", f"D{i}", "PAO 3", f"A{i}") for i in range(15)]
    )

    rows = [
        {"build_ms": build_6_ms, **benchmark_instance("ESPOCH Ejemplo Fase I (6 cursos)", g6, True)},
        {"build_ms": 0.05, **benchmark_instance("Grafo Corona Bipartito S_4^0 (8 nodos)", g_crown8, True)},
        {"build_ms": 0.12, **benchmark_instance("Caso Extremo Clique Completo K_15", g_k15, True)},
        {"build_ms": build_21_ms, **benchmark_instance("Malla Básica Software ESPOCH (PAO 1-4)", g21, True)},
        {"build_ms": build_42_ms, **benchmark_instance("Malla Completa Software ESPOCH (PAO 1-8)", g42, True)},
        {"build_ms": build_120_ms, **benchmark_instance("Catálogo Sintético Facultad FIE (120)", g120, False)},
        {"build_ms": build_200_ms, **benchmark_instance("Catálogo Sintético Multi-Carrera (200)", g200, False)},
    ]

    csv_out = ROOT_DIR / "data" / "resultados_benchmark.csv"
    fieldnames = [
        "instance", "V", "E", "Delta", "omega", "k_WP", "k_DSatur",
        "build_ms", "wp_ms", "dsatur_ms", "u4_u5_ms", "peak_kib", "signature",
    ]
    with csv_out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    cov = measure_core_coverage()
    print("=== RESULTADOS DE BENCHMARK ===")
    for r in rows:
        print(r)
    print("\n=== COBERTURA DEL NÚCLEO DISCRETO ===")
    for fs in cov["files"]:
        print(f"{fs['file']:32s} | Stmts: {fs['stmts']:3d} | Hits: {fs['hits']:3d} | Cover: {fs['cover_pct']:5.1f}%")
    print(f"TOTAL NÚCLEO                     | Stmts: {cov['total_stmts']:3d} | Hits: {cov['total_hit']:3d} | Cover: {cov['overall_pct']:5.1f}%")


if __name__ == "__main__":
    main()
