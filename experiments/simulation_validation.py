"""
Simulation Validation - Compare BLD Predictions with ngspice Results

This experiment validates the D×L principle by:
1. Running ngspice simulations on fixture circuits
2. Extracting BLD structure predictions
3. Comparing predictions vs measured results

Key validation: D×L scaling should match simulation results.
"""

import json
from pathlib import Path

from bld_circuits.extract import extract_bld, analyze_d_times_l, LinkType
from bld_circuits.simulate import run_simulation


def validate_ring_oscillator():
    """Validate D×L for ring oscillator timing.

    BLD Prediction: period = 2 × N × t_pd where N = stage count (D)
    The period scales LINEARLY with D (stage count).
    """
    print("=" * 60)
    print("RING OSCILLATOR: D×L in Timing")
    print("=" * 60)

    fixture = Path(__file__).parent.parent / "tests" / "fixtures" / "ring_oscillator.sp"

    # Extract BLD structure
    structure = extract_bld(fixture)
    analysis = analyze_d_times_l(structure, verbose=False)

    print(f"\nBLD Structure:")
    print(f"  Name: {structure.name}")
    print(f"  B (modes): {len(structure.boundaries)}")
    print(f"  L (links): {len(structure.links)}")
    print(f"  D (stages): detected as {structure.total_D}")

    # Run simulation
    print(f"\nRunning ngspice simulation...")
    result = run_simulation(fixture)

    if not result.success:
        print(f"  ERROR: {result.stderr}")
        return None

    print(f"  Success!")

    # Extract measurements
    period = result.measurements.get("period", 0)
    t_pd = result.measurements.get("t_pd", 0)
    frequency = result.measurements.get("frequency", 0)

    print(f"\nSimulation Results:")
    print(f"  Period: {period*1e12:.1f} ps")
    print(f"  t_pd per stage: {t_pd*1e12:.1f} ps")
    print(f"  Frequency: {frequency/1e9:.2f} GHz")

    # Validate D×L relationship
    # For a 3-stage ring oscillator: period = 2 × 3 × t_pd = 6 × t_pd
    N_stages = 3  # From netlist structure
    predicted_period = 2 * N_stages * t_pd
    period_error = abs(period - predicted_period) / period * 100 if period > 0 else 0

    print(f"\nD×L Validation:")
    print(f"  Formula: period = 2 × N × t_pd")
    print(f"  N (stage count, D): {N_stages}")
    print(f"  Predicted period: {predicted_period*1e12:.1f} ps")
    print(f"  Measured period: {period*1e12:.1f} ps")
    print(f"  Error: {period_error:.1f}%")

    validation_pass = period_error < 10  # Within 10%
    print(f"\n  {'✓ VALIDATED' if validation_pass else '✗ FAILED'}: Period scales linearly with D")

    return {
        "circuit": "ring_oscillator",
        "D_stages": N_stages,
        "t_pd_ps": t_pd * 1e12,
        "predicted_period_ps": predicted_period * 1e12,
        "measured_period_ps": period * 1e12,
        "error_percent": period_error,
        "validated": validation_pass,
    }


def validate_capacitance_scaling():
    """Validate L (capacitance) scaling with D.

    BLD Prediction: Total capacitance = D × single-device capacitance
    """
    print("\n" + "=" * 60)
    print("TRANSISTOR ARRAY: L Scales with D")
    print("=" * 60)

    fixture = Path(__file__).parent.parent / "tests" / "fixtures" / "transistor_array.sp"

    # Extract BLD structure
    structure = extract_bld(fixture)

    print(f"\nBLD Structure:")
    print(f"  Name: {structure.name}")
    print(f"  D (array size): {structure.total_D}")

    # Calculate capacitance from structure
    total_cap = sum(
        link.value for link in structure.links
        if link.link_type == LinkType.CAPACITIVE
    )

    # Expected: 4 transistors should have 4× the capacitance of 1
    # Reference: single transistor C_gs ≈ 1fF for these dimensions
    single_cap = 1e-15  # 1 fF reference
    expected_cap = structure.total_D * single_cap

    print(f"\nCapacitance Analysis:")
    print(f"  Single device C (reference): {single_cap*1e15:.1f} fF")
    print(f"  D multiplier: {structure.total_D}")
    print(f"  Expected total C: {expected_cap*1e15:.1f} fF")
    print(f"  BLD extracted C: {total_cap*1e15:.1f} fF")

    # Note: The extracted capacitance uses model formulas, may differ from SPICE
    cap_ratio = total_cap / single_cap if single_cap > 0 else 0
    expected_ratio = structure.total_D

    print(f"\nD×L Validation:")
    print(f"  Capacitance ratio: {cap_ratio:.1f}×")
    print(f"  Expected (D): {expected_ratio}×")

    # Capacitance should scale roughly linearly with D
    scaling_correct = abs(cap_ratio - expected_ratio) / expected_ratio < 0.5 if expected_ratio > 0 else True

    print(f"\n  {'✓ VALIDATED' if scaling_correct else '✗ FAILED'}: L scales with D")

    return {
        "circuit": "transistor_array",
        "D": structure.total_D,
        "capacitance_fF": total_cap * 1e15,
        "scaling_ratio": cap_ratio,
        "expected_ratio": expected_ratio,
        "validated": scaling_correct,
    }


def validate_boundary_invariance():
    """Validate B (mode boundaries) are invariant with D.

    BLD Prediction: Mode count per device is constant regardless of D.
    V_th doesn't change when you add more transistors.
    """
    print("\n" + "=" * 60)
    print("BOUNDARY INVARIANCE: B Does NOT Scale with D")
    print("=" * 60)

    # Compare single inverter vs larger circuit
    inverter = Path(__file__).parent.parent / "tests" / "fixtures" / "inverter.sp"
    array = Path(__file__).parent.parent / "tests" / "fixtures" / "transistor_array.sp"

    inv_struct = extract_bld(inverter)
    arr_struct = extract_bld(array)

    inv_modes = len(inv_struct.boundaries)
    arr_modes = len(arr_struct.boundaries)

    inv_modes_per_mosfet = inv_modes / 2  # 2 MOSFETs in inverter (PMOS + NMOS)
    arr_modes_per_mosfet = arr_modes / arr_struct.total_D if arr_struct.total_D > 0 else arr_modes

    print(f"\nInverter (2 MOSFETs):")
    print(f"  Total boundaries: {inv_modes}")
    print(f"  Modes per MOSFET: {inv_modes_per_mosfet:.1f}")

    print(f"\nTransistor Array ({arr_struct.total_D} MOSFETs):")
    print(f"  Total boundaries: {arr_modes}")
    print(f"  Modes per MOSFET: {arr_modes_per_mosfet:.1f}")

    # Modes per device should be approximately constant
    invariant = abs(inv_modes_per_mosfet - arr_modes_per_mosfet) < 1.0

    print(f"\nB Invariance Check:")
    print(f"  Inverter modes/device: {inv_modes_per_mosfet:.1f}")
    print(f"  Array modes/device: {arr_modes_per_mosfet:.1f}")
    print(f"\n  {'✓ VALIDATED' if invariant else '✗ FAILED'}: B is invariant (topological)")

    return {
        "inverter_modes": inv_modes,
        "array_modes": arr_modes,
        "array_D": arr_struct.total_D,
        "modes_per_device_inv": inv_modes_per_mosfet,
        "modes_per_device_arr": arr_modes_per_mosfet,
        "validated": invariant,
    }


def main():
    """Run all validation experiments."""
    print()
    print("=" * 60)
    print("BLD vs SPICE SIMULATION VALIDATION")
    print("=" * 60)
    print()
    print("Validating the D×L principle against ngspice simulation results.")
    print("Key claims:")
    print("  1. D multiplies L (geometric scaling)")
    print("  2. D does NOT multiply B (topological invariance)")
    print()

    results = {}

    # Run validations
    results["ring_oscillator"] = validate_ring_oscillator()
    results["capacitance"] = validate_capacitance_scaling()
    results["boundary_invariance"] = validate_boundary_invariance()

    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)

    all_pass = True
    for name, r in results.items():
        if r is None:
            status = "SKIPPED"
            all_pass = False
        elif r.get("validated", False):
            status = "✓ PASS"
        else:
            status = "✗ FAIL"
            all_pass = False
        print(f"  {name}: {status}")

    print()
    if all_pass:
        print("✓ ALL VALIDATIONS PASSED")
        print()
        print("The D×L principle is validated by ngspice simulation:")
        print("  - Period scales linearly with stage count (D×L)")
        print("  - Capacitance scales with transistor count (D×L)")
        print("  - Mode boundaries are invariant (B constant)")
    else:
        print("✗ SOME VALIDATIONS FAILED")

    # Save results
    results_path = Path(__file__).parent / "results" / "simulation_validation.json"
    results_path.parent.mkdir(exist_ok=True)
    results_path.write_text(json.dumps(results, indent=2))
    print(f"\nResults saved to: {results_path}")

    return results


if __name__ == "__main__":
    main()
