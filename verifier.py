"""
Verificador formal de propiedades matemático-discretas sobre la solución de coloración.

Este módulo comprueba computacionalmente los teoremas y proposiciones demostrados en el
Marco Teórico del proyecto:
    1. Lema del Apretón de Manos (Handshaking Lemma): sum_{v in V} deg_G(v) = 2|E|.
    2. Condición de Coloración Propia: para toda arista {u, v} in E, c(u) != c(v).
    3. Proposición 1 (Partición en Conjuntos Independientes):
       - Cobertura exhaustiva: U_{i=1}^k C_i = V
       - Disjunción mutua: C_i n C_j = 0 para i != j
       - Independencia interna: para todo i, y para todo u, v in C_i, {u, v} notin E.
    4. Proposición 2 (Cota Superior de Grado Máximo): k <= Delta(G) + 1.
    5. Proposición 3 (Cota Inferior de Clique Máximo): omega(G) <= k.
"""

from dataclasses import dataclass, field
from typing import List, Tuple
from .coloring import ColoringResult
from .graph import ConflictGraph


@dataclass
class FormalVerificationReport:
    """
    Reporte auditable de verificación formal de una coloración sobre G = (V, E).
    """

    algorithm_name: str
    is_valid_proper_coloring: bool
    is_valid_partition: bool
    are_all_classes_independent: bool
    satisfies_handshaking_lemma: bool
    satisfies_upper_bound: bool
    satisfies_lower_bound: bool
    is_provably_optimal: bool
    num_colors_used: int
    clique_lower_bound: int
    delta_plus_one_upper_bound: int
    violating_edges: List[Tuple[str, str]] = field(default_factory=list)
    certificate_messages: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "algorithm_name": self.algorithm_name,
            "is_valid_proper_coloring": self.is_valid_proper_coloring,
            "is_valid_partition": self.is_valid_partition,
            "are_all_classes_independent": self.are_all_classes_independent,
            "satisfies_handshaking_lemma": self.satisfies_handshaking_lemma,
            "satisfies_upper_bound": self.satisfies_upper_bound,
            "satisfies_lower_bound": self.satisfies_lower_bound,
            "is_provably_optimal": self.is_provably_optimal,
            "num_colors_used": self.num_colors_used,
            "clique_lower_bound": self.clique_lower_bound,
            "delta_plus_one_upper_bound": self.delta_plus_one_upper_bound,
            "violating_edges": self.violating_edges,
            "certificate_messages": self.certificate_messages,
        }


def verify_coloring(graph: ConflictGraph, result: ColoringResult) -> FormalVerificationReport:
    """
    Ejecuta la batería completa de verificaciones formales sobre la coloración obtenida.
    """
    messages: List[str] = []
    vertices = set(graph.vertices)
    n = graph.num_vertices
    m = graph.num_edges

    # 1. Verificación del Lema del Apretón de Manos: sum deg(v) == 2|E|
    sum_degrees = sum(graph.degree_sequence().values())
    handshaking_ok = sum_degrees == 2 * m
    messages.append(
        f"[Lema del Apretón de Manos] sum deg(v) = {sum_degrees} == 2|E| = {2 * m}: "
        f"{'CUMPLE' if handshaking_ok else 'FALLA'}"
    )

    # 2. Verificación de k-coloración propia: forall {u, v} in E, c(u) != c(v)
    violating_edges: List[Tuple[str, str]] = []
    for conflict in graph.get_all_conflicts():
        u, v = conflict.u_id, conflict.v_id
        if result.assignment.get(u) == result.assignment.get(v):
            violating_edges.append((u, v))

    proper_ok = (len(violating_edges) == 0) and (set(result.assignment.keys()) == vertices)
    messages.append(
        f"[Definición de Coloración Propia] Aristas monocromáticas detectadas: {len(violating_edges)} "
        f"-> {'CUMPLE' if proper_ok else 'FALLA'}"
    )

    # 3. Verificación de Proposición 1: Partición de V en conjuntos independientes
    union_classes = set()
    disjoint_ok = True
    non_empty_ok = True
    independent_ok = True

    for color_k, members in result.color_classes.items():
        if not members:
            non_empty_ok = False
        member_set = set(members)
        if not union_classes.isdisjoint(member_set):
            disjoint_ok = False
        union_classes.update(member_set)

        # Verificar que C_k es un conjunto independiente (para todo u, v in C_k, {u, v} notin E)
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                if graph.are_adjacent(members[i], members[j]):
                    independent_ok = False

    partition_ok = (union_classes == vertices) and disjoint_ok and non_empty_ok
    messages.append(
        f"[Proposición 1 - Partición e Independencia] Partición exacta de V: {partition_ok}, "
        f"Clases independientes libres de choques: {independent_ok}"
    )

    # 4. Verificación de Proposición 2 (Cota Inferior por Clique): omega(G) <= k
    k_used = result.num_colors
    max_clique = graph.find_maximum_clique()
    omega = len(max_clique)
    lower_ok = k_used >= omega
    is_optimal = (k_used == omega) and proper_ok
    messages.append(
        f"[Proposición 2 - Cota Inferior Clique] omega(G) = {omega} "
        f"({', '.join(max_clique) if max_clique else 'vacío'}) <= k = {k_used}: "
        f"{'CUMPLE' if lower_ok else 'FALLA'}"
    )

    # 5. Verificación de Proposición 3 (Cota Superior por Inducción / Voraz): k <= Delta(G) + 1
    delta = graph.max_degree()
    upper_bound = (delta + 1) if n > 0 else 0
    upper_ok = k_used <= upper_bound
    messages.append(
        f"[Proposición 3 - Cota Superior] k = {k_used} <= Delta(G) + 1 = {upper_bound}: "
        f"{'CUMPLE' if upper_ok else 'FALLA'}"
    )
    if is_optimal and n > 0:
        messages.append(
            f"[Certificado de Optimalidad Exacta] Como omega(G) = {omega} <= chi(G) <= k = {k_used}, "
            f"se demuestra formalmente que chi(G) = {k_used} es el número cromático exacto."
        )

    return FormalVerificationReport(
        algorithm_name=result.algorithm_name,
        is_valid_proper_coloring=proper_ok,
        is_valid_partition=partition_ok,
        are_all_classes_independent=independent_ok,
        satisfies_handshaking_lemma=handshaking_ok,
        satisfies_upper_bound=upper_ok,
        satisfies_lower_bound=lower_ok,
        is_provably_optimal=is_optimal,
        num_colors_used=k_used,
        clique_lower_bound=omega,
        delta_plus_one_upper_bound=upper_bound,
        violating_edges=violating_edges,
        certificate_messages=messages,
    )
