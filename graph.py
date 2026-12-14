"""
Implementación desde cero del Grafo Simple No Dirigido de Conflictos G = (V, E).

Definición Formal:
    Un grafo simple no dirigido es un par ordenado G = (V, E), donde:
    - V = {v_1, v_2, ..., v_n} es un conjunto finito no vacío de vértices (asignaturas/eventos).
    - E subseteq {{u, v} subseteq V | u != v} es un conjunto de pares no ordenados de vértices
      distintos llamados aristas (conflictos de simultaneidad).
"""

from typing import Dict, List, Optional, Set, Tuple
from src.models.course import ConflictDetail, CourseEvent, evaluate_conflict_predicate


class ConflictGraph:
    """
    Estructura de datos algebraica y combinatoria para representar el grafo G = (V, E).
    Implementada íntegramente desde cero sin librerías externas de grafos.
    """

    def __init__(self) -> None:
        # Conjunto ordenado de identificadores de vértices para indexación determinista
        self._vertex_order: List[str] = []
        # Diccionario de metadatos de cada vértice v in V
        self._vertices: Dict[str, CourseEvent] = {}
        # Lista de adyacencia: mapea cada u in V a su vecindad N_G(u) = {v in V | {u, v} in E}
        self._adj_list: Dict[str, Set[str]] = {}
        # Registro detallado de aristas con sus justificaciones lógicas P(u, v)
        self._conflicts: Dict[Tuple[str, str], ConflictDetail] = {}

    @property
    def vertices(self) -> List[str]:
        """Retorna la lista ordenada de identificadores de vértices V."""
        return list(self._vertex_order)

    @property
    def num_vertices(self) -> int:
        """Orden del grafo: |V| = n."""
        return len(self._vertex_order)

    @property
    def num_edges(self) -> int:
        """Tamaño del grafo: |E| = m."""
        return len(self._conflicts)

    def get_course(self, vertex_id: str) -> CourseEvent:
        """Obtiene el objeto CourseEvent asociado al vértice."""
        if vertex_id not in self._vertices:
            raise KeyError(f"El vértice '{vertex_id}' no pertenece a V.")
        return self._vertices[vertex_id]

    def add_vertex(self, course: CourseEvent) -> None:
        """
        Inserta un vértice v en el conjunto V validando unicidad de clave.
        Lanza ValueError si el identificador ya pertenece a V.
        """
        if course.id in self._vertices:
            raise ValueError(f"El vértice '{course.id}' ya pertenece al conjunto V.")
        self._vertex_order.append(course.id)
        self._adj_list[course.id] = set()
        self._vertices[course.id] = course

    def add_edge(self, u_id: str, v_id: str, reasons: Optional[List[str]] = None) -> None:
        """
        Inserta una arista no dirigida e = {u, v} en E.
        Garantiza las propiedades de grafo simple:
            1. Irreflexividad (sin lazos): u != v
            2. Simetría: v in N_G(u) <=> u in N_G(v)
        """
        if u_id == v_id:
            raise ValueError("Un grafo simple no admite lazos (aristas de un vértice consigo mismo).")
        if u_id not in self._vertices or v_id not in self._vertices:
            raise KeyError("Ambos extremos de la arista deben pertenecer previamente al conjunto V.")

        self._adj_list[u_id].add(v_id)
        self._adj_list[v_id].add(u_id)

        canonical_key = (u_id, v_id) if u_id < v_id else (v_id, u_id)
        edge_reasons = tuple(reasons) if reasons else ("Conflicto explícito declarado",)
        self._conflicts[canonical_key] = ConflictDetail(
            u_id=canonical_key[0],
            v_id=canonical_key[1],
            reasons=edge_reasons,
        )

    def build_conflicts_from_predicates(self) -> None:
        """
        Construye automáticamente el conjunto de aristas E evaluando el predicado
        lógico P(u, v) sobre todos los pares no ordenados {u, v} subseteq V.
        Complejidad temporal: O(|V|^2).
        """
        self._conflicts.clear()
        for v_id in self._vertex_order:
            self._adj_list[v_id].clear()

        n = len(self._vertex_order)
        for i in range(n):
            u_id = self._vertex_order[i]
            u_course = self._vertices[u_id]
            for j in range(i + 1, n):
                v_id = self._vertex_order[j]
                v_course = self._vertices[v_id]
                has_conflict, reasons = evaluate_conflict_predicate(u_course, v_course)
                if has_conflict:
                    self.add_edge(u_id, v_id, reasons)

    def neighbors(self, vertex_id: str) -> Set[str]:
        """
        Retorna el conjunto vecindad N_G(v) = {u in V | {u, v} in E}.
        """
        if vertex_id not in self._adj_list:
            raise KeyError(f"El vértice '{vertex_id}' no pertenece a V.")
        return set(self._adj_list[vertex_id])

    def are_adjacent(self, u_id: str, v_id: str) -> bool:
        """
        Verifica si {u, v} in E en tiempo promedio O(1).
        """
        if u_id not in self._adj_list or v_id not in self._adj_list:
            return False
        return v_id in self._adj_list[u_id]

    def degree(self, vertex_id: str) -> int:
        """
        Retorna el grado del vértice: deg_G(v) = |N_G(v)|.
        """
        return len(self.neighbors(vertex_id))

    def degree_sequence(self) -> Dict[str, int]:
        """
        Retorna el diccionario {v: deg_G(v)} para todo v in V.
        """
        return {v_id: len(self._adj_list[v_id]) for v_id in self._vertex_order}

    def max_degree(self) -> int:
        """
        Retorna el grado máximo del grafo: Delta(G) = max_{v in V} deg_G(v).
        Si V es vacío, retorna 0.
        """
        if not self._vertex_order:
            return 0
        return max(len(self._adj_list[v_id]) for v_id in self._vertex_order)

    def adjacency_matrix(self) -> List[List[int]]:
        """
        Construye la Matriz de Adyacencia A_G = [a_{ij}] de dimensión n x n, donde:
            a_{ij} = 1 si {v_i, v_j} in E
            a_{ij} = 0 en caso contrario.

        Propiedades algebraicas garantizadas:
            - Diagonal nula: a_{ii} = 0 para todo i in {1, ..., n}.
            - Simetría: A_G = (A_G)^T (a_{ij} = a_{ji}).
        """
        n = len(self._vertex_order)
        matrix: List[List[int]] = [[0] * n for _ in range(n)]
        for i, u_id in enumerate(self._vertex_order):
            for j, v_id in enumerate(self._vertex_order):
                if v_id in self._adj_list[u_id]:
                    matrix[i][j] = 1
        return matrix

    def find_maximum_clique(self) -> List[str]:
        """
        Encuentra un subgrafo completo máximo (clique máximo) K_omega subseteq G
        mediante el algoritmo exacto de ramificación y poda de Bron-Kerbosch con pivoteo.
        El tamaño de este conjunto es el número de clique omega(G), que constituye
        la cota inferior teórica del número cromático:
            omega(G) <= chi(G).
        """
        best_clique: List[str] = []
        order_index = {v_id: idx for idx, v_id in enumerate(self._vertex_order)}

        def bron_kerbosch(r: Set[str], p: Set[str], x: Set[str]) -> None:
            nonlocal best_clique
            if not p and not x:
                if len(r) > len(best_clique):
                    best_clique = sorted(r, key=lambda v: order_index[v])
                return

            # Selección de pivote u in P u X que maximiza |P n N_G(u)|
            union_px = p.union(x)
            pivot = max(union_px, key=lambda u: len(p.intersection(self._adj_list[u])))
            candidates = sorted(p - self._adj_list[pivot], key=lambda v: order_index[v])

            for v in candidates:
                neighbors_v = self._adj_list[v]
                bron_kerbosch(
                    r.union({v}),
                    p.intersection(neighbors_v),
                    x.intersection(neighbors_v),
                )
                p.remove(v)
                x.add(v)

        bron_kerbosch(set(), set(self._vertex_order), set())
        return best_clique

    def get_all_conflicts(self) -> List[ConflictDetail]:
        """Retorna la lista de todas las aristas con sus razones de conflicto."""
        return list(self._conflicts.values())

    @classmethod
    def from_courses(cls, courses: List[CourseEvent]) -> "ConflictGraph":
        """Método factoría que instancia G = (V, E) a partir de una lista de asignaturas."""
        graph = cls()
        for course in courses:
            graph.add_vertex(course)
        graph.build_conflicts_from_predicates()
        return graph

    def to_dict(self) -> dict:
        """Serializa el grafo completo con sus invariantes matemáticos."""
        max_clique = self.find_maximum_clique()
        return {
            "num_vertices": self.num_vertices,
            "num_edges": self.num_edges,
            "max_degree": self.max_degree(),
            "clique_number_lower_bound": len(max_clique),
            "maximum_clique": max_clique,
            "upper_bound_delta_plus_one": self.max_degree() + (1 if self.num_vertices > 0 else 0),
            "vertices": [self._vertices[v_id].to_dict() for v_id in self._vertex_order],
            "degrees": self.degree_sequence(),
            "edges": [c.to_dict() for c in self.get_all_conflicts()],
            "adjacency_matrix": self.adjacency_matrix(),
            "vertex_order": self._vertex_order,
        }
