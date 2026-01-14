# BLD Circuits

Empirical validation of [BLD theory](https://github.com/rax-V/experiential-reality) in electrical circuits using ngspice simulation.

---

## Results

**6/6 Validations Passing** | R² = 1.0 for all D×L scaling tests

| Test | R² | Status |
|------|-----|--------|
| Ring Oscillator Timing | - | PASS |
| Current Mirror D×L | 1.0000 | PASS |
| Power Scaling D×L | 1.0000 | PASS |
| Flash ADC D×L | 1.0000 | PASS |
| Compensation (L→B) | - | PASS |
| Boundary Invariance | - | PASS |

---

## Core Insight

**D multiplies L, not B.**

| Primitive | Circuit Meaning | Scales with D? |
|-----------|-----------------|----------------|
| **B** (Boundary) | Mode transitions (V_th, saturation) | NO - topological |
| **L** (Link) | Coupling (capacitance, current) | YES - geometric |
| **D** (Dimension) | Array size, parallel instances | Multiplier on L |

A 10-transistor array has:
- Same mode structure as 1 transistor (B invariant)
- 10× the capacitance, current, power (L scales with D)

---

## Validated Principles

### D×L Scaling (R² = 1.0)

| Circuit | D values | Metric | Result |
|---------|----------|--------|--------|
| Current Mirror | 1, 2, 4 | I_out | I = D × I_ref |
| Inverter Array | 1, 2, 4 | Power | P = D × P_single |
| Flash ADC | 3, 7, 15 | Power | P = D × P_comparator |
| Ring Oscillator | 3 stages | Period | T = 2 × N × t_pd |

### B Invariance

- V_th constant regardless of D (CV < 1%)
- Each parallel transistor turns on at same gate voltage
- Threshold is topological, not geometric

### Compensation Principle

L can compensate for B deficiency, not vice versa:
- Single stage gain: 3.1×
- Two stages: 9.6× (3.1²)
- Three stages: 29.8× (3.1³)
- Stages needed for 100×: 5

Cascading (adding D) multiplies gain (L) to achieve what a single stage (B) cannot.

---

## Quick Start

```bash
# Clone and setup
cd ~/src/bld-circuits
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Requires ngspice
# Arch: pacman -S ngspice
# Ubuntu: apt install ngspice
# macOS: brew install ngspice

# Run validation suite
PYTHONPATH=src python experiments/run_all_validations.py
```

Expected output:
```
======================================================================
BLD CIRCUIT VALIDATION SUITE
======================================================================

Validating: D multiplies L, not B

Running: D×L Timing... PASS
Running: D×L Current... PASS (R²=1.0000)
Running: D×L Power... PASS (R²=1.0000)
Running: D×L Flash ADC... PASS (R²=1.0000)
Running: Compensation... PASS
Running: B Invariance... PASS

TOTAL: 6/6 passed
```

---

## Project Structure

```
bld-circuits/
├── src/bld_circuits/
│   ├── parser/spice.py      # SPICE netlist parser
│   ├── extract/netlist.py   # BLD extraction from circuits
│   └── simulate/runner.py   # ngspice integration
├── experiments/
│   ├── run_all_validations.py    # Unified test suite
│   ├── flash_adc_validation.py   # Flash ADC D×L scaling
│   ├── current_mirror_validation.py
│   └── power_validation.py
└── tests/fixtures/
    ├── models.lib               # MOSFET model definitions
    ├── ring_oscillator.sp       # Timing validation
    ├── current_mirror_d{1,2,4}.sp
    ├── inverter_power_d{1,2,4}.sp
    ├── flash_adc_{2,3,4}bit.sp  # D×L scaling across resolution
    ├── bandgap.sp               # Temperature-invariant reference
    └── vco.sp                   # Voltage-controlled oscillator
```

---

## Circuit Examples

### Flash ADC D×L Scaling

```
Bits | D (comparators) | Power (µW) | Ratio
-----|-----------------|------------|-------
2    | 3               | 270.57     | 1.00×
3    | 7               | 631.35     | 2.33×
4    | 15              | 1352.91    | 5.00×

R² = 1.0 (perfect linear scaling)
```

This explains why flash ADCs don't scale beyond ~6 bits: D grows as 2^N - 1, making power impractical for high resolution.

### Current Mirror

```spice
* D=1: Single output transistor
M_ref drain_ref drain_ref 0 0 nmos W=2u L=1u
M_out drain_out drain_ref 0 0 nmos W=2u L=1u
* I_out = I_ref

* D=4: Four parallel output transistors
M_out1 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out2 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out3 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out4 drain_out drain_ref 0 0 nmos W=2u L=1u
* I_out = 4 × I_ref (D×L scaling)
```

---

## BLD Theory

This experiment validates principles from the [Experiential Reality](https://github.com/rax-V/experiential-reality) project:

- **BLD Primitives**: Boundary, Link, Dimension - the three irreducible structural primitives
- **D×L Scaling**: Geometric properties (L) scale linearly with dimension (D)
- **B Invariance**: Topological properties (B) are constant regardless of D
- **Compensation**: L can compensate for B deficiency (cascading), not vice versa

See the main repository for:
- [Core Thesis](https://github.com/rax-V/experiential-reality/blob/main/docs/theory/README.md)
- [Lie Correspondence](https://github.com/rax-V/experiential-reality/blob/main/docs/mathematics/lie-correspondence.md)
- [Circuits Application](https://github.com/rax-V/experiential-reality/blob/main/docs/applications/circuits.md)

---

## License

MIT License - See [LICENSE](LICENSE)
