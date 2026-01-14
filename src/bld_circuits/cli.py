"""Command-line interface for bld-circuits."""

import argparse
import json
import sys
from pathlib import Path

from .parser import parse_spice
from .extract import (
    extract_boundaries,
    extract_links,
    extract_dimensions,
    Structure,
    extract_bld,
    analyze_d_times_l,
    detect_compensation_opportunity,
)
from .predict import calculate_total_cost


def main():
    parser = argparse.ArgumentParser(
        prog="bld-circuits",
        description="BLD structural analysis for electrical circuits",
        epilog="Core insight: D multiplies L, not B.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Extract command
    extract_parser = subparsers.add_parser("extract", help="Extract BLD structure from netlist")
    extract_parser.add_argument("netlist", type=Path, help="SPICE netlist file")
    extract_parser.add_argument("--output", "-o", type=Path, help="Output JSON file")
    extract_parser.add_argument("--verbose", "-v", action="store_true")

    # Predict command
    predict_parser = subparsers.add_parser("predict", help="Predict circuit performance")
    predict_parser.add_argument("netlist", type=Path, help="SPICE netlist file")
    predict_parser.add_argument("--vdd", type=float, default=1.8, help="Supply voltage (V)")
    predict_parser.add_argument("--freq", type=float, default=1e9, help="Operating frequency (Hz)")
    predict_parser.add_argument("--verbose", "-v", action="store_true")

    # Analyze command (full pipeline)
    analyze_parser = subparsers.add_parser("analyze", help="Full BLD analysis")
    analyze_parser.add_argument("netlist", type=Path, help="SPICE netlist file")
    analyze_parser.add_argument("--vdd", type=float, default=1.8, help="Supply voltage (V)")
    analyze_parser.add_argument("--freq", type=float, default=1e9, help="Operating frequency (Hz)")
    analyze_parser.add_argument("--verbose", "-v", action="store_true")

    # BLD command (quick D×L analysis)
    bld_parser = subparsers.add_parser("bld", help="Quick BLD D×L analysis")
    bld_parser.add_argument("netlist", type=Path, help="SPICE netlist file")
    bld_parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    if args.command == "extract":
        cmd_extract(args)
    elif args.command == "predict":
        cmd_predict(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "bld":
        cmd_bld(args)


def cmd_extract(args):
    """Extract BLD structure from netlist."""
    netlist = parse_spice(args.netlist)

    boundaries = extract_boundaries(netlist.components)
    links = extract_links(netlist.components)
    dimensions = extract_dimensions(netlist.components)

    structure = Structure(
        name=args.netlist.stem,
        boundaries=boundaries,
        links=links,
        dimensions=dimensions,
    )

    result = {
        "name": structure.name,
        "boundaries": [
            {
                "name": b.name,
                "discriminator": b.discriminator,
                "threshold": b.threshold,
                "regions": list(b.regions),
            }
            for b in boundaries
        ],
        "links": [
            {
                "source": l.source,
                "target": l.target,
                "type": l.link_type.value,
                "value": l.value,
            }
            for l in links
        ],
        "dimensions": [
            {
                "name": d.name,
                "extent": d.extent,
                "element_type": d.element_type,
            }
            for d in dimensions
        ],
        "summary": {
            "B_count": len(boundaries),
            "L_count": len(links),
            "D_multiplier": structure.total_D,
        },
    }

    if args.output:
        args.output.write_text(json.dumps(result, indent=2))
        print(f"Structure written to {args.output}")
    else:
        print(json.dumps(result, indent=2))


def cmd_predict(args):
    """Predict circuit performance from BLD structure."""
    netlist = parse_spice(args.netlist)

    boundaries = extract_boundaries(netlist.components)
    links = extract_links(netlist.components)
    dimensions = extract_dimensions(netlist.components)

    structure = Structure(
        name=args.netlist.stem,
        boundaries=boundaries,
        links=links,
        dimensions=dimensions,
    )

    # Estimate current from VDD and typical resistance
    current = args.vdd / 10000  # Assume 10k load

    cost = calculate_total_cost(
        structure,
        voltage=args.vdd,
        current=current,
        frequency=args.freq,
    )

    print(f"BLD Cost Prediction for {args.netlist.name}")
    print("=" * 50)
    print(f"Operating: VDD={args.vdd}V, freq={args.freq/1e6:.0f}MHz")
    print()
    print("Cost breakdown:")
    print(f"  B (topological):  {cost.B_cost:.4f}")
    print(f"  L (base):         {cost.L_cost_base:.4e}")
    print(f"  D (multiplier):   {cost.D_multiplier}×")
    print(f"  L (scaled):       {cost.L_cost_scaled:.4e}")
    print(f"  Total:            {cost.total:.4f}")
    print()
    print("Physical estimates:")
    print(f"  Power:  {cost.power_W*1e6:.2f} µW")
    print(f"  Delay:  {cost.delay_s*1e12:.2f} ps")
    print()
    print("Note: D multiplies L, not B (validated principle)")


def cmd_analyze(args):
    """Full BLD analysis."""
    netlist = parse_spice(args.netlist)

    print(f"BLD Analysis: {args.netlist.name}")
    print("=" * 60)
    print()

    # Component summary
    counts = netlist.count_by_type()
    print("Components:")
    for t, n in sorted(counts.items()):
        print(f"  {t}: {n}")
    print()

    # Extract structure
    boundaries = extract_boundaries(netlist.components)
    links = extract_links(netlist.components)
    dimensions = extract_dimensions(netlist.components)

    structure = Structure(
        name=args.netlist.stem,
        boundaries=boundaries,
        links=links,
        dimensions=dimensions,
    )

    print("BLD Structure:")
    print(f"  B (Boundaries): {len(boundaries)} mode transitions")
    for b in boundaries[:5]:  # Show first 5
        print(f"    - {b.name}: {b.regions}")
    if len(boundaries) > 5:
        print(f"    ... and {len(boundaries)-5} more")

    print(f"  L (Links): {len(links)} couplings")
    by_type = {}
    for l in links:
        by_type[l.link_type.value] = by_type.get(l.link_type.value, 0) + 1
    for t, n in by_type.items():
        print(f"    - {t}: {n}")

    print(f"  D (Dimensions): {structure.total_D}× multiplier")
    for d in dimensions:
        print(f"    - {d.name}: {d.extent}× {d.element_type}")
    print()

    # Cost prediction
    current = args.vdd / 10000
    cost = calculate_total_cost(
        structure,
        voltage=args.vdd,
        current=current,
        frequency=args.freq,
    )

    print("Cost Analysis:")
    print(f"  B_cost (topological, fixed):  {cost.B_cost:.4f}")
    print(f"  L_cost (geometric, scales):   {cost.L_cost_base:.4e} × {cost.D_multiplier} = {cost.L_cost_scaled:.4e}")
    print(f"  Total:                        {cost.total:.4f}")
    print()

    print("Key Insight:")
    print("  D multiplies L, not B")
    print("  - Scaling up (more transistors) increases coupling costs")
    print("  - But mode structure (cutoff/linear/sat) stays the same")
    print()

    print("Physical Estimates:")
    print(f"  Power:  {cost.power_W*1e6:.2f} µW")
    print(f"  Delay:  {cost.delay_s*1e12:.2f} ps")


def cmd_bld(args):
    """Quick BLD D×L analysis using integrated extraction."""
    structure = extract_bld(args.netlist)
    analysis = analyze_d_times_l(structure, verbose=not args.json)

    # Check for compensation patterns
    compensation = detect_compensation_opportunity(structure)

    if args.json:
        result = {
            "name": structure.name,
            "D_multiplier": analysis["D_multiplier"],
            "B": analysis["B_analysis"],
            "L": {
                "link_count": analysis["L_analysis"]["link_count"],
                "by_type": analysis["L_analysis"]["by_type"],
            },
            "dimensions": analysis["D_analysis"]["dimensions"],
            "compensation": compensation,
            "cost_formula": analysis["cost_formula"],
        }
        print(json.dumps(result, indent=2))
    else:
        if compensation:
            print("\nCompensation Pattern Detected:")
            print(f"  Type: {compensation['pattern']}")
            print(f"  {compensation['explanation']}")


if __name__ == "__main__":
    main()
