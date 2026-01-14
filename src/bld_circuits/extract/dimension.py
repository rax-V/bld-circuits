"""Dimension extraction from circuit components.

Question 3: What repeats?

For circuits, dimensions are:
- Parallel components: N transistors
- Cascaded stages: M amplifier stages
- Finger arrays: K fingers per device
- Multi-phase: P converter phases

Key property: D MULTIPLIES L, NOT B.
- L_total = D × L_single (geometric scaling)
- B_total = B_single (topological invariance)

This is the core insight validated in both VI and neural networks.
"""

from collections import Counter
import re

from ..parser.models import Component, MOSFET
from .structure import Dimension


def extract_dimensions(components: list[Component]) -> list[Dimension]:
    """Extract repetition dimensions from circuit.

    Looks for:
    1. Internal dimensions (e.g., MOSFET finger count)
    2. Named arrays (e.g., M1, M2, M3 with same model)
    3. Structural patterns
    """
    dimensions: list[Dimension] = []

    # 1. Extract internal dimensions (finger counts)
    for comp in components:
        if isinstance(comp, MOSFET) and comp.nf > 1:
            dimensions.append(Dimension(
                name=f"{comp.name}_fingers",
                extent=comp.nf,
                element_type="finger",
            ))

    # 2. Detect component arrays (same type, sequential names)
    array_dims = _detect_component_arrays(components)
    dimensions.extend(array_dims)

    return dimensions


def _detect_component_arrays(components: list[Component]) -> list[Dimension]:
    """Detect arrays of similar components.

    Looks for patterns like:
    - M1, M2, M3, M4 (numbered sequence)
    - R_array_0, R_array_1, ... (explicit array naming)
    """
    dimensions: list[Dimension] = []

    # Group by type and model
    groups: dict[tuple[str, str], list[Component]] = {}
    for comp in components:
        # Extract model for MOSFETs/BJTs, empty for passives
        model = ""
        if hasattr(comp, 'model'):
            model = comp.model

        key = (comp.component_type, model)
        if key not in groups:
            groups[key] = []
        groups[key].append(comp)

    # Check each group for array patterns
    for (comp_type, model), group in groups.items():
        if len(group) < 2:
            continue

        # Check for sequential numbering
        numbered = _extract_numbered_components(group)
        if numbered and len(numbered) >= 2:
            base_name = _get_base_name(numbered[0].name)
            dimensions.append(Dimension(
                name=f"{base_name}_array",
                extent=len(numbered),
                element_type=f"{comp_type}({model})" if model else comp_type,
            ))

    return dimensions


def _extract_numbered_components(components: list[Component]) -> list[Component]:
    """Extract components that appear to be numbered sequentially."""
    # Pattern: base_name followed by number
    pattern = re.compile(r'^([A-Za-z_]+)(\d+)$')

    numbered: list[tuple[Component, str, int]] = []
    for comp in components:
        match = pattern.match(comp.name)
        if match:
            base = match.group(1)
            num = int(match.group(2))
            numbered.append((comp, base, num))

    if not numbered:
        return []

    # Group by base name
    by_base: dict[str, list[tuple[Component, int]]] = {}
    for comp, base, num in numbered:
        if base not in by_base:
            by_base[base] = []
        by_base[base].append((comp, num))

    # Find largest sequential group
    best: list[Component] = []
    for base, items in by_base.items():
        items.sort(key=lambda x: x[1])
        if len(items) > len(best):
            best = [comp for comp, _ in items]

    return best


def _get_base_name(name: str) -> str:
    """Extract base name (without trailing numbers)."""
    match = re.match(r'^([A-Za-z_]+)\d*$', name)
    return match.group(1) if match else name


def total_dimension_multiplier(dimensions: list[Dimension]) -> int:
    """Calculate total D multiplier.

    This is what scales L costs (but NOT B costs).
    """
    if not dimensions:
        return 1
    result = 1
    for d in dimensions:
        result *= d.extent
    return result


def scale_link_cost(base_cost: float, dimensions: list[Dimension]) -> float:
    """Scale link cost by total dimension.

    L_total = D × L_base
    """
    return base_cost * total_dimension_multiplier(dimensions)


def scale_boundary_cost(base_cost: float, dimensions: list[Dimension]) -> float:
    """Boundary cost does NOT scale with D.

    B_total = B_base (topological invariance)
    """
    # This function exists to make the invariance explicit
    return base_cost  # No scaling!
