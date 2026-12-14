"""
Sección 6.3 del Instructivo Fase II:
Casos de borde matemáticamente significativos para Teoría de Grafos (U3),
Estructuras Algebraicas (U4) y Teoría de Números (U5):
- Conjunto vacío V = 0
- Grafo sin aristas E = 0
- Grafo completo K_5
- Ciclo impar C_5 y Grafo Corona Bipartito S_3^0 (ventaja de DSatur sobre Welsh-Powell)
- Exponente cero en exponenciación modular (base^0 mod m = 1)
- Módulo no coprimo (gcd(a, m) != 1) en inverso modular y firma de integridad
"""

import unittest
from src.core.algebra_modular import (
    CyclicSlotGroupZk,
    compute_modular_integrity_certificate,
    euclidean_gcd,
    modular_inverse,
    modular_pow,
)
from src.core.coloring import DSaturColoring, WelshPowellColoring
from src.core.graph import ConflictGraph
from src.core.verifier import verify_coloring
from src.models.course import CourseEvent


def test_borde_conjunto_vacio_grafo_nulo_v0() -> None:
    """Caso de borde 1: Conjunto vacío V = 0 => |E| = 0, Delta(G) = 0, k = 0."""
    graph = ConflictGraph.from_courses([])
    assert graph.num_vertices == 0
    assert graph.num_edges == 0
    assert graph.max_degree() == 0

    wp = WelshPowellColoring.solve(graph)
    ds = DSaturColoring.solve(graph)
    assert wp.num_colors == 0
    assert ds.num_colors == 0
    assert verify_coloring(graph, wp).is_valid_proper_coloring is True


def test_borde_grafo_sin_aristas_independiente_n4() -> None:
    """Caso de borde 2: Grafo sin aristas E = 0 => chi(G) = 1."""
    courses = [
        CourseEvent(f"v{i}", f"Curso {i}", f"Doc {i}", f"PAO {i}", f"Aula {i}")
        for i in range(1, 5)
    ]
    graph = ConflictGraph.from_courses(courses)
    assert graph.num_edges == 0
    assert WelshPowellColoring.solve(graph).num_colors == 1
    assert DSaturColoring.solve(graph).num_colors == 1


def test_borde_grafo_completo_k5() -> None:
    """Caso de borde 3: Grafo completo K_5 => |E| = 10, omega(K_5) = chi(K_5) = 5 = Delta + 1."""
    courses = [
        CourseEvent(f"v{i}", f"Curso {i}", f"Doc {i}", "PAO 3", f"Aula {i}")
        for i in range(1, 6)
    ]
    graph = ConflictGraph.from_courses(courses)
    assert graph.num_edges == 10
    wp = WelshPowellColoring.solve(graph)
    ds = DSaturColoring.solve(graph)
    assert wp.num_colors == 5
    assert ds.num_colors == 5
    assert verify_coloring(graph, ds).is_provably_optimal is True


def test_borde_ciclo_impar_c5_y_corona_bipartita_s3() -> None:
    """
    Caso de borde 4:
    - Ciclo impar C_5: omega(C_5) = 2 pero chi(C_5) = 3.
    - Corona bipartita S_3^0 = K_{3,3} \\ M: Welsh-Powell usa 3 colores y DSatur logra chi = 2.
    """
    c5 = ConflictGraph()
    for i in range(1, 6):
        c5.add_vertex(CourseEvent(f"v{i}", f"M{i}", f"D{i}", f"P{i}", f"A{i}"))
    for u, v in [("v1", "v2"), ("v2", "v3"), ("v3", "v4"), ("v4", "v5"), ("v5", "v1")]:
        c5.add_edge(u, v)
    assert DSaturColoring.solve(c5).num_colors == 3

    crown = ConflictGraph()
    for vid in ["a1", "b1", "a2", "b2", "a3", "b3"]:
        crown.add_vertex(CourseEvent(vid, vid, vid, vid, vid))
    for u, v in [("a1", "b2"), ("a1", "b3"), ("a2", "b1"), ("a2", "b3"), ("a3", "b1"), ("a3", "b2")]:
        crown.add_edge(u, v)
    assert WelshPowellColoring.solve(crown).num_colors == 3
    assert DSaturColoring.solve(crown).num_colors == 2


def test_borde_u4_u5_exponente_cero_y_modulo_no_coprimo() -> None:
    """
    Caso de borde 5 (Unidades 4 y 5):
    - Exponente cero: base^0 mod m == 1 para cualquier base (incluso 0^0 -> 1 en álgebra discreta).
    - Exponente negativo con base coprima: a^{-1} mod m coincide con modular_pow(a, -1, m).
    - Módulo no coprimo (gcd(6, 9) = 3 != 1): rechaza inverso modular y firma de integridad.
    - Orden inválido k = 0 en grupo Z_k: lanza ValueError.
    """
    assert modular_pow(131, 0, 1_000_000_007) == 1
    assert modular_pow(0, 0, 97) == 1
    assert modular_pow(7, -1, 11) == modular_inverse(7, 11) == 8  # 7 * 8 = 56 === 1 (mod 11)
    assert euclidean_gcd(6, 9) == 3

    # Módulo no coprimo en modular_inverse
    non_coprime_raised = False
    try:
        modular_inverse(6, 9)
    except ValueError:
        non_coprime_raised = True
    assert non_coprime_raised is True

    # Módulo no coprimo en certificado de integridad del grafo
    g = ConflictGraph()
    g.add_vertex(CourseEvent("v1", "M1", "D1", "PAO 3", "A1"))
    res = DSaturColoring.solve(g)
    cert_non_coprime_raised = False
    try:
        compute_modular_integrity_certificate(g, res, base=6, modulus=9)
    except ValueError:
        cert_non_coprime_raised = True
    assert cert_non_coprime_raised is True

    # Orden k = 0 inválido en Z_k
    invalid_group_raised = False
    try:
        CyclicSlotGroupZk(0)
    except ValueError:
        invalid_group_raised = True
    assert invalid_group_raised is True


def test_borde_unicidad_vertices_y_prohibicion_lazos() -> None:
    """Caso de borde 6: Rechazo de vértices duplicados y de lazos (u == v)."""
    g = ConflictGraph()
    c1 = CourseEvent("v1", "Curso 1", "Doc 1", "PAO 1", "Aula 1")
    g.add_vertex(c1)

    dup_raised = False
    try:
        g.add_vertex(c1)
    except ValueError:
        dup_raised = True
    assert dup_raised is True

    loop_raised = False
    try:
        g.add_edge("v1", "v1")
    except ValueError:
        loop_raised = True
    assert loop_raised is True

    # Verificación de serialización completa to_dict() y consulta de vértices/aristas
    c2 = CourseEvent("v2", "Curso 2", "Doc 1", "PAO 2", "Aula 2", ("SW-2A",))
    g.add_vertex(c2)
    g.build_conflicts_from_predicates()
    assert g.get_course("v1").id == "v1"
    g_dict = g.to_dict()
    assert g_dict["num_vertices"] == 2 and g_dict["num_edges"] == 1

    ds = DSaturColoring.solve(g)
    assert ds.to_dict()["num_colors"] == 2
    verif = verify_coloring(g, ds)
    assert verif.to_dict()["is_valid_proper_coloring"] is True

    zk = CyclicSlotGroupZk(ds.num_colors)
    assert zk.verify_abelian_group_axioms().to_dict()["is_abelian_group"] is True
    cert = compute_modular_integrity_certificate(g, ds)
    assert cert.to_dict()["gcd_base_modulus"] == 1


class TestCasosBordeProyectoFinal(unittest.TestCase):
    def test_vacio(self) -> None:
        test_borde_conjunto_vacio_grafo_nulo_v0()

    def test_sin_aristas(self) -> None:
        test_borde_grafo_sin_aristas_independiente_n4()

    def test_k5(self) -> None:
        test_borde_grafo_completo_k5()

    def test_c5_y_corona(self) -> None:
        test_borde_ciclo_impar_c5_y_corona_bipartita_s3()

    def test_u4_u5_bordes(self) -> None:
        test_borde_u4_u5_exponente_cero_y_modulo_no_coprimo()

    def test_unicidad_y_lazos(self) -> None:
        test_borde_unicidad_vertices_y_prohibicion_lazos()

    def test_homomorfismo_accion_zk(self) -> None:
        """Verifica tau_a(tau_b(x)) == tau_{(a+b) mod k}(x) en Z_6."""
        zk = CyclicSlotGroupZk(6)
        for x in range(1, 7):
            assert zk.translate_color(zk.translate_color(x, 2), 5) == zk.translate_color(x, 7)

    def test_euclides_identidad_bezout(self) -> None:
        """Verifica a*x + b*y == gcd(a, b) para primos grandes."""
        from src.core.algebra_modular import extended_gcd
        g, x, y = extended_gcd(131, 1_000_000_007)
        assert g == 1 and (131 * x + 1_000_000_007 * y) == 1

    def test_exponente_negativo_no_coprimo_falla(self) -> None:
        """Verifica que base^{-2} mod m lance ValueError si gcd(base, m) != 1."""
        raised = False
        try:
            modular_pow(6, -2, 9)
        except ValueError:
            raised = True
        assert raised is True


if __name__ == "__main__":
    unittest.main()
