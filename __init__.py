"""Núcleo matemático-discreto: Grafos, coloración, estructuras algebraicas (U4), teoría de números (U5) y verificación formal."""

from .algebra_modular import (
    CyclicSlotGroupZk,
    GroupAxiomsReport,
    ModularIntegrityCertificate,
    compute_modular_integrity_certificate,
    euclidean_gcd,
    extended_gcd,
    modular_inverse,
    modular_pow,
)
from .coloring import ColoringResult, ColoringStep, DSaturColoring, WelshPowellColoring
from .graph import ConflictGraph
from .verifier import FormalVerificationReport, verify_coloring

__all__ = [
    "ConflictGraph",
    "ColoringStep",
    "ColoringResult",
    "WelshPowellColoring",
    "DSaturColoring",
    "FormalVerificationReport",
    "verify_coloring",
    "CyclicSlotGroupZk",
    "GroupAxiomsReport",
    "ModularIntegrityCertificate",
    "euclidean_gcd",
    "extended_gcd",
    "modular_inverse",
    "modular_pow",
    "compute_modular_integrity_certificate",
]
