
from dataclasses import dataclass, field
from typing import Dict, List
from .graph import ConflictGraph


@dataclass
class ColoringStep:
    step_number: int
    vertex_id: str
    assigned_color: int
    vertex_degree: int
    saturation_degree: int
    neighbor_colors: List[int]
    explanation: str
    selection_criteria: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        return {
            "step_number": self.step_number,
            "vertex_id": self.vertex_id,
            "assigned_color": self.assigned_color,
            "vertex_degree": self.vertex_degree,
            "saturation_degree": self.saturation_degree,
            "neighbor_colors": list(self.neighbor_colors),
            "explanation": self.explanation,
            "selection_criteria": list(self.selection_criteria),
        }


@dataclass
class ColoringResult:
    algorithm_name: str
    assignment: Dict[str, int]
    color_classes: Dict[int, List[str]]
    num_colors: int
    steps: List[ColoringStep] = field(default_factory=list)
    initial_vertex_order: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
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

    @staticmethod
    def _initialize_neighbor_colors(
        graph: ConflictGraph,
    ) -> Dict[str, set[int]]:
        return {
            vertex_id: set()
            for vertex_id in graph.vertices
        }

    @staticmethod
    def solve(graph: ConflictGraph) -> ColoringResult:

        vertices = graph.vertices

        if not vertices:
            return ColoringResult("DSatur", {}, {}, 0)

        degrees = graph.degree_sequence()

        order_index = {
            vertex_id: index
            for index, vertex_id in enumerate(vertices)
        }

        neighbor_colors = (
            DSaturColoring._initialize_neighbor_colors(graph)
        )

        uncolored = set(vertices)

        assignment: Dict[str, int] = {}
        color_classes: Dict[int, List[str]] = {}
        steps: List[ColoringStep] = []
        selection_order: List[str] = []

        step_counter = 0

        while uncolored:

            max_saturation = max(
                len(neighbor_colors[vertex_id])
                for vertex_id in uncolored
            )

            saturation_candidates = [
                vertex_id
                for vertex_id in vertices
                if (
                    vertex_id in uncolored
                    and len(neighbor_colors[vertex_id])
                    == max_saturation
                )
            ]

            max_degree = max(
                degrees[vertex_id]
                for vertex_id in saturation_candidates
            )

            degree_candidates = [
                vertex_id
                for vertex_id in saturation_candidates
                if degrees[vertex_id] == max_degree
            ]

            selected = min(
                degree_candidates,
                key=lambda vertex_id: order_index[vertex_id],
            )

            selected_neighbor_colors = sorted(
                neighbor_colors[selected]
            )

            assigned_color = 1

            while assigned_color in neighbor_colors[selected]:
                assigned_color += 1

            selection_criteria = [
                f"Grado de saturación máximo: {max_saturation}.",
                (
                    "Vértices candidatos: "
                    f"{', '.join(saturation_candidates)}."
                ),
            ]

            if len(saturation_candidates) == 1:
                selection_criteria.append(
                    "El vértice fue seleccionado por tener "
                    "el mayor grado de saturación."
                )
            else:
                selection_criteria.append(
                    "Se aplicó el desempate mediante el mayor "
                    f"grado estático: deg_G={max_degree}."
                )

                selection_criteria.append(
                    "Candidatos después del desempate: "
                    f"{', '.join(degree_candidates)}."
                )

                if len(degree_candidates) == 1:
                    selection_criteria.append(
                        "El empate se resolvió por el mayor "
                        "grado estático."
                    )
                else:
                    selection_criteria.append(
                        "Persistió el empate; se seleccionó el "
                        "primer vértice según el orden original."
                    )

            selection_criteria.append(
                "Colores utilizados por los vecinos ya coloreados: "
                f"{selected_neighbor_colors}."
            )

            selection_criteria.append(
                f"Se asignó el color {assigned_color}, que es el "
                "menor entero positivo disponible."
            )

            step_counter += 1

            assignment[selected] = assigned_color

            color_classes.setdefault(
                assigned_color, []
            ).append(selected)

            selection_order.append(selected)

            steps.append(
                ColoringStep(
                    step_number=step_counter,
                    vertex_id=selected,
                    assigned_color=assigned_color,
                    vertex_degree=degrees[selected],
                    saturation_degree=len(selected_neighbor_colors),
                    neighbor_colors=selected_neighbor_colors,
                    explanation=" ".join(selection_criteria),
                    selection_criteria=selection_criteria,
                )
            )

            uncolored.remove(selected)

            for neighbor_id in graph.neighbors(selected):
                if neighbor_id in uncolored:
                    neighbor_colors[neighbor_id].add(
                        assigned_color
                    )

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
