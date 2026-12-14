"""
Sección 6.1 del Instructivo Fase II:
El ejemplo mínimo del anteproyecto (6 asignaturas de Ingeniería de Software - ESPOCH)
es el primer caso de prueba automatizado, comparando exactamente el cálculo hecho a mano
en la Fase I contra la salida de los algoritmos implementados por el grupo.
"""

import unittest
from src.core.coloring import DSaturColoring, WelshPowellColoring
from src.core.graph import ConflictGraph
from src.core.verifier import verify_coloring
from src.utils.loader import get_worked_example_6_courses


def test_ejemplo_minimo_6_asignaturas_contraste_calculo_a_mano() -> None:
    """
    Contrasta paso a paso la solución manual de la Fase I con la ejecución real:
    - |V| = 6, |E| = 8, Delta(G) = 4, sum deg(v) = 16 = 2|E|.
    - Matriz de adyacencia A_G exacta de 6x6.
    - Clique máximo de PAO 3: {v1, v2, v4} => omega(G) = 3.
    - Welsh-Powell: C_1 = {v1, v3}, C_2 = {v2, v6, v5}, C_3 = {v4} => k = 3.
    - DSatur: secuencia exacta (v1->1, v2->2, v4->3, v6->2, v3->1, v5->2) => k = 3.
    """
    courses = get_worked_example_6_courses()
    graph = ConflictGraph.from_courses(courses)

    # 1. Verificación de invariantes estructurales calculados a mano
    assert graph.num_vertices == 6
    assert graph.num_edges == 8
    assert graph.max_degree() == 4
    assert graph.degree_sequence() == {
        "v1": 4,
        "v2": 3,
        "v3": 2,
        "v4": 3,
        "v5": 1,
        "v6": 3,
    }

    expected_matrix = [
        [0, 1, 0, 1, 1, 1],
        [1, 0, 1, 1, 0, 0],
        [0, 1, 0, 0, 0, 1],
        [1, 1, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0],
        [1, 0, 1, 1, 0, 0],
    ]
    assert graph.adjacency_matrix() == expected_matrix
    assert len(graph.find_maximum_clique()) == 3

    # 2. Contraste exacto con traza manual de Welsh-Powell
    wp_result = WelshPowellColoring.solve(graph)
    assert wp_result.num_colors == 3
    assert wp_result.color_classes == {
        1: ["v1", "v3"],
        2: ["v2", "v6", "v5"],
        3: ["v4"],
    }
    wp_verif = verify_coloring(graph, wp_result)
    assert wp_verif.is_valid_proper_coloring is True
    assert wp_verif.is_provably_optimal is True

    # 3. Contraste exacto con traza manual de DSatur
    ds_result = DSaturColoring.solve(graph)
    assert ds_result.num_colors == 3
    ds_trace = [(s.vertex_id, s.assigned_color, s.saturation_degree) for s in ds_result.steps]
    assert ds_trace == [
        ("v1", 1, 0),
        ("v2", 2, 1),
        ("v4", 3, 2),
        ("v6", 2, 2),
        ("v3", 1, 1),
        ("v5", 2, 1),
    ]
    ds_verif = verify_coloring(graph, ds_result)
    assert ds_verif.is_valid_proper_coloring is True
    assert ds_verif.is_provably_optimal is True


class TestEjemploMinimoAnteproyecto(unittest.TestCase):
    def test_contraste_calculo_a_mano_fase1(self) -> None:
        test_ejemplo_minimo_6_asignaturas_contraste_calculo_a_mano()


if __name__ == "__main__":
    unittest.main()
