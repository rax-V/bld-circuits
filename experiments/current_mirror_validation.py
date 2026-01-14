"""
Current Mirror D×L Validation

Validates: I_out = D × I_ref for parallel output transistors

This is a direct demonstration of D×L scaling:
- L (current) scales linearly with D (transistor count)
- B (V_gs threshold) is invariant with D
"""

import subprocess
import re
from pathlib import Path


def run_simulation(netlist_path: Path) -> dict:
    """Run ngspice and extract operating point results."""
    result = subprocess.run(
        ["ngspice", "-b", str(netlist_path)],
        capture_output=True,
        text=True,
        cwd=netlist_path.parent,
    )

    values = {}

    # Parse node voltages and branch currents
    for line in result.stdout.split('\n'):
        line = line.strip()

        # Parse vout#branch (output current)
        if 'vout#branch' in line:
            match = re.search(r'([+-]?\d+\.?\d*e[+-]?\d+)', line)
            if match:
                values['i_out'] = abs(float(match.group(1)))

        # Parse drain_ref (V_gs, B property)
        if line.startswith('drain_ref'):
            match = re.search(r'(\d+\.?\d*e[+-]?\d+)', line)
            if match:
                values['v_gs'] = float(match.group(1))

    return values


def main():
    print("=" * 60)
    print("CURRENT MIRROR D×L VALIDATION")
    print("=" * 60)
    print()
    print("Claim: I_out = D × I_ref (L scales with D)")
    print("       V_gs is invariant (B does not scale with D)")
    print()

    fixtures = Path(__file__).parent.parent / "tests" / "fixtures"

    results = []
    i_ref = 10e-6  # 10µA reference

    for d in [1, 2, 4]:
        netlist = fixtures / f"current_mirror_d{d}.sp"
        if netlist.exists():
            data = run_simulation(netlist)
            data['D'] = d
            data['expected_i_out'] = d * i_ref
            results.append(data)

    # Display results
    print("SIMULATION RESULTS")
    print("-" * 60)
    print(f"{'D':>4} | {'I_out (µA)':>12} | {'Expected':>12} | {'V_gs (V)':>10} | {'Error':>8}")
    print("-" * 60)

    for r in results:
        i_out_ua = r['i_out'] * 1e6
        expected_ua = r['expected_i_out'] * 1e6
        error = (r['i_out'] - r['expected_i_out']) / r['expected_i_out'] * 100
        print(f"{r['D']:>4} | {i_out_ua:>12.2f} | {expected_ua:>12.2f} | {r['v_gs']:>10.4f} | {error:>7.1f}%")

    print("-" * 60)
    print()

    # Validate D×L scaling
    if len(results) >= 2:
        # Check current ratios
        i_ratios = [r['i_out'] / results[0]['i_out'] for r in results]
        d_ratios = [r['D'] / results[0]['D'] for r in results]

        print("D×L SCALING CHECK (Current)")
        print("-" * 40)
        for i, r in enumerate(results):
            print(f"  D={r['D']}: I_ratio={i_ratios[i]:.2f}× (expected {d_ratios[i]:.0f}×)")

        # Calculate R² for linear fit
        import math
        d_values = [r['D'] for r in results]
        i_values = [r['i_out'] for r in results]

        mean_d = sum(d_values) / len(d_values)
        mean_i = sum(i_values) / len(i_values)

        ss_tot = sum((i - mean_i)**2 for i in i_values)
        slope = sum((d - mean_d) * (i - mean_i) for d, i in zip(d_values, i_values)) / sum((d - mean_d)**2 for d in d_values)
        ss_res = sum((i - slope * d)**2 for d, i in zip(d_values, i_values))

        r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 1.0

        print(f"\n  Linear fit R² = {r_squared:.6f}")
        l_scales = r_squared > 0.99
        print(f"  L scales with D: {'✓ YES' if l_scales else '✗ NO'}")
        print()

        # Check V_gs invariance (B property)
        v_gs_values = [r['v_gs'] for r in results]
        v_gs_mean = sum(v_gs_values) / len(v_gs_values)
        v_gs_std = math.sqrt(sum((v - v_gs_mean)**2 for v in v_gs_values) / len(v_gs_values))
        v_gs_cv = v_gs_std / v_gs_mean if v_gs_mean > 0 else 0

        print("B INVARIANCE CHECK (V_gs)")
        print("-" * 40)
        print(f"  V_gs values: {[f'{v:.4f}' for v in v_gs_values]}")
        print(f"  Mean: {v_gs_mean:.4f} V")
        print(f"  CV: {v_gs_cv:.6f}")
        b_invariant = v_gs_cv < 0.01
        print(f"  B is invariant: {'✓ YES' if b_invariant else '✗ NO'}")
        print()

    # Summary
    print("=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print()

    if l_scales and b_invariant:
        print("✓ D×L PRINCIPLE VALIDATED FOR CURRENT MIRROR")
        print()
        print("  - I_out = D × I_ref (current scales linearly with D)")
        print("  - V_gs is constant (threshold boundary invariant)")
        print()
        print("This matches the BLD prediction:")
        print("  - L (current, capacitance) is GEOMETRIC → scales with D")
        print("  - B (operating mode threshold) is TOPOLOGICAL → invariant")
    else:
        print("✗ VALIDATION FAILED")

    print()


if __name__ == "__main__":
    main()
