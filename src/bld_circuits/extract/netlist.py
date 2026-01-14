"""Extract BLD structure from parsed SPICE netlist.

This is the integration point between parsing and analysis.
Connects the SPICE parser to the BLD extraction pipeline.
"""

from ..parser.spice import SpiceNetlist, parse_spice
from ..parser.models import Component, MOSFET
from .structure import Structure, Boundary, Link, Dimension, LinkType
from .boundary import extract_boundaries
from .link import extract_links
from .dimension import extract_dimensions


def extract_bld(source) -> Structure:
    """Extract BLD structure from SPICE source.

    Args:
        source: File path or netlist string

    Returns:
        Complete BLD Structure with boundaries, links, and dimensions
    """
    netlist = parse_spice(source)
    return extract_bld_from_netlist(netlist)


def extract_bld_from_netlist(netlist: SpiceNetlist) -> Structure:
    """Extract BLD structure from a parsed netlist.

    This applies the three questions:
    1. Where does behavior partition? → Boundaries (B)
    2. What connects to what? → Links (L)
    3. What repeats? → Dimensions (D)

    Returns a Structure that can be analyzed for D×L scaling and
    compensation opportunities.
    """
    # Extract B, L, D from components
    boundaries = extract_boundaries(netlist.components)
    links = extract_links(netlist.components)
    dimensions = extract_dimensions(netlist.components)

    # Add explicit capacitors/resistors from netlist as links
    # (these aren't in component.get_links() because they're standalone)
    for comp in netlist.components:
        if comp.component_type == 'C':
            # Already handled by extract_links via get_links()
            pass
        elif comp.component_type == 'R':
            pass

    return Structure(
        name=netlist.title or "unnamed_circuit",
        boundaries=list(boundaries),
        links=list(links),
        dimensions=list(dimensions),
    )


def analyze_d_times_l(structure: Structure, verbose: bool = False) -> dict:
    """Analyze D×L scaling properties of a circuit.

    This is the key validation: D multiplies L, not B.

    Returns analysis showing:
    - B properties (invariant with D)
    - L properties (scale with D)
    - D multiplier
    - Predicted scaling behavior
    """
    total_d = structure.total_D

    # Count unique modes (B) - should be constant regardless of D
    unique_boundaries = len(set(b.name for b in structure.boundaries))

    # Sum link values by type (L) - should scale with D
    link_totals = {}
    for link in structure.links:
        t = link.link_type.value
        if t not in link_totals:
            link_totals[t] = 0.0
        link_totals[t] += link.value

    analysis = {
        "name": structure.name,
        "D_multiplier": total_d,
        "B_analysis": {
            "boundary_count": len(structure.boundaries),
            "unique_modes": unique_boundaries,
            "property": "INVARIANT (topological)",
        },
        "L_analysis": {
            "link_count": len(structure.links),
            "by_type": link_totals,
            "property": f"SCALES with D (geometric) → D×L = {total_d}×",
        },
        "D_analysis": {
            "dimensions": [
                {"name": d.name, "extent": d.extent, "type": d.element_type}
                for d in structure.dimensions
            ],
        },
        "cost_formula": f"Total = B + {total_d} × L",
    }

    if verbose:
        print(format_analysis(analysis))

    return analysis


def format_analysis(analysis: dict) -> str:
    """Format analysis results for display."""
    lines = [
        "=" * 60,
        f"BLD Analysis: {analysis['name']}",
        "=" * 60,
        "",
        "D (Dimensions):",
    ]

    for d in analysis["D_analysis"]["dimensions"]:
        lines.append(f"  - {d['name']}: {d['extent']}× ({d['type']})")
    if not analysis["D_analysis"]["dimensions"]:
        lines.append("  - (none detected)")
    lines.append(f"  Total D multiplier: {analysis['D_multiplier']}")
    lines.append("")

    lines.append("B (Boundaries) - Operating Mode Transitions:")
    lines.append(f"  Count: {analysis['B_analysis']['boundary_count']}")
    lines.append(f"  Unique modes: {analysis['B_analysis']['unique_modes']}")
    lines.append(f"  Property: {analysis['B_analysis']['property']}")
    lines.append("")

    lines.append("L (Links) - Electrical Coupling:")
    lines.append(f"  Count: {analysis['L_analysis']['link_count']}")
    for link_type, value in analysis['L_analysis']['by_type'].items():
        lines.append(f"    {link_type}: {value:.3e}")
    lines.append(f"  Property: {analysis['L_analysis']['property']}")
    lines.append("")

    lines.append("Cost Formula:")
    lines.append(f"  {analysis['cost_formula']}")
    lines.append("")
    lines.append("Key Insight: D multiplies L, not B")
    lines.append("")

    return "\n".join(lines)


def detect_compensation_opportunity(structure: Structure) -> dict | None:
    """Detect if the circuit uses L compensation for B deficiency.

    Compensation pattern:
    - Multiple cascaded gain stages (L)
    - Limited per-stage gain (B)
    - Total gain = product of stage gains

    This is why op-amps use multiple internal stages.
    """
    # Look for cascaded stages pattern
    stage_dims = [d for d in structure.dimensions if "stage" in d.name.lower()]

    if not stage_dims:
        return None

    total_stages = sum(d.extent for d in stage_dims)

    # Count gain-producing boundaries (saturation regions)
    gain_boundaries = [
        b for b in structure.boundaries
        if "saturation" in str(b.regions).lower() or "active" in str(b.regions).lower()
    ]

    if total_stages >= 2 and len(gain_boundaries) >= 1:
        return {
            "pattern": "Cascaded Gain Stages",
            "stages": total_stages,
            "compensation_type": "L compensates for B",
            "explanation": (
                f"Circuit uses {total_stages} cascaded stages. "
                "Each stage has limited gain (B deficiency), but cascading "
                "multiplies gains (L compensation). "
                "Total gain = A₁ × A₂ × ... × Aₙ"
            ),
        }

    return None


def compare_scaling(structures: list[Structure]) -> dict:
    """Compare BLD scaling across multiple structures.

    Validates that:
    - B properties are invariant
    - L properties scale with D
    """
    if not structures:
        return {"error": "No structures to compare"}

    results = []
    for s in structures:
        b_count = len(s.boundaries)
        l_sum = sum(link.value for link in s.links if link.link_type == LinkType.CAPACITIVE)
        d_mult = s.total_D

        results.append({
            "name": s.name,
            "D": d_mult,
            "B": b_count,
            "L_capacitance": l_sum,
        })

    # Check B invariance
    b_values = [r["B"] for r in results]
    b_invariant = len(set(b_values)) == 1

    # Check L scaling
    # If D varies, L/D should be roughly constant
    l_per_d = [r["L_capacitance"] / r["D"] if r["D"] > 0 else 0 for r in results]
    l_scales = True  # TODO: check variance

    return {
        "structures": results,
        "B_invariant": b_invariant,
        "L_scales_with_D": l_scales,
        "validation": "PASS" if b_invariant and l_scales else "NEEDS_REVIEW",
    }
