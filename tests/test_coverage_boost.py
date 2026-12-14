"""Pruebas adicionales de cobertura para algebra_modular.py y coloring.py."""

import pytest

from src.core.algebra_modular import (
    CyclicSlotGroupZk, compute_modular_integrity_certificate,
    euclidean_gcd, extended_gcd, modular_inverse, modular_pow,
)
from src.core.coloring import (
    ColoringResult, ColoringStep, DSaturColoring, WelshPowellColoring,
)


class FakeGraph:
    """Grafo mínimo compatible con los métodos usados por ambos algoritmos."""

    def __init__(self, vertices=(), edges=()):
        self.vertices = list(vertices)
        self.adj = {v: set() for v in self.vertices}
        for u, v in edges:
            self.adj[u].add(v)
            self.adj[v].add(u)

    def neighbors(self, v):
        return [u for u in self.vertices if u in self.adj[v]]

    def degree_sequence(self):
        return {v: len(self.adj[v]) for v in self.vertices}

    def are_adjacent(self, u, v):
        return v in self.adj[u]

    def adjacency_matrix(self):
        return [[int(v in self.adj[u]) for v in self.vertices]
                for u in self.vertices]


def assert_proper(graph, result):
    assert set(result.assignment) == set(graph.vertices)
    for u in graph.vertices:
        for v in graph.neighbors(u):
            assert result.assignment[u] != result.assignment[v]


def three_color_result():
    return ColoringResult(
        "DSatur", {"A": 1, "B": 2, "C": 3},
        {1: ["A"], 2: ["B"], 3: ["C"]}, 3,
        steps=[], initial_vertex_order=["A", "B", "C"],
    )


# ---------------- Unidad 5: teoría de números ----------------

@pytest.mark.parametrize("a,b,want", [
    (48, 18, 6), (-48, 18, 6), (48, -18, 6),
    (-48, -18, 6), (0, 7, 7), (7, 0, 7), (0, 0, 0),
])
def test_euclidean_gcd(a, b, want):
    assert euclidean_gcd(a, b) == want


@pytest.mark.parametrize("a,b", [
    (240, 46), (-240, 46), (240, -46), (-240, -46), (0, 9), (9, 0), (0, 0),
])
def test_extended_gcd_bezout(a, b):
    g, x, y = extended_gcd(a, b)
    assert a * x + b * y == g == euclidean_gcd(a, b)


@pytest.mark.parametrize("a,m,want", [
    (3, 11, 4), (-3, 11, 7), (10, 17, 12), (14, 15, 14),
])
def test_modular_inverse(a, m, want):
    inverse = modular_inverse(a, m)
    assert inverse == want
    assert (a * inverse) % m == 1


@pytest.mark.parametrize("m", [0, 1, -3])
def test_modular_inverse_invalid_modulus(m):
    with pytest.raises(ValueError, match="mayor que 1"):
        modular_inverse(3, m)


def test_modular_inverse_non_coprime():
    with pytest.raises(ValueError, match="no son coprimos"):
        modular_inverse(6, 15)


@pytest.mark.parametrize("base,exp,mod,want", [
    (2, 10, 1000, 24), (7, 0, 13, 1), (-2, 3, 5, 2),
    (2, 5, 1, 0), (3, -2, 11, 5),
])
def test_modular_pow(base, exp, mod, want):
    assert modular_pow(base, exp, mod) == want


@pytest.mark.parametrize("mod", [0, -7])
def test_modular_pow_invalid_modulus(mod):
    with pytest.raises(ValueError, match="positivo"):
        modular_pow(2, 5, mod)


def test_modular_pow_negative_exponent_without_inverse():
    with pytest.raises(ValueError, match="no son coprimos"):
        modular_pow(2, -1, 4)


# ---------------- Unidad 4: grupo cíclico Z_k ----------------

@pytest.mark.parametrize("k", [0, -1, -5])
def test_cyclic_group_invalid_order(k):
    with pytest.raises(ValueError, match="al menos 1"):
        CyclicSlotGroupZk(k)


@pytest.mark.parametrize("k", [1, 2, 5])
def test_cyclic_group_axioms(k):
    group = CyclicSlotGroupZk(k)
    report = group.verify_abelian_group_axioms()
    assert group.elements == tuple(range(k))
    assert report.closure and report.associativity
    assert report.has_identity and report.has_inverses
    assert report.commutativity and report.is_abelian_group
    assert report.identity_element == 0
    assert report.to_dict()["is_abelian_group"] is True


def test_cyclic_group_operations():
    group = CyclicSlotGroupZk(5)
    assert group.add(2, 4) == 1
    assert group.add(-2, 8) == 1
    assert group.inverse(2) == 3
    assert group.inverse(-1) == 1
    assert group.identity == 0


def test_translate_color_wraparound():
    group = CyclicSlotGroupZk(4)
    assert group.translate_color(4, 1) == 1
    assert group.translate_color(1, -1) == 4
    assert group.translate_color(2, 10) == 4


@pytest.mark.parametrize("color", [0, -1, 5])
def test_translate_color_invalid(color):
    with pytest.raises(ValueError, match="fuera del rango"):
        CyclicSlotGroupZk(4).translate_color(color, 1)


def test_rotate_coloring():
    group = CyclicSlotGroupZk(3)
    original = three_color_result()
    rotated = group.rotate_coloring(original, -1)
    assert rotated.assignment == {"A": 3, "B": 1, "C": 2}
    assert rotated.color_classes == {1: ["B"], 2: ["C"], 3: ["A"]}
    assert rotated.algorithm_name == "DSatur [Rotación Z_3 +2]"
    assert rotated.initial_vertex_order == ["A", "B", "C"]
    assert rotated.initial_vertex_order is not original.initial_vertex_order


def test_rotate_empty_coloring_returns_same_object():
    empty = ColoringResult("DSatur", {}, {}, 0)
    assert CyclicSlotGroupZk(3).rotate_coloring(empty, 2) is empty


def test_rotate_coloring_rejects_mismatched_group():
    result = ColoringResult("DSatur", {"A": 1}, {1: ["A"]}, 2)
    with pytest.raises(ValueError, match="no coincide"):
        CyclicSlotGroupZk(3).rotate_coloring(result, 1)


def test_rotate_coloring_rejects_invalid_color():
    result = ColoringResult("DSatur", {"A": 4}, {1: ["A"]}, 3)
    with pytest.raises(ValueError, match="fuera del rango"):
        CyclicSlotGroupZk(3).rotate_coloring(result, 1)


# ---------------- Certificado modular ----------------

def test_modular_integrity_certificate_hashes():
    graph = FakeGraph(["A", "B", "C"], [("A", "B"), ("B", "C")])
    result = ColoringResult(
        "DSatur", {"A": 1, "B": 2, "C": 1},
        {1: ["A", "C"], 2: ["B"]}, 2,
    )
    base, modulus = 131, 1_000_003
    cert = compute_modular_integrity_certificate(graph, result, base, modulus)

    expected_adj = (2 + base + 2 * pow(base, 2, modulus)) % modulus
    expected_schedule = (2 + 3 * base + 2 * pow(base, 2, modulus)) % modulus
    expected_combined = (
        expected_adj * pow(base, 4, modulus) + expected_schedule
    ) % modulus

    assert cert.gcd_base_modulus == 1
    assert base * cert.base_inverse_mod % modulus == 1
    assert cert.adjacency_hash == expected_adj
    assert cert.schedule_hash == expected_schedule
    assert cert.combined_signature_hex == f"Z{modulus}-0x{expected_combined:08X}"
    assert cert.to_dict()["schedule_hash"] == expected_schedule


def test_certificate_missing_color_defaults_to_zero():
    graph = FakeGraph(["A"], [])
    result = ColoringResult("WP", {}, {}, 0)
    cert = compute_modular_integrity_certificate(graph, result, 2, 7)
    assert cert.adjacency_hash == 0
    assert cert.schedule_hash == 1


def test_certificate_rejects_modulus_not_greater_than_one():
    with pytest.raises(ValueError, match="mayor que 1"):
        compute_modular_integrity_certificate(
            FakeGraph(), ColoringResult("DSatur", {}, {}, 0), modulus=1
        )


def test_certificate_rejects_non_coprime_base():
    with pytest.raises(ValueError, match="deben ser coprimos"):
        compute_modular_integrity_certificate(
            FakeGraph(), ColoringResult("DSatur", {}, {}, 0),
            base=6, modulus=15,
        )


# ---------------- Serialización de coloración ----------------

def test_coloring_step_to_dict():
    step = ColoringStep(1, "A", 2, 3, 1, [1], "explicación", ["criterio"])
    data = step.to_dict()
    assert data["assigned_color"] == 2
    assert data["neighbor_colors"] == [1]
    assert data["selection_criteria"] == ["criterio"]
    assert data["neighbor_colors"] is not step.neighbor_colors
    assert data["selection_criteria"] is not step.selection_criteria


def test_coloring_result_to_dict():
    result = three_color_result()
    data = result.to_dict()
    assert data["assignment"] == result.assignment
    assert data["color_classes"] == result.color_classes
    assert data["num_colors"] == 3
    assert data["initial_vertex_order"] == ["A", "B", "C"]
    assert data["assignment"] is not result.assignment


# ---------------- Welsh-Powell ----------------

def test_welsh_powell_empty_graph():
    result = WelshPowellColoring.solve(FakeGraph())
    assert result.assignment == {}
    assert result.color_classes == {}
    assert result.num_colors == 0


def test_welsh_powell_isolated_vertices():
    graph = FakeGraph(["A", "B", "C"], [])
    result = WelshPowellColoring.solve(graph)
    assert result.num_colors == 1
    assert result.assignment == {"A": 1, "B": 1, "C": 1}
    assert_proper(graph, result)


def test_welsh_powell_triangle_and_isolated_vertex():
    graph = FakeGraph(
        ["A", "B", "C", "D"],
        [("A", "B"), ("B", "C"), ("C", "A")],
    )
    result = WelshPowellColoring.solve(graph)
    assert result.initial_vertex_order == ["A", "B", "C", "D"]
    assert result.num_colors == 3
    assert result.assignment == {"A": 1, "B": 2, "C": 3, "D": 1}
    assert result.steps[-1].neighbor_colors == [1, 2]
    assert result.steps[-1].saturation_degree == 2
    assert_proper(graph, result)


def test_welsh_powell_starts_with_highest_degree_vertex():
    graph = FakeGraph(
        ["A", "B", "C", "D"],
        [("B", "A"), ("B", "C"), ("B", "D")],
    )
    result = WelshPowellColoring.solve(graph)
    assert result.initial_vertex_order[0] == "B"
    assert_proper(graph, result)


# ---------------- DSatur ----------------

def test_dsatur_empty_graph():
    result = DSaturColoring.solve(FakeGraph())
    assert result.assignment == {}
    assert result.color_classes == {}
    assert result.num_colors == 0


def test_dsatur_isolated_vertices():
    graph = FakeGraph(["A", "B", "C"], [])
    result = DSaturColoring.solve(graph)
    assert result.initial_vertex_order == ["A", "B", "C"]
    assert result.num_colors == 1
    assert_proper(graph, result)


def test_dsatur_triangle_tie_break_and_third_color():
    graph = FakeGraph(
        ["A", "B", "C"],
        [("A", "B"), ("B", "C"), ("A", "C")],
    )
    result = DSaturColoring.solve(graph)
    assert result.initial_vertex_order == ["A", "B", "C"]
    assert result.assignment == {"A": 1, "B": 2, "C": 3}
    assert any(
        "Persistió el empate" in criterion
        for criterion in result.steps[0].selection_criteria
    )
    assert result.steps[-1].neighbor_colors == [1, 2]
    assert_proper(graph, result)


def test_dsatur_static_degree_breaks_tie():
    graph = FakeGraph(
        ["L1", "CENTER", "L2", "L3"],
        [("CENTER", "L1"), ("CENTER", "L2"), ("CENTER", "L3")],
    )
    result = DSaturColoring.solve(graph)
    assert result.initial_vertex_order[0] == "CENTER"
    assert any(
        "El empate se resolvió por el mayor grado estático"
        in criterion
        for criterion in result.steps[0].selection_criteria
    )
    assert result.num_colors == 2
    assert_proper(graph, result)


def test_dsatur_single_remaining_candidate():
    graph = FakeGraph(["A", "B"], [("A", "B")])
    result = DSaturColoring.solve(graph)
    assert result.initial_vertex_order == ["A", "B"]
    assert result.steps[1].selection_criteria[0] == (
        "Grado de saturación máximo: 1."
    )
    assert result.assignment == {"A": 1, "B": 2}
    assert_proper(graph, result)


def test_dsatur_step_serialization_contains_criteria():
    graph = FakeGraph(["A", "B", "C"], [("A", "B"), ("B", "C")])
    result = DSaturColoring.solve(graph)
    data = result.to_dict()
    assert len(data["steps"]) == 3
    assert all(step["selection_criteria"] for step in data["steps"])
    assert_proper(graph, result)
