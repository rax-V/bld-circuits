"""Core BLD structure definitions for circuits.

The fundamental insight: D multiplies L, not B.
- B is topological (mode count invariant under scaling)
- L is geometric (coupling scales with array size)
- D is the multiplier
"""

from dataclasses import dataclass, field
from typing import Literal
from enum import Enum


class LinkType(str, Enum):
    """Types of electrical coupling."""
    RESISTIVE = "resistive"      # I²R loss
    CAPACITIVE = "capacitive"    # ½CV²f energy
    INDUCTIVE = "inductive"      # ½LI² energy
    THERMAL = "thermal"          # P × R_th temperature rise
    SIGNAL = "signal"            # RC delay


class ModeRegion(str, Enum):
    """Operating mode regions for devices."""
    # MOSFET
    CUTOFF = "cutoff"
    LINEAR = "linear"
    SATURATION = "saturation"
    # Diode
    FORWARD = "forward"
    REVERSE = "reverse"
    # Generic
    ON = "on"
    OFF = "off"
    # Op-amp
    RAIL_HIGH = "rail_high"
    RAIL_LOW = "rail_low"
    ACTIVE = "active"


@dataclass(frozen=True)
class Boundary:
    """A boundary partitions behavior based on a discriminator value.

    In circuits, boundaries are operating mode transitions:
    - MOSFET: V_gs vs V_th selects cutoff/linear/saturation
    - Diode: V_d vs V_threshold selects forward/reverse
    - Comparator: V_in vs V_ref selects high/low

    Key property: B is TOPOLOGICAL - invariant under D scaling.
    A 10-transistor array has the same mode structure as 1 transistor.
    """
    name: str
    discriminator: str                    # e.g., "V_gs", "V_ds"
    threshold: float                      # e.g., V_th value
    regions: tuple[str, ...]              # e.g., ("cutoff", "linear", "saturation")
    component: str = ""                   # Which component this boundary belongs to

    @property
    def region_count(self) -> int:
        """Number of distinct operating regions."""
        return len(self.regions)


@dataclass(frozen=True)
class Link:
    """A link connects two nodes with electrical coupling.

    In circuits, links are:
    - Resistive: Wire resistance, component resistance
    - Capacitive: Parasitic capacitance, intentional caps
    - Inductive: Wire inductance, intentional inductors
    - Thermal: Heat flow paths
    - Signal: Information flow (for timing analysis)

    Key property: L is GEOMETRIC - scales with D.
    A 10-transistor array has 10× the capacitance of 1 transistor.
    """
    source: str
    target: str
    link_type: LinkType
    value: float                          # R in Ω, C in F, L in H, R_th in °C/W
    properties: dict = field(default_factory=dict)  # frequency, temperature, etc.

    def cost(self, current: float = 0, voltage: float = 0, frequency: float = 0) -> float:
        """Calculate the cost of this link given operating conditions.

        Returns power (W) for resistive/capacitive, energy (J) for inductive,
        temperature rise (°C) for thermal, delay (s) for signal.
        """
        match self.link_type:
            case LinkType.RESISTIVE:
                return current ** 2 * self.value  # I²R
            case LinkType.CAPACITIVE:
                return 0.5 * self.value * voltage ** 2 * frequency  # ½CV²f
            case LinkType.INDUCTIVE:
                return 0.5 * self.value * current ** 2  # ½LI²
            case LinkType.THERMAL:
                power = self.properties.get("power", 0)
                return power * self.value  # P × R_th
            case LinkType.SIGNAL:
                # RC delay model
                r = self.properties.get("resistance", 1)
                return r * self.value  # RC
            case _:
                return 0.0


@dataclass
class Dimension:
    """A dimension is an axis of homogeneous repetition.

    In circuits, dimensions are:
    - Parallel components: N transistors in parallel
    - Cascaded stages: M amplifier stages
    - Finger arrays: K fingers per transistor
    - Multi-phase: P phases in a converter

    Key property: D MULTIPLIES L, not B.
    - L_total = D × L_single (geometric scaling)
    - B_total = B_single (topological invariance)
    """
    name: str
    extent: int                           # Number of instances
    element_type: str = ""                # What's being repeated

    # These are always true by the BLD theorem, but explicit for clarity
    multiplies_L: bool = field(default=True, repr=False)
    multiplies_B: bool = field(default=False, repr=False)

    def scale_link_cost(self, single_cost: float) -> float:
        """Scale a single-element link cost by this dimension."""
        return self.extent * single_cost

    def scale_boundary_cost(self, single_cost: float) -> float:
        """Boundary cost is topological - does NOT scale with D."""
        return single_cost  # Invariant!


@dataclass
class Structure:
    """A complete BLD structure for a circuit.

    Structure S = (B, L, D) where:
    - B = set of operating mode boundaries
    - L = set of electrical coupling links
    - D = set of repetition dimensions

    The alignment cost formula:
        Total_Cost = B_cost + D × L_cost + c × D × B × L_mismatch

    Where c is the domain-specific interaction coefficient.
    """
    name: str
    boundaries: list[Boundary] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    dimensions: list[Dimension] = field(default_factory=list)

    @property
    def total_D(self) -> int:
        """Total dimension multiplier (product of all extents)."""
        if not self.dimensions:
            return 1
        result = 1
        for d in self.dimensions:
            result *= d.extent
        return result

    def total_L_cost(self, **operating_conditions) -> float:
        """Total link cost, scaled by dimensions.

        L_total = D × Σ L_i
        """
        base_cost = sum(link.cost(**operating_conditions) for link in self.links)
        return self.total_D * base_cost

    def total_B_cost(self) -> float:
        """Total boundary cost (topological, not scaled by D).

        B_total = Σ B_i  (no D multiplier!)
        """
        # For now, count boundaries as a simple metric
        # More sophisticated: mode transition energy
        return float(len(self.boundaries))

    def alignment_cost(self, **operating_conditions) -> dict:
        """Calculate full alignment cost breakdown.

        Returns dict with B_cost, L_cost, D multiplier, and total.
        """
        b_cost = self.total_B_cost()
        l_cost = self.total_L_cost(**operating_conditions)

        return {
            "B_cost": b_cost,
            "L_cost_base": l_cost / self.total_D if self.total_D else l_cost,
            "L_cost_scaled": l_cost,
            "D_multiplier": self.total_D,
            "total": b_cost + l_cost,
            # The key insight
            "note": "D multiplies L, not B"
        }

    def summary(self) -> str:
        """Human-readable structure summary."""
        lines = [
            f"Structure: {self.name}",
            f"  Boundaries (B): {len(self.boundaries)} modes",
            f"  Links (L): {len(self.links)} couplings",
            f"  Dimensions (D): {self.total_D}× multiplier",
            "",
            "  Cost formula: Total = B + D×L",
            f"  (D scales L geometrically, B is topological invariant)"
        ]
        return "\n".join(lines)
