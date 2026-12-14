
"""
Avance de Implementación: Algoritmos de Coloración de Grafos.

Este módulo implementa los algoritmos voraces de Welsh-Powell
y DSatur de Brélaz para resolver el problema de coloración
propia de grafos aplicado a la planificación académica.
"""

from dataclasses import dataclass, field
from typing import Dict, List
from .graph import ConflictGraph


@dataclass
class ColoringStep:
    """Representa un paso en la traza de ejecución del algoritmo."""

    step_number: int
    vertex_id: str
    assigned_color: int
    vertex_degree: int
    saturation_degree: int
    neighbor_colors: List[int]
    explanation: str

    def to_dict(self) -> Dict[str, object]:
        """Convierte el paso de coloración en un diccionario."""
        return {
            "step_number": self.step_number,
            "vertex_id": self.vertex_id,
            "assigned_color": self.assigned_color,
            "vertex_degree": self.vertex_degree,
            "saturation_degree": self.saturation_degree,
            "neighbor_colors": list(self.neighbor_colors),
            "explanation": self.explanation,
        }


@dataclass
class ColoringResult:
    """Resultado de la ejecución de un algoritmo de coloración."""

    algorithm_name: str
    assignment: Dict[str, int]
    color_classes: Dict[int, List[str]]
    num_colors: int
    steps: List[ColoringStep] = field(default_factory=list)
    initial_vertex_order: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        """Convierte el resultado de coloración en un diccionario."""
        return {
            "algorithm_name": self.algorithm_name,
            "assignment": dict(self.assignment),
            "color_classes": {
                color: list(vertices)
                for color, vertices in self.color_classes.items()
            },
            "num_colors": self.num_colors,
            "steps": [step.to_dict() for step in self.steps],
            "initial_vertex_order": list(self.initial_vertex_order),
        }


class WelshPowellColoring:
    """
    Algoritmo de Welsh-Powell (1967) por orden decreciente de grado.
    Complejidad temporal: O(|V|^2).
    """

    @staticmethod
    def solve(graph: ConflictGraph) -> ColoringResult:
        vertices = graph.vertices

        if not vertices:
            return ColoringResult("Welsh-Powell", {}, {}, 0)

        order_index = {
            vertex_id: index
            for index, vertex_id in enumerate(vertices)
        }

        degrees = graph.degree_sequence()

        sorted_vertices = sorted(
            vertices,
            key=lambda vertex_id: (
                -degrees[vertex_id],
                order_index[vertex_id],
            ),
        )

        assignment: Dict[str, int] = {}
        color_classes: Dict[int, List[str]] = {}
        steps: List[ColoringStep] = []

        current_color = 0
        step_counter = 0

        while len(assignment) < len(sorted_vertices):
            current_color += 1
            color_classes[current_color] = []

            for vertex_id in sorted_vertices:
                if vertex_id in assignment:
                    continue

                has_conflict = any(
                    graph.are_adjacent(vertex_id, neighbor_id)
                    for neighbor_id in color_classes[current_color]
                )

                if not has_conflict:
                    step_counter += 1

                    neighbor_colors = sorted({
                        assignment[neighbor_id]
                        for neighbor_id in graph.neighbors(vertex_id)
                        if neighbor_id in assignment
                    })

                    assignment[vertex_id] = current_color
                    color_classes[current_color].append(vertex_id)

                    steps.append(
                        ColoringStep(
                            step_number=step_counter,
                            vertex_id=vertex_id,
                            assigned_color=current_color,
                            vertex_degree=degrees[vertex_id],
                            saturation_degree=len(neighbor_colors),
                            neighbor_colors=neighbor_colors,
                            explanation=(
                                f"Asignado a la clase independiente "
                                f"C_{current_color}."
                            ),
                        )
                    )

        ordered_assignment = {
            vertex_id: assignment[vertex_id]
            for vertex_id in vertices
        }

        return ColoringResult(
            algorithm_name="Welsh-Powell",
            assignment=ordered_assignment,
            color_classes=color_classes,
            num_colors=current_color,
            steps=steps,
            initial_vertex_order=sorted_vertices,
        )


class DSaturColoring:
    """
    Algoritmo DSatur (Degree of Saturation - Brélaz, 1979).

    Selecciona dinámicamente el vértice con mayor grado de saturación.
    En caso de empate, utiliza el grado estático del vértice.
    """

    @staticmethod
    def _initialize_neighbor_colors(
        graph: ConflictGraph,
    ) -> Dict[str, set[int]]:
        """
        Inicializa un conjunto de colores vecinos para cada vértice.
        """
        return {
            vertex_id: set()
            for vertex_id in graph.vertices
        }

    @staticmethod
    def solve(graph: ConflictGraph) -> ColoringResult:
        """
        Ejecuta el algoritmo DSatur mediante selección dinámica
        por grado de saturación y desempate por grado estático.
        """

        vertices = graph.vertices

        if not vertices:
            return ColoringResult("DSatur", {}, {}, 0)

        # Obtener los grados estáticos de los vértices.
        degrees = graph.degree_sequence()

        # Registrar el orden original para desempates deterministas.
        order_index = {
            vertex_id: index
            for index, vertex_id in enumerate(vertices)
        }

        # Inicializar los conjuntos dinámicos de colores vecinos.
        neighbor_colors = (
            DSaturColoring._initialize_neighbor_colors(graph)
        )

        # Conjunto de vértices que todavía no tienen color.
        uncolored = set(vertices)

        assignment: Dict[str, int] = {}
        color_classes: Dict[int, List[str]] = {}
        steps: List[ColoringStep] = []
        selection_order: List[str] = []

        step_counter = 0

        # Repetir hasta colorear todos los vértices.
        while uncolored:

            # Calcular el máximo grado de saturación actual.
            max_saturation = max(
                len(neighbor_colors[vertex_id])
                for vertex_id in uncolored
            )

            # Seleccionar los vértices con máxima saturación.
            saturation_candidates = [
                vertex_id
                for vertex_id in vertices
                if (
                    vertex_id in uncolored
                    and len(neighbor_colors[vertex_id])
                    == max_saturation
                )
            ]

            # Resolver empates utilizando el mayor grado estático.
            max_degree = max(
                degrees[vertex_id]
                for vertex_id in saturation_candidates
            )

            degree_candidates = [
                vertex_id
                for vertex_id in saturation_candidates
                if degrees[vertex_id] == max_degree
            ]

            # Si persiste el empate, respetar el orden original.
            selected = min(
                degree_candidates,
                key=lambda vertex_id: order_index[vertex_id],
            )

            # Registrar los colores de los vecinos ya coloreados.
            selected_neighbor_colors = sorted(
                neighbor_colors[selected]
            )

            # Buscar el menor color positivo disponible.
            assigned_color = 1

            while assigned_color in neighbor_colors[selected]:
                assigned_color += 1

            # Determinar la razón de selección del vértice.
            if len(saturation_candidates) == 1:
                selection_reason = (
                    "mayor grado de saturación"
                )
            elif len(degree_candidates) == 1:
                selection_reason = (
                    "desempate por mayor grado estático"
                )
            else:
                selection_reason = (
                    "desempate por grado estático y orden original"
                )

            step_counter += 1

            # Asignar el color al vértice seleccionado.
            assignment[selected] = assigned_color

            color_classes.setdefault(
                assigned_color, []
            ).append(selected)

            selection_order.append(selected)

            # Registrar el paso de ejecución.
            steps.append(
                ColoringStep(
                    step_number=step_counter,
                    vertex_id=selected,
                    assigned_color=assigned_color,
                    vertex_degree=degrees[selected],
                    saturation_degree=len(
                        selected_neighbor_colors
                    ),
                    neighbor_colors=selected_neighbor_colors,
                    explanation=(
                        f"Seleccionado por {selection_reason}; "
                        f"d_sat={len(selected_neighbor_colors)}, "
                        f"deg_G={degrees[selected]}. "
                        f"Se asigna el menor color positivo disponible: "
                        f"{assigned_color}."
                    ),
                )
            )

            # Retirar el vértice del conjunto no coloreado.
            uncolored.remove(selected)

            # Actualizar los conjuntos de colores de sus vecinos.
            for neighbor_id in graph.neighbors(selected):

                if neighbor_id in uncolored:
                    neighbor_colors[neighbor_id].add(
                        assigned_color
                    )

        # Ordenar la asignación según los vértices originales.
        ordered_assignment = {
            vertex_id: assignment[vertex_id]
            for vertex_id in vertices
        }

        return ColoringResult(
            algorithm_name="DSatur",
            assignment=ordered_assignment,
            color_classes=color_classes,
            num_colors=len(color_classes),
            steps=steps,
            initial_vertex_order=selection_order,
        )
