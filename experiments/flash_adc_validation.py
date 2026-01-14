"""
Flash ADC D×L Scaling Validation

Validates: Power_total = D × P_comparator

For Flash ADC:
  - 2-bit: D = 3 comparators
  - 3-bit: D = 7 comparators
  - 4-bit: D = 15 comparators

BLD Analysis:
  - B = Decision boundaries (topological, per-comparator structure identical)
  - L = Power, input capacitance (geometric, scales with D)
  - D = Number of comparators = 2^N - 1

Expected: Power ∝ D with R² ≈ 1.0
"""

import subprocess
import re
from pathlib import Path


def run_simulation(netlist_path: Path) -> dict:
    """Run ngspice and extract measurement results."""
    result = subprocess.run(
        ["ngspice", "-b", str(netlist_path)],
        capture_output=True,
        text=True,
        cwd=netlist_path.parent,
        timeout=60,
    )

    values = {}

    for line in result.stdout.split('\n'):
        # Parse i_total
        if 'i_total' in line and '=' in line:
            match = re.search(r'([+-]?\d+\.?\d*e[+-]?\d+)', line)
            if match:
                values['i_total'] = abs(float(match.group(1)))

    return values


def calculate_r_squared(x_values: list, y_values: list) -> float:
    """Calculate R² for linear fit through origin."""
    if len(x_values) < 2:
        return 1.0

    mean_y = sum(y_values) / len(y_values)

    # Fit y = slope * x
    slope = sum(x * y for x, y in zip(x_values, y_values)) / sum(x**2 for x in x_values)

    ss_tot = sum((y - mean_y)**2 for y in y_values)
    ss_res = sum((y - slope * x)**2 for x, y in zip(x_values, y_values))

    return 1 - ss_res / ss_tot if ss_tot > 0 else 1.0


def main():
    print("=" * 60)
    print("FLASH ADC D×L SCALING VALIDATION")
    print("=" * 60)
    print()
    print("BLD Principle: D multiplies L, not B")
    print()
    print("Claim: Power_total = D × P_comparator")
    print("       (Power scales linearly with number of comparators)")
    print()

    fixtures = Path(__file__).parent.parent / "tests" / "fixtures"
    vdd = 1.8  # Supply voltage

    # ADC configurations: (bits, D=comparators, filename)
    adcs = [
        (2, 3, "flash_adc_2bit.sp"),
        (3, 7, "flash_adc_3bit.sp"),
        (4, 15, "flash_adc_4bit.sp"),
    ]

    results = []

    print("SIMULATION RESULTS")
    print("-" * 60)
    print(f"{'Bits':>4} | {'D':>4} | {'I_total (µA)':>14} | {'Power (µW)':>12}")
    print("-" * 60)

    for bits, d, filename in adcs:
        netlist = fixtures / filename
        if netlist.exists():
            data = run_simulation(netlist)
            i_total = data.get('i_total', 0)
            power = vdd * i_total
            results.append({'bits': bits, 'D': d, 'i_total': i_total, 'power': power})

            i_ua = i_total * 1e6
            p_uw = power * 1e6
            print(f"{bits:>4} | {d:>4} | {i_ua:>14.2f} | {p_uw:>12.2f}")
        else:
            print(f"{bits:>4} | {d:>4} | {'MISSING':>14} | {'N/A':>12}")

    print("-" * 60)
    print()

    if len(results) < 2:
        print("✗ INSUFFICIENT DATA - need at least 2 ADC configurations")
        return 1

    # Validate D×L scaling
    d_values = [r['D'] for r in results]
    p_values = [r['power'] for r in results]

    r_squared = calculate_r_squared(d_values, p_values)

    print("D×L SCALING CHECK (Power)")
    print("-" * 60)

    # Calculate power per comparator
    p_per_comp = [r['power'] / r['D'] for r in results]
    avg_p_per_comp = sum(p_per_comp) / len(p_per_comp)

    for r in results:
        expected = r['D'] * avg_p_per_comp
        actual = r['power']
        ratio = r['power'] / results[0]['power'] if results[0]['power'] > 0 else 0
        d_ratio = r['D'] / results[0]['D']
        error = abs(actual - expected) / expected * 100 if expected > 0 else 0
        print(f"  {r['bits']}-bit (D={r['D']:>2}): P={actual*1e6:>6.2f} µW, "
              f"ratio={ratio:.2f}× (expected {d_ratio:.2f}×, error {error:.1f}%)")

    print()
    print(f"  Power per comparator: {avg_p_per_comp*1e6:.2f} µW")
    print(f"  Linear fit R² = {r_squared:.6f}")

    l_scales = r_squared > 0.99
    print(f"  Power scales with D: {'✓ YES' if l_scales else '✗ NO'}")
    print()

    # Summary
    print("=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print()

    if l_scales:
        print("✓ D×L PRINCIPLE VALIDATED FOR FLASH ADC")
        print()
        print("  - Power_total = D × P_comparator (linear scaling)")
        print(f"  - R² = {r_squared:.6f}")
        print()
        print("BLD Interpretation:")
        print("  - B (boundary) = Comparator threshold structure")
        print("      Each comparator has identical B (same circuit topology)")
        print("  - L (link) = Power consumption per comparator")
        print("      Scales linearly with D (number of comparators)")
        print("  - D (dimension) = 2^N - 1 (exponential in resolution)")
        print()
        print("This explains why flash ADCs are limited to ~6 bits:")
        print("  - 6-bit: D=63,  power = 63×")
        print("  - 8-bit: D=255, power = 255×")
        print("  - Exponential D growth makes high-resolution flash impractical")
    else:
        print("✗ VALIDATION FAILED")
        print(f"  R² = {r_squared:.6f} (expected > 0.99)")

    print()

    return 0 if l_scales else 1


if __name__ == "__main__":
    exit(main())
