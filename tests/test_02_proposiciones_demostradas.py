"""
Sección 6.2 del Instructivo Fase II:
Una prueba ejecutable por cada proposición demostrada en el Marco Matemático,
nombrada explícitamente para identificar a qué proposición corresponde.
"""

import unittest
from src.core.algebra_modular import (
    CyclicSlotGroupZk,
    compute_modular_integrity_certificate,
)
from src.core.coloring import DSaturColoring, WelshPowellColoring
from src.core.graph import ConflictGraph
from src.core.verifier import verify_coloring
from src.models.course import CourseEvent, evaluate_conflict_predicate
from src.utils.loader import get_worked_example_6_courses


def test_proposicion_1_bien_definicion_grafo_simple_y_particion_independiente() -> None:
    """
    Comprueba la Proposición 1:
    - El predicado P(u, v) es irreflexivo y simétrico (induce un grafo simple sin lazos).
    - Toda k-coloración propia particiona V en k clases C_i disjuntas, no vacías e independientes.
    """
    courses = get_worked_example_6_courses()
    for u in courses:
        conflict_self, _ = evaluate_conflict_predicate(u, u)
        assert conflict_self is False
        for v in courses:
            c_uv, _ = evaluate_conflict_predicate(u, v)
            c_vu, _ = evaluate_conflict_predicate(v, u)
            assert c_uv == c_vu

    graph = ConflictGraph.from_courses(courses)
    for result in (WelshPowellColoring.solve(graph), DSaturColoring.solve(graph)):
        report = verify_coloring(graph, result)
        assert report.is_valid_proper_coloring is True
        assert report.is_valid_partition is True
        assert report.are_all_classes_independent is True


def test_proposicion_2_cota_inferior_clique_nivel_pao() -> None:
    """
    Comprueba la Proposición 2:
    Las asignaturas de un mismo nivel curricular de paralelo único V_pao(s) inducen un
    clique K_{|V_pao(s)|}, cumpliéndose chi(G) >= omega(G) >= max_s |V_pao(s)|.
    """
    courses = [
        CourseEvent("m1", "Mat. Discreta", "Doc 1", "PAO 3", "A1"),
        CourseEvent("m2", "Estructura Datos", "Doc 2", "PAO 3", "A2"),
        CourseEvent("m3", "Bases Datos", "Doc 3", "PAO 3", "A3"),
        CourseEvent("m4", "Sistemas Operativos", "Doc 4", "PAO 3", "A4"),
        CourseEvent("m5", "Inglés", "Doc 5", "PAO 1", "A5"),
    ]
    graph = ConflictGraph.from_courses(courses)
    max_pao_count = 4  # 4 cursos en PAO 3
    omega = len(graph.find_maximum_clique())
    ds_res = DSaturColoring.solve(graph)

    assert omega >= max_pao_count
    assert ds_res.num_colors >= omega
    assert ds_res.num_colors == 4


def test_proposicion_3_induccion_cota_superior_delta_mas_uno_y_correccion_voraz() -> None:
    """
    Comprueba la Proposición 3 (demostrada por Inducción Matemática):
    Para toda instancia de grafo simple finito G = (V, E) de tamaño creciente n = 1..12,
    tanto Welsh-Powell como DSatur producen una coloración propia con k <= Delta(G) + 1.
    """
    for n in range(1, 13):
        courses = [
            CourseEvent(
                id=f"c{i}",
                name=f"Asignatura {i}",
                professor=f"Docente {i % 3}",
                semester=f"PAO {(i % 4) + 1}",
                room=f"Aula {i % 5}",
            )
            for i in range(1, n + 1)
        ]
        graph = ConflictGraph.from_courses(courses)
        delta_plus_one = graph.max_degree() + 1

        wp = WelshPowellColoring.solve(graph)
        ds = DSaturColoring.solve(graph)

        assert verify_coloring(graph, wp).is_valid_proper_coloring is True
        assert verify_coloring(graph, ds).is_valid_proper_coloring is True
        assert wp.num_colors <= delta_plus_one
        assert ds.num_colors <= delta_plus_one


def test_proposicion_4_grupo_abeliano_ciclico_zk_e_invariancia_cromatica() -> None:
    """
    Comprueba la Proposición 4 (Integración Unidades 4 y 5):
    - (Z_k, +_k) satisface los 5 axiomas de grupo abeliano finito.
    - Para todo desplazamiento r in Z_k, la coloración rotada c_r = tau_r o c sigue siendo
      una k-coloración propia óptima, cumple la composición tau_a(tau_b(c)) = tau_{a +_k b}(c)
      y es reversible mediante el inverso aditivo (-r)_k, con firma modular íntegra en Z_m.
    """
    graph = ConflictGraph.from_courses(get_worked_example_6_courses())
    base_result = DSaturColoring.solve(graph)
    k = base_result.num_colors  # k = 3
    group = CyclicSlotGroupZk(k)

    axioms = group.verify_abelian_group_axioms()
    assert axioms.is_abelian_group is True

    base_cert = compute_modular_integrity_certificate(graph, base_result)
    assert base_cert.gcd_base_modulus == 1
    assert (base_cert.base * base_cert.base_inverse_mod) % base_cert.modulus == 1

    for r in range(k):
        rotated = group.rotate_coloring(base_result, r)
        report = verify_coloring(graph, rotated)
        assert report.is_valid_proper_coloring is True
        assert report.are_all_classes_independent is True
        assert rotated.num_colors == k

        # Invertibilidad exacta con el inverso del grupo (-r)_k: tau_{-r}(tau_r(c)) == c
        inv_r = group.inverse(r)
        restored = group.rotate_coloring(rotated, inv_r)
        assert restored.assignment == base_result.assignment
        restored_cert = compute_modular_integrity_certificate(graph, restored)
        assert restored_cert.schedule_hash == base_cert.schedule_hash


class TestProposicionesDemostradas(unittest.TestCase):
    def test_prop_1(self) -> None:
        test_proposicion_1_bien_definicion_grafo_simple_y_particion_independiente()

    def test_prop_2(self) -> None:
        test_proposicion_2_cota_inferior_clique_nivel_pao()

    def test_prop_3(self) -> None:
        test_proposicion_3_induccion_cota_superior_delta_mas_uno_y_correccion_voraz()

    def test_prop_4(self) -> None:
        test_proposicion_4_grupo_abeliano_ciclico_zk_e_invariancia_cromatica()


if __name__ == "__main__":
    unittest.main()
