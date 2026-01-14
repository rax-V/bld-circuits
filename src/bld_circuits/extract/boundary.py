"""Boundary extraction from circuit components.

Question 1: Where does behavior partition?

For circuits, boundaries are operating mode transitions:
- MOSFET: cutoff/linear/saturation
- Diode: forward/reverse
- BJT: cutoff/active/saturation
- Op-amp: linear/rail

Key property: Boundaries are TOPOLOGICAL.
A 10-transistor array has the same mode count as 1 transistor.
"""

from ..parser.models import Component
from .structure import Boundary


def extract_boundaries(components: list[Component]) -> list[Boundary]:
    """Extract all boundaries from circuit components.

    The boundary count is a topological property - it doesn't scale
    with array size (D). This is the key insight that distinguishes
    B from L in the cost model.
    """
    boundaries: list[Boundary] = []

    for comp in components:
        for b_dict in comp.get_boundaries():
            boundary = Boundary(
                name=b_dict["name"],
                discriminator=b_dict["discriminator"],
                threshold=b_dict["threshold"],
                regions=tuple(b_dict["regions"]),
                component=b_dict.get("component", ""),
            )
            boundaries.append(boundary)

    return boundaries


def count_mode_regions(boundaries: list[Boundary]) -> int:
    """Count total number of distinct operating regions.

    This is the topological complexity of the circuit.
    Note: This doesn't scale with D!
    """
    return sum(b.region_count for b in boundaries)


def find_mode_boundaries(components: list[Component], node: str) -> list[Boundary]:
    """Find all boundaries that depend on a given node's voltage.

    Useful for understanding which node voltages determine operating modes.
    """
    all_boundaries = extract_boundaries(components)
    return [
        b for b in all_boundaries
        if node in b.discriminator
    ]
