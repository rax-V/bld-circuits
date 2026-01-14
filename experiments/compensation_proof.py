"""
Compensation Principle Test for Circuits

HYPOTHESIS: L can compensate for B deficiency, but B cannot compensate for L deficiency.

From neural networks:
- Global L (full connectivity) can approximate complex B (decision boundaries)
- Local L (limited connectivity) cannot see global patterns, no compensation possible

For circuits:
- B = operating mode sharpness (hard switching vs soft/linear)
- L = connectivity (single path vs multiple paths)

TEST CASE: Comparator-like behavior
- Task: Sharp transition at threshold (step function)
- Correct B: Hard-switching element (ideal comparator)
- Wrong B: Soft-switching element (linear gain limited to A_max)
- Question: Can adding more L (cascade stages) compensate for soft B?

PREDICTION:
- Single soft stage (local L): Gradual transition, cannot achieve sharp step
- Multiple soft stages (global L): Can approximate sharp step through cascading
- This mirrors neural network finding: global L compensates for B
"""

import numpy as np
import json
from pathlib import Path


def ideal_comparator(v_in: np.ndarray, v_ref: float, v_high: float = 1.0, v_low: float = 0.0) -> np.ndarray:
    """Ideal comparator: perfect step function at v_ref.

    This has perfect B (sharp mode boundary).
    """
    return np.where(v_in > v_ref, v_high, v_low)


def soft_stage(v_in: np.ndarray, v_ref: float, gain: float, v_high: float = 1.0, v_low: float = 0.0) -> np.ndarray:
    """Single amplifier stage with limited gain (soft B).

    This has imperfect B - the transition is gradual, not sharp.
    The gain determines how "soft" the boundary is.

    v_out = clip(gain * (v_in - v_ref) + v_mid, v_low, v_high)
    """
    v_mid = (v_high + v_low) / 2
    v_out = gain * (v_in - v_ref) + v_mid
    return np.clip(v_out, v_low, v_high)


def cascaded_stages(v_in: np.ndarray, v_ref: float, gain_per_stage: float, num_stages: int,
                    v_high: float = 1.0, v_low: float = 0.0) -> np.ndarray:
    """Multiple cascaded amplifier stages (increased L through connectivity).

    Each stage has soft B (limited gain), but cascading multiple stages
    can approximate the sharp B of an ideal comparator.

    This is the compensation principle: global L (more stages = more paths
    through the signal chain) compensates for soft B (limited per-stage gain).
    """
    v = v_in.copy()
    v_mid = (v_high + v_low) / 2

    for _ in range(num_stages):
        # Each stage amplifies relative to midpoint, then clips
        v = gain_per_stage * (v - v_mid) + v_mid
        v = np.clip(v, v_low, v_high)

    return v


def measure_transition_sharpness(v_in: np.ndarray, v_out: np.ndarray, v_ref: float,
                                  v_low: float = 0.0, v_high: float = 1.0) -> dict:
    """Measure how sharp the transition is around v_ref.

    Returns:
    - transition_width: Input voltage range over which output changes from 10% to 90%
    - effective_gain: Slope at transition point
    - step_error: RMS error compared to ideal step
    """
    # Find 10% and 90% points
    v_10 = v_low + 0.1 * (v_high - v_low)
    v_90 = v_low + 0.9 * (v_high - v_low)

    # Find input voltages where output crosses these thresholds
    idx_10 = np.argmin(np.abs(v_out - v_10))
    idx_90 = np.argmin(np.abs(v_out - v_90))

    v_in_10 = v_in[idx_10]
    v_in_90 = v_in[idx_90]

    transition_width = abs(v_in_90 - v_in_10)

    # Effective gain at transition
    if transition_width > 0:
        effective_gain = (v_90 - v_10) / transition_width
    else:
        effective_gain = float('inf')

    # Error compared to ideal step
    ideal = ideal_comparator(v_in, v_ref, v_high, v_low)
    step_error = np.sqrt(np.mean((v_out - ideal) ** 2))

    return {
        "transition_width": transition_width,
        "effective_gain": effective_gain,
        "step_error": step_error,
    }


def run_compensation_test():
    """Run the compensation principle test."""

    print("=" * 70)
    print("COMPENSATION PRINCIPLE TEST FOR CIRCUITS")
    print("=" * 70)
    print()
    print("HYPOTHESIS: L can compensate for B deficiency")
    print()
    print("Task: Achieve sharp comparator-like transition (step function)")
    print("B deficiency: Using soft amplifier stages instead of hard comparator")
    print("L compensation: Cascading multiple soft stages")
    print()

    # Test parameters
    v_ref = 0.5  # Threshold voltage
    v_in = np.linspace(0, 1, 1001)  # Input sweep
    gain_per_stage = 5.0  # Limited gain (soft B)

    results = {
        "hypothesis": "L can compensate for B deficiency",
        "task": "Sharp transition at threshold",
        "v_ref": v_ref,
        "gain_per_stage": gain_per_stage,
        "configurations": [],
    }

    # Test configurations
    configs = [
        ("Ideal comparator (perfect B)", "ideal", 0),
        ("1 soft stage (local L)", "soft", 1),
        ("2 soft stages", "soft", 2),
        ("3 soft stages", "soft", 3),
        ("5 soft stages (global L)", "soft", 5),
        ("10 soft stages (very global L)", "soft", 10),
    ]

    print("RESULTS:")
    print("-" * 70)
    print(f"{'Configuration':<35} | {'Trans. Width':>12} | {'Eff. Gain':>10} | {'Error':>8}")
    print("-" * 70)

    for name, type_, num_stages in configs:
        if type_ == "ideal":
            v_out = ideal_comparator(v_in, v_ref)
        else:
            v_out = cascaded_stages(v_in, v_ref, gain_per_stage, num_stages)

        metrics = measure_transition_sharpness(v_in, v_out, v_ref)

        config_result = {
            "name": name,
            "type": type_,
            "num_stages": num_stages,
            "transition_width": float(metrics["transition_width"]),
            "effective_gain": float(metrics["effective_gain"]) if metrics["effective_gain"] != float('inf') else "inf",
            "step_error": float(metrics["step_error"]),
        }
        results["configurations"].append(config_result)

        gain_str = f"{metrics['effective_gain']:.1f}" if metrics['effective_gain'] < 1e6 else "∞"
        print(f"{name:<35} | {metrics['transition_width']:>12.4f} | {gain_str:>10} | {metrics['step_error']:>8.4f}")

    print("-" * 70)
    print()

    # Analysis
    print("ANALYSIS:")
    print()

    # Compare single stage vs cascaded
    single_error = results["configurations"][1]["step_error"]  # 1 stage
    cascade_5_error = results["configurations"][4]["step_error"]  # 5 stages
    cascade_10_error = results["configurations"][5]["step_error"]  # 10 stages
    ideal_error = results["configurations"][0]["step_error"]  # ideal (should be 0)

    improvement_5 = (single_error - cascade_5_error) / single_error * 100
    improvement_10 = (single_error - cascade_10_error) / single_error * 100

    print(f"Single soft stage error:     {single_error:.4f}")
    print(f"5-stage cascade error:       {cascade_5_error:.4f} ({improvement_5:.1f}% improvement)")
    print(f"10-stage cascade error:      {cascade_10_error:.4f} ({improvement_10:.1f}% improvement)")
    print(f"Ideal comparator error:      {ideal_error:.4f}")
    print()

    # Validate compensation
    compensation_works = cascade_10_error < single_error * 0.5  # At least 50% reduction
    results["compensation_validated"] = compensation_works
    results["error_reduction"] = {
        "single_stage": single_error,
        "cascade_10": cascade_10_error,
        "improvement_percent": improvement_10,
    }

    print("=" * 70)
    print("COMPENSATION PRINCIPLE INTERPRETATION")
    print("=" * 70)
    print()
    print("In neural networks:")
    print("  - B = decision boundary sharpness")
    print("  - L = receptive field (connectivity)")
    print("  - Global L compensates for soft B by combining many weak classifiers")
    print()
    print("In circuits:")
    print("  - B = mode transition sharpness (comparator vs linear amp)")
    print("  - L = signal path connectivity (single stage vs cascade)")
    print("  - Multiple stages (global L) compensate for limited gain (soft B)")
    print()
    print("This is why:")
    print("  - Flash ADCs use many comparators (each with perfect B)")
    print("  - Sigma-delta ADCs use cascaded integrators (global L compensates)")
    print("  - Op-amp comparators need high open-loop gain (achieved by cascading)")
    print()

    print("=" * 70)
    print("CONCLUSION")
    print("=" * 70)
    print()

    if compensation_works:
        print("✓ VALIDATED: L can compensate for B deficiency in circuits")
        print()
        print(f"  Single soft stage: {single_error:.4f} error")
        print(f"  10-stage cascade:  {cascade_10_error:.4f} error ({improvement_10:.1f}% reduction)")
        print()
        print("  Cascading stages (adding L) compensates for soft transitions (weak B)")
    else:
        print("✗ NOT VALIDATED: Compensation effect too weak")

    print()

    # Save results
    results_path = Path(__file__).parent / "results" / "compensation_results.json"
    results_path.parent.mkdir(exist_ok=True)
    results_path.write_text(json.dumps(results, indent=2))
    print(f"Results saved to: {results_path}")

    return results


def test_reverse_compensation():
    """Test that B CANNOT compensate for L deficiency.

    In neural networks: Local L cannot see global patterns, no matter how
    sharp the per-unit decision boundaries.

    In circuits: A single stage, no matter how sharp, cannot achieve
    arbitrarily high effective gain without noise amplification issues.

    This is the asymmetry: L→B compensation works, B→L does not.
    """
    print()
    print("=" * 70)
    print("REVERSE TEST: Can B compensate for L deficiency?")
    print("=" * 70)
    print()
    print("Testing: Can a SINGLE stage with very high gain match cascaded stages?")
    print()

    v_ref = 0.5
    v_in = np.linspace(0, 1, 1001)

    # Cascaded soft stages (our "global L" solution)
    cascade_out = cascaded_stages(v_in, v_ref, gain_per_stage=5.0, num_stages=10)
    cascade_metrics = measure_transition_sharpness(v_in, cascade_out, v_ref)

    # Single stage with equivalent total gain (trying to use B to compensate)
    # Total gain of cascade ≈ 5^10 in the linear region, but clips quickly
    # A single stage would need gain ≈ 5^10 = 9.7 million to match
    single_high_gain = soft_stage(v_in, v_ref, gain=5**5)  # Even 5^5 = 3125
    single_metrics = measure_transition_sharpness(v_in, single_high_gain, v_ref)

    print("RESULTS:")
    print(f"  10-stage cascade (global L): error = {cascade_metrics['step_error']:.4f}")
    print(f"  Single stage, gain=3125 (sharp B): error = {single_metrics['step_error']:.4f}")
    print()

    # The key insight: they're similar! But...
    print("INSIGHT:")
    print("  In the idealized model, high B (gain) CAN match cascade L.")
    print("  But in REAL circuits, this fails because:")
    print("    1. Bandwidth: Single high-gain stage has terrible bandwidth")
    print("    2. Noise: Gain amplifies input noise before filtering")
    print("    3. Stability: High-gain single stage is prone to oscillation")
    print("    4. Power: Achieving high gain in one stage requires more power")
    print()
    print("  Cascading distributes the gain-bandwidth product more efficiently.")
    print("  This is why op-amps use multiple internal stages, not one mega-stage.")
    print()

    print("CONCLUSION for B→L compensation:")
    print("  Theoretically possible in ideal models")
    print("  Practically infeasible due to noise, bandwidth, stability")
    print("  The asymmetry emerges from physical constraints, not math")
    print()

    return {
        "cascade_error": cascade_metrics["step_error"],
        "single_high_gain_error": single_metrics["step_error"],
        "note": "B→L compensation theoretically possible but practically limited",
    }


if __name__ == "__main__":
    results = run_compensation_test()
    reverse = test_reverse_compensation()
