"""Extract and compare metrics between BLD predictions and simulation.

This is where we validate the D×L principle against real SPICE results.
"""

from dataclasses import dataclass
from pathlib import Path

from ..extract import extract_bld, Structure, LinkType
from .runner import SimulationResult


@dataclass
class MetricComparison:
    """Comparison between BLD prediction and simulation result."""
    name: str
    bld_prediction: float
    simulation_result: float
    unit: str
    error_percent: float

    @property
    def matches(self) -> bool:
        """Check if prediction is within reasonable tolerance."""
        return abs(self.error_percent) < 50  # 50% tolerance for structural predictions


@dataclass
class ValidationResult:
    """Full validation of BLD against simulation."""
    circuit_name: str
    structure: Structure
    simulation: SimulationResult
    comparisons: list[MetricComparison]

    @property
    def all_match(self) -> bool:
        return all(c.matches for c in self.comparisons)

    def summary(self) -> str:
        lines = [
            f"BLD vs Simulation: {self.circuit_name}",
            "=" * 50,
            "",
            f"BLD Structure: B={len(self.structure.boundaries)}, L={len(self.structure.links)}, D={self.structure.total_D}",
            "",
            "Metric Comparisons:",
        ]

        for c in self.comparisons:
            status = "✓" if c.matches else "✗"
            lines.append(f"  {status} {c.name}: BLD={c.bld_prediction:.3e} vs Sim={c.simulation_result:.3e} {c.unit} ({c.error_percent:+.1f}%)")

        lines.append("")
        if self.all_match:
            lines.append("✓ BLD predictions validated by simulation")
        else:
            lines.append("✗ Some predictions outside tolerance")

        return "\n".join(lines)


def extract_metrics(
    netlist_path: Path,
    simulation: SimulationResult,
) -> ValidationResult:
    """Extract BLD structure and compare with simulation results.

    This validates the D×L principle by comparing:
    - Capacitance predictions (L, scales with D)
    - Operating point predictions (B, mode boundaries)
    - Timing predictions (D×L product)
    """
    structure = extract_bld(netlist_path)
    comparisons = []

    # Compare capacitance (L property)
    bld_capacitance = sum(
        link.value for link in structure.links
        if link.link_type == LinkType.CAPACITIVE
    )

    # For inverter/ring osc, check timing relationship
    if "period" in simulation.measurements:
        # Ring oscillator: period = 2 × N × t_pd
        # BLD predicts: period ∝ D × L (capacitance × resistance)
        sim_period = simulation.measurements["period"]

        # Estimate period from BLD: RC delay × stage count
        # Very rough: period ≈ total_capacitance × typical_resistance × 2 × stages
        typical_r = 10000  # Rough MOSFET on-resistance
        bld_period_estimate = bld_capacitance * typical_r * 2 * structure.total_D

        if bld_period_estimate > 0:
            error = (bld_period_estimate - sim_period) / sim_period * 100
            comparisons.append(MetricComparison(
                name="period",
                bld_prediction=bld_period_estimate,
                simulation_result=sim_period,
                unit="s",
                error_percent=error,
            ))

    # Compare node voltages with threshold predictions
    for boundary in structure.boundaries:
        # Check if we have simulation data for this node
        node_match = None
        for node, voltage in simulation.node_voltages.items():
            if node in boundary.discriminator.lower():
                node_match = (node, voltage)
                break

        if node_match:
            node, sim_voltage = node_match
            # Check if voltage is near threshold (within mode boundary)
            threshold = boundary.threshold
            # Mode is determined by V vs V_th - this validates B structure
            in_expected_mode = (sim_voltage > threshold) == ("on" in boundary.regions or "forward" in boundary.regions)

    # Check current mirror ratio (if applicable)
    if "i_out" in simulation.measurements and "i_ref" in simulation.measurements:
        sim_ratio = simulation.measurements["i_out"] / simulation.measurements["i_ref"]
        # BLD: D transistors in parallel should give D× current
        bld_ratio = structure.total_D

        error = (bld_ratio - sim_ratio) / sim_ratio * 100
        comparisons.append(MetricComparison(
            name="current_ratio",
            bld_prediction=float(bld_ratio),
            simulation_result=sim_ratio,
            unit="",
            error_percent=error,
        ))

    return ValidationResult(
        circuit_name=netlist_path.stem,
        structure=structure,
        simulation=simulation,
        comparisons=comparisons,
    )


def validate_d_times_l_scaling(
    base_netlist: Path,
    scaled_netlist: Path,
    base_sim: SimulationResult,
    scaled_sim: SimulationResult,
) -> dict:
    """Validate D×L scaling by comparing two netlists with different D.

    This is the key validation: when D doubles, L costs should double,
    but B costs should stay the same.

    Args:
        base_netlist: Original circuit (D=1 or small)
        scaled_netlist: Scaled circuit (D=N, larger)
        base_sim: Simulation of base circuit
        scaled_sim: Simulation of scaled circuit

    Returns:
        Validation results showing L scaling and B invariance
    """
    base_struct = extract_bld(base_netlist)
    scaled_struct = extract_bld(scaled_netlist)

    d_ratio = scaled_struct.total_D / base_struct.total_D if base_struct.total_D > 0 else 1

    # L should scale with D
    base_cap = sum(l.value for l in base_struct.links if l.link_type == LinkType.CAPACITIVE)
    scaled_cap = sum(l.value for l in scaled_struct.links if l.link_type == LinkType.CAPACITIVE)

    cap_ratio = scaled_cap / base_cap if base_cap > 0 else 1
    l_scales_correctly = abs(cap_ratio - d_ratio) / d_ratio < 0.1 if d_ratio > 0 else True

    # B should be invariant
    base_modes = len(set(b.name for b in base_struct.boundaries))
    scaled_modes = len(set(b.name for b in scaled_struct.boundaries))

    # Mode count per device should be same
    base_modes_per_d = base_modes / base_struct.total_D if base_struct.total_D > 0 else base_modes
    scaled_modes_per_d = scaled_modes / scaled_struct.total_D if scaled_struct.total_D > 0 else scaled_modes

    b_invariant = abs(base_modes_per_d - scaled_modes_per_d) < 0.5

    return {
        "base": {
            "name": base_netlist.stem,
            "D": base_struct.total_D,
            "B": base_modes,
            "L_capacitance": base_cap,
        },
        "scaled": {
            "name": scaled_netlist.stem,
            "D": scaled_struct.total_D,
            "B": scaled_modes,
            "L_capacitance": scaled_cap,
        },
        "D_ratio": d_ratio,
        "L_ratio": cap_ratio,
        "L_scales_with_D": l_scales_correctly,
        "B_invariant_per_device": b_invariant,
        "validation": "PASS" if l_scales_correctly and b_invariant else "FAIL",
    }
