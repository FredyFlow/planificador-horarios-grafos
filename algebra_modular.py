"""
Integración de Unidad 4 (Estructuras Algebraicas) y Unidad 5 (Teoría de Números)
aplicadas al Planificador de Horarios mediante Coloración de Grafos.

Fundamento Matemático:
1. Unidad 4 — Grupo Abeliano Cíclico (Z_k, +_k):
   Dada una k-coloración propia c: V -> {1, ..., k}, el conjunto Z_k = {0, 1, ..., k-1}
   con la suma módulo k (a +_k b = (a + b) mod k) constituye un grupo abeliano finito.
   La acción de traslación tau_r(x) = (((x - 1) +_k (r mod k)) + 1) induce una familia
   de permutaciones libres de conflictos que permite rotar cíclicamente las franjas
   horarias en tiempo O(|V|) preservando exactamente la validez e independencia cromática.

2. Unidad 5 — Teoría de Números y Aritmética Modular en Z_m:
   Implementación desde cero del Algoritmo de Euclides gcd(a, b), Algoritmo de Euclides
   Extendido para inversos multiplicativos modulares a^{-1} mod m (cuando gcd(a, m) = 1),
   exponenciación modular binaria rápida base^exp mod m, y hash polinomial modular H(G, c)
   para certificar la integridad de la matriz de adyacencia A_G y del horario generado.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
from .coloring import ColoringResult
from .graph import ConflictGraph


# =============================================================================
# UNIDAD 5: TEORÍA DE NÚMEROS (ALGORITMO DE EUCLIDES Y ARITMÉTICA MODULAR)
# =============================================================================


def euclidean_gcd(a: int, b: int) -> int:
    """
    Calcula el Máximo Común Divisor gcd(a, b) desde cero mediante el
    Algoritmo de Euclides iterativo: gcd(a, b) = gcd(b, a mod b).
    Complejidad temporal: O(log(min(|a|, |b|))).
    """
    x, y = abs(int(a)), abs(int(b))
    while y != 0:
        x, y = y, x % y
    return x


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """
    Algoritmo de Euclides Extendido implementado desde cero.
    Retorna la terna (g, x, y) que satisface la Identidad de Bézout:
        a * x + b * y = g = gcd(a, b).
    """
    old_r, r = int(a), int(b)
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t

    if old_r < 0:
        return -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def modular_inverse(a: int, m: int) -> int:
    """
    Calcula el inverso multiplicativo modular a^{-1} mod m tal que:
        (a * a^{-1}) === 1 (mod m).
    Existe si y solo si gcd(a, m) = 1 (a y m son coprimos).
    Lanza ValueError si m <= 1 o si gcd(a, m) != 1 (caso de borde: módulo no coprimo).
    """
    if m <= 1:
        raise ValueError("El módulo m debe ser un entero mayor que 1.")
    g, x, _ = extended_gcd(a % m, m)
    if g != 1:
        raise ValueError(
            f"No existe inverso modular: a={a} y m={m} no son coprimos (gcd={g} != 1)."
        )
    return x % m


def modular_pow(base: int, exp: int, mod: int) -> int:
    """
    Exponenciación modular binaria rápida (square-and-multiply) implementada desde cero:
        calcula (base^exp) mod mod en tiempo O(log(exp)).
    Maneja explícitamente el caso de borde matemático exp = 0: base^0 mod mod = 1 mod mod.
    """
    if mod <= 0:
        raise ValueError("El módulo debe ser un entero positivo.")
    if exp < 0:
        # Si el exponente es negativo, usamos el inverso modular de la base (requiere coprimalidad)
        inv_base = modular_inverse(base, mod)
        return modular_pow(inv_base, -exp, mod)

    if mod == 1:
        return 0

    result = 1
    current_base = base % mod
    remaining_exp = exp

    # Caso base exp == 0: el bucle no se ejecuta y retorna 1 % mod == 1
    while remaining_exp > 0:
        if remaining_exp & 1:
            result = (result * current_base) % mod
        current_base = (current_base * current_base) % mod
        remaining_exp >>= 1

    return result


# =============================================================================
# UNIDAD 4: ESTRUCTURAS ALGEBRAICAS — GRUPO ABELIANO CÍCLICO (Z_k, +_k)
# =============================================================================


@dataclass(frozen=True)
class GroupAxiomsReport:
    """Certificado de verificación de los 5 axiomas de Grupo Abeliano Finito en (Z_k, +_k)."""

    modulus_k: int
    closure: bool
    associativity: bool
    identity_element: int
    has_identity: bool
    has_inverses: bool
    commutativity: bool
    is_abelian_group: bool

    def to_dict(self) -> dict:
        return {
            "modulus_k": self.modulus_k,
            "closure": self.closure,
            "associativity": self.associativity,
            "identity_element": self.identity_element,
            "has_identity": self.has_identity,
            "has_inverses": self.has_inverses,
            "commutativity": self.commutativity,
            "is_abelian_group": self.is_abelian_group,
        }


class CyclicSlotGroupZk:
    """
    Modela la estructura algebraica de Grupo Abeliano Cíclico (Z_k, +_k) sobre las k
    franjas horarias de una k-coloración propia.
    """

    def __init__(self, k: int) -> None:
        if k < 1:
            raise ValueError("El orden k del grupo cíclico Z_k debe ser al menos 1.")
        self.k = int(k)
        self.elements: Tuple[int, ...] = tuple(range(self.k))

    def add(self, a: int, b: int) -> int:
        """Operación binaria interna +_k: (a + b) mod k."""
        return (int(a) + int(b)) % self.k

    def inverse(self, a: int) -> int:
        """Inverso aditivo (-a)_k en Z_k tal que a +_k (-a)_k = 0."""
        return (-int(a)) % self.k

    @property
    def identity(self) -> int:
        """Elemento neutro aditivo e = 0 in Z_k."""
        return 0

    def verify_abelian_group_axioms(self) -> GroupAxiomsReport:
        """
        Comprueba exhaustivamente los axiomas de Grupo Abeliano Finito sobre Z_k:
        1. Cerradura
        2. Asociatividad
        3. Existencia de neutro e = 0
        4. Existencia de inverso aditivo para todo a in Z_k
        5. Conmutatividad
        """
        elems = self.elements
        elem_set = set(elems)

        closure_ok = all(self.add(a, b) in elem_set for a in elems for b in elems)
        assoc_ok = all(
            self.add(self.add(a, b), c) == self.add(a, self.add(b, c))
            for a in elems
            for b in elems
            for c in elems
        )
        identity_ok = all(
            self.add(a, self.identity) == a and self.add(self.identity, a) == a for a in elems
        )
        inverses_ok = all(
            self.inverse(a) in elem_set
            and self.add(a, self.inverse(a)) == self.identity
            and self.add(self.inverse(a), a) == self.identity
            for a in elems
        )
        comm_ok = all(self.add(a, b) == self.add(b, a) for a in elems for b in elems)

        is_abelian = closure_ok and assoc_ok and identity_ok and inverses_ok and comm_ok
        return GroupAxiomsReport(
            modulus_k=self.k,
            closure=closure_ok,
            associativity=assoc_ok,
            identity_element=self.identity,
            has_identity=identity_ok,
            has_inverses=inverses_ok,
            commutativity=comm_ok,
            is_abelian_group=is_abelian,
        )

    def translate_color(self, color: int, shift_r: int) -> int:
        """
        Acción del elemento r mod k in Z_k sobre el conjunto de colores {1, ..., k}:
            tau_r(color) = (((color - 1) +_k (shift_r mod k)) + 1).
        """
        if not (1 <= color <= self.k):
            raise ValueError(f"El color {color} está fuera del rango {{1, ..., {self.k}}}.")
        zero_based = color - 1
        shifted = self.add(zero_based, shift_r % self.k)
        return shifted + 1

    def rotate_coloring(self, result: ColoringResult, shift_r: int) -> ColoringResult:
        """
        Aplica el automorfismo de traslación cíclica tau_r sobre una k-coloración propia
        para rotar las franjas horarias en O(|V|) conservando la independencia de cada clase.
        """
        if result.num_colors == 0:
            return result
        if result.num_colors != self.k:
            raise ValueError(
                f"El orden del grupo Z_{self.k} no coincide con num_colors={result.num_colors}."
            )

        r_mod = shift_r % self.k
        new_assignment: Dict[str, int] = {
            v_id: self.translate_color(col, r_mod) for v_id, col in result.assignment.items()
        }

        new_classes: Dict[int, List[str]] = {c_idx: [] for c_idx in range(1, self.k + 1)}
        for old_color, members in result.color_classes.items():
            rotated_color = self.translate_color(old_color, r_mod)
            new_classes[rotated_color] = list(members)

        ordered_classes = {c_idx: new_classes[c_idx] for c_idx in range(1, self.k + 1)}
        return ColoringResult(
            algorithm_name=f"{result.algorithm_name} [Rotación Z_{self.k} +{r_mod}]",
            assignment=new_assignment,
            color_classes=ordered_classes,
            num_colors=self.k,
            steps=list(result.steps),
            initial_vertex_order=list(result.initial_vertex_order),
        )


# =============================================================================
# SELLO DE INTEGRIDAD MODULAR DEL GRAFO Y DEL HORARIO EN Z_m
# =============================================================================


@dataclass(frozen=True)
class ModularIntegrityCertificate:
    """Certificado aritmético-modular del grafo de conflictos y su horario coloreado."""

    base: int
    modulus: int
    gcd_base_modulus: int
    base_inverse_mod: int
    adjacency_hash: int
    schedule_hash: int
    combined_signature_hex: str

    def to_dict(self) -> dict:
        return {
            "base": self.base,
            "modulus": self.modulus,
            "gcd_base_modulus": self.gcd_base_modulus,
            "base_inverse_mod": self.base_inverse_mod,
            "adjacency_hash": self.adjacency_hash,
            "schedule_hash": self.schedule_hash,
            "combined_signature_hex": self.combined_signature_hex,
        }


def compute_modular_integrity_certificate(
    graph: ConflictGraph,
    result: ColoringResult,
    base: int = 131,
    modulus: int = 1_000_000_007,
) -> ModularIntegrityCertificate:
    """
    Calcula un certificado de integridad en Z_{modulus} sobre la matriz de adyacencia A_G
    y el vector de asignación de franjas c(v_i), verificando coprimalidad gcd(base, modulus) = 1.

    Fórmula polinomial:
        H(S) = ( sum_{i=0}^{|S|-1} (s_i + 1) * base^i ) mod modulus
    evaluada con exponenciación modular rápida `modular_pow` implementada desde cero.
    """
    if modulus <= 1:
        raise ValueError("El módulo debe ser mayor que 1.")

    g = euclidean_gcd(base, modulus)
    if g != 1:
        raise ValueError(
            f"La base ({base}) y el módulo ({modulus}) deben ser coprimos; se obtuvo gcd={g}."
        )

    base_inv = modular_inverse(base, modulus)

    # 1. Hash polinomial sobre la triangular superior de la matriz de adyacencia A_G
    matrix = graph.adjacency_matrix()
    n = len(matrix)
    adj_acc = 0
    rolling_pow = modular_pow(base, 0, modulus)  # Caso base base^0 mod m = 1
    for i in range(n):
        row_i = matrix[i]
        for j in range(i + 1, n):
            adj_acc = (adj_acc + (row_i[j] + 1) * rolling_pow) % modulus
            rolling_pow = (rolling_pow * base) % modulus

    # 2. Hash polinomial sobre la secuencia canónica de colores asignados (c(v_1), ..., c(v_n))
    sched_acc = 0
    for idx, v_id in enumerate(graph.vertices):
        color_val = result.assignment.get(v_id, 0)
        term = ((color_val + 1) * modular_pow(base, idx, modulus)) % modulus
        sched_acc = (sched_acc + term) % modulus

    combined = ((adj_acc * modular_pow(base, n + 1, modulus)) + sched_acc) % modulus
    signature_hex = f"Z{modulus}-0x{combined:08X}"

    return ModularIntegrityCertificate(
        base=base,
        modulus=modulus,
        gcd_base_modulus=g,
        base_inverse_mod=base_inv,
        adjacency_hash=adj_acc,
        schedule_hash=sched_acc,
        combined_signature_hex=signature_hex,
    )
