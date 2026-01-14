"""Cost models for circuit BLD analysis.

The fundamental formula (validated in VI and neural networks):

    Total_Cost = B_cost + D × L_cost

Where:
- B_cost: Mode transitions (topological, NOT scaled by D)
- L_cost: Coupling costs (geometric, scaled by D)
- D: Dimension multiplier

This asymmetry is the core insight: D multiplies L, not B.
"""

from dataclasses import dataclass
from typing import NamedTuple

from ..extract.structure import Structure, Boundary, Link, Dimension, LinkType


class CostBreakdown(NamedTuple):
    """Detailed cost breakdown."""
    B_cost: float          # Boundary cost (topological)
    L_cost_base: float     # Link cost before D scaling
    L_cost_scaled: float   # Link cost after D scaling
    D_multiplier: int      # Total dimension multiplier
    total: float           # B + D×L
    power_W: float         # Power dissipation estimate
    delay_s: float         # Timing estimate


def calculate_B_cost(boundaries: list[Boundary]) -> float:
    """Calculate boundary (mode) cost.

    Boundary cost is TOPOLOGICAL - does not scale with D.

    For circuits, this represents:
    - Mode transition energy (switching losses)
    - Settling time after mode change
    - Control complexity
    """
    if not boundaries:
        return 0.0

    # Simple model: cost proportional to total region count
    # More sophisticated: mode transition energy calculation
    total_regions = sum(b.region_count for b in boundaries)

    # Normalize: 2 regions (binary) = 1.0 base cost
    return total_regions / 2.0


def calculate_L_cost(
    links: list[Link],
    voltage: float = 1.0,
    current: float = 1e-3,
    frequency: float = 1e6,
) -> float:
    """Calculate link (coupling) cost BEFORE dimension scaling.

    This is the per-element cost. Total = D × L_cost.

    For circuits:
    - Resistive: I²R power
    - Capacitive: ½CV²f power
    - Inductive: ½LI² energy
    """
    total = 0.0

    for link in links:
        match link.link_type:
            case LinkType.RESISTIVE:
                # I²R power loss
                total += current ** 2 * link.value
            case LinkType.CAPACITIVE:
                # ½CV²f dynamic power
                total += 0.5 * link.value * voltage ** 2 * frequency
            case LinkType.INDUCTIVE:
                # ½LI² energy per cycle
                total += 0.5 * link.value * current ** 2 * frequency
            case LinkType.THERMAL:
                # Temperature rise (not power, but affects reliability)
                power = link.properties.get("power", current * voltage)
                total += power * link.value * 0.001  # Scale to reasonable range
            case LinkType.SIGNAL:
                # RC delay contribution
                r = link.properties.get("resistance", 1000)  # Default 1k
                total += r * link.value  # RC time constant

    return total


def calculate_total_cost(
    structure: Structure,
    voltage: float = 1.0,
    current: float = 1e-3,
    frequency: float = 1e6,
) -> CostBreakdown:
    """Calculate total BLD cost with breakdown.

    The formula: Total = B + D × L

    This encodes the key insight:
    - B is topological (invariant under D)
    - L is geometric (scales with D)
    """
    # Calculate B cost (no scaling)
    B_cost = calculate_B_cost(structure.boundaries)

    # Calculate L cost (before scaling)
    L_cost_base = calculate_L_cost(
        structure.links,
        voltage=voltage,
        current=current,
        frequency=frequency,
    )

    # Get D multiplier
    D = structure.total_D

    # Scale L by D (but NOT B!)
    L_cost_scaled = D * L_cost_base

    # Total cost
    total = B_cost + L_cost_scaled

    # Physical estimates
    power_W = _estimate_power(structure.links, voltage, current, frequency) * D
    delay_s = _estimate_delay(structure.links) * D

    return CostBreakdown(
        B_cost=B_cost,
        L_cost_base=L_cost_base,
        L_cost_scaled=L_cost_scaled,
        D_multiplier=D,
        total=total,
        power_W=power_W,
        delay_s=delay_s,
    )


def _estimate_power(
    links: list[Link],
    voltage: float,
    current: float,
    frequency: float,
) -> float:
    """Estimate power dissipation from links."""
    power = 0.0

    for link in links:
        match link.link_type:
            case LinkType.RESISTIVE:
                power += current ** 2 * link.value
            case LinkType.CAPACITIVE:
                power += 0.5 * link.value * voltage ** 2 * frequency

    return power


def _estimate_delay(links: list[Link]) -> float:
    """Estimate critical path delay from links."""
    delay = 0.0

    for link in links:
        if link.link_type == LinkType.CAPACITIVE:
            # Assume driving resistance in properties or default
            r = link.properties.get("driving_resistance", 1000)
            delay += r * link.value  # RC delay
        elif link.link_type == LinkType.SIGNAL:
            r = link.properties.get("resistance", 1000)
            delay += r * link.value

    return delay


# Convenience functions for common analyses

def power_breakdown(structure: Structure, vdd: float = 1.8, freq: float = 1e9) -> dict:
    """Break down power by link type.

    Shows how D scales each component.
    """
    D = structure.total_D

    breakdown = {
        "dynamic": 0.0,   # CV²f
        "static": 0.0,    # I²R
        "D_multiplier": D,
    }

    for link in structure.links:
        if link.link_type == LinkType.CAPACITIVE:
            breakdown["dynamic"] += 0.5 * link.value * vdd ** 2 * freq
        elif link.link_type == LinkType.RESISTIVE:
            # Assume some leakage current
            i_leak = 1e-9  # 1nA typical
            breakdown["static"] += i_leak ** 2 * link.value

    # Scale by D
    breakdown["dynamic_total"] = breakdown["dynamic"] * D
    breakdown["static_total"] = breakdown["static"] * D
    breakdown["total"] = breakdown["dynamic_total"] + breakdown["static_total"]

    return breakdown


def timing_analysis(structure: Structure) -> dict:
    """Analyze timing paths.

    Shows how D affects delay.
    """
    D = structure.total_D

    analysis = {
        "capacitive_delay": 0.0,
        "D_multiplier": D,
    }

    for link in structure.links:
        if link.link_type == LinkType.CAPACITIVE:
            r = link.properties.get("driving_resistance", 1000)
            analysis["capacitive_delay"] += r * link.value

    analysis["total_delay"] = analysis["capacitive_delay"] * D

    return analysis
