# Differential Pair: BLD Analysis

> **Status**: Reference Example

The differential pair is the fundamental input stage for operational amplifiers, comparators, and most analog signal processing circuits.

---

## Circuit Schematic

```
                VDD                     VDD
                 │                       │
                 │                       │
             ┌───┴───┐               ┌───┴───┐
             │ PMOS  │ M3            │ PMOS  │ M4
             │  ├────┤               │  ├────┤
             └──┼────┴───────────────┼──┤    │
                │                    │  │    │
     V_out- ────┤                    │  ├────┴── V_out+
                │                    │
            ┌───┴───┐            ┌───┴───┐
            │ NMOS  │ M1         │ NMOS  │ M2
            │  ├────┤            │  ├────┤
            │  │    │            │  │    │
   V_in+ ───┼──┤    │      V_in- ┼──┤    │
            │  │    │            │  │    │
            └──┼────┘            └──┼────┘
               │                    │
               └────────┬───────────┘
                        │
                    ┌───┴───┐
                    │ NMOS  │ M5 (tail)
                    │  ├────┤
                    │  │    │
         V_bias ────┼──┤    │
                    │  │    │
                    └──┼────┘
                       │
                      GND
```

---

## BLD Structure Extraction

### Q1: Where does behavior partition? (Boundaries)

**Ask**: "What values cause different interpretations or behaviors?"

| Boundary | Discriminator | Threshold | Regions |
|----------|--------------|-----------|---------|
| **B1: Common-mode range** | V_cm | V_cm_min, V_cm_max | {valid_cm, invalid_cm} |
| **B2: Differential range** | V_diff | ±√(I_tail/k) | {linear, saturated} |
| **B3: M1/M2 saturation** | V_ds - V_dsat | V_dsat | {linear, saturation} |
| **B4: M5 (tail) saturation** | V_ds5 - V_dsat5 | V_dsat5 | {linear, saturation} |

**Critical B: Differential saturation boundary**

The diff pair has a key boundary where differential gain becomes nonlinear:

```
V_diff_max = √(2 × I_tail / (μCox × W/L))

For |V_diff| < V_diff_max: Linear operation (gain = g_m × R_load)
For |V_diff| > V_diff_max: One transistor off, other carries all I_tail
```

This is a **topological** boundary - it's WHERE the transition happens, not HOW MUCH current flows.

---

### Q2: What connects to what? (Links)

**Ask**: "What references, affects, or depends on what?"

| Link | Source | Target | Type | Value |
|------|--------|--------|------|-------|
| **L1: Source coupling** | M1 source | M2 source | Resistive | shared node |
| **L2: Tail current** | M5 drain | M1+M2 sources | Current | I_tail |
| **L3: Input capacitance (M1)** | V_in+ | M1 gate | Capacitive | C_gs1 |
| **L4: Input capacitance (M2)** | V_in- | M2 gate | Capacitive | C_gs2 |
| **L5: Load (M3)** | V_out- | VDD | Resistive | r_o3 |
| **L6: Load (M4)** | V_out+ | VDD | Resistive | r_o4 |
| **L7: Miller (M1)** | V_in+ | V_out- | Capacitive | C_gd1 |
| **L8: Miller (M2)** | V_in- | V_out+ | Capacitive | C_gd2 |

**Key link: Source coupling (L1)**

The shared source node is what makes this "differential" - it:
- Links M1 and M2 together
- Forces I_1 + I_2 = I_tail (constant sum)
- Rejects common-mode signals
- Amplifies differential signals

**Differential gain**:
```
A_dm = g_m × R_load
```

**Common-mode gain**:
```
A_cm = -R_load / (2 × r_o5)
```

**CMRR** = |A_dm / A_cm| = g_m × r_o5

---

### Q3: What repeats? (Dimensions)

**Ask**: "What has multiple homogeneous instances?"

| Configuration | D | Description |
|---------------|---|-------------|
| Basic diff pair | 2 | M1 and M2 (symmetric) |
| Parallel diff pairs | 2N | N copies for higher g_m |
| Multi-stage | N×2 | N cascaded differential stages |

**Scaling with D (parallel pairs)**:

```
g_m_total = N × g_m_single    # Transconductance scales with D ✓
C_in_total = N × C_gs         # Input capacitance scales with D ✓
V_th = constant               # B is invariant ✓
V_diff_max = constant         # Linear range unchanged ✓
```

---

## D×L Scaling Verification

### Parallel Diff Pairs

When we put N diff pairs in parallel (all sources tied to same tail):

**L scaling**:
```
C_in(N) = N × C_in(1)         # Input capacitance scales
g_m(N) = N × g_m(1)           # Transconductance scales
```

**B invariance**:
```
V_diff_max(N) = √(2 × N×I_tail / (N × μCox × W/L)) = V_diff_max(1)
```

The linear range boundary is **invariant** because both current and transconductance scale together.

### Width Scaling

If we scale M1, M2 width by factor K:

```
g_m(K) = K × g_m(1)           # Transconductance scales ✓
C_gs(K) = K × C_gs(1)         # Capacitance scales ✓
V_th(K) = V_th(1)             # Threshold unchanged ✓
```

---

## Physical Interpretation

### Why Common-Mode Rejection Works

The tail current source enforces:
```
I_1 + I_2 = I_tail = constant
```

For common-mode input (V_in+ = V_in-):
- Both gates rise by same amount
- Both want to increase current
- But tail limits total current
- So source node rises, keeping I_1 = I_2 = I_tail/2

**The Link (tail coupling) creates common-mode rejection**.

### Why Differential Gain Exists

For differential input (V_in+ = -V_in-):
- M1 gate rises, M2 gate falls
- I_1 increases, I_2 decreases
- Sum stays constant (tail enforces)
- But difference creates output swing

**The same Link enables differential amplification**.

### The B Boundary: Linear Range

When |V_diff| > V_diff_max:
- One transistor enters cutoff
- The other carries all of I_tail
- Gain collapses to zero

This is a **topological** transition - it happens at a specific V_diff, regardless of how many parallel pairs exist.

---

## Cost Predictions

### Bandwidth

```
GBW = g_m / (2π × C_load)
```

For N parallel pairs with N× tail current:
```
g_m(N) = N × g_m(1)
GBW(N) = N × g_m(1) / (2π × C_load) = N × GBW(1)
```

**D×L verified**: Bandwidth scales with D (through g_m, which is an L property).

### Input-Referred Noise

```
v_n² = 4kT × (2/3) × (1/g_m)
```

For N parallel pairs:
```
g_m_total = N × g_m_single
v_n²(N) = v_n²(1) / N
```

**D×L verified**: Noise decreases with D (more transistors = more averaging).

### Common-Mode Range

```
V_cm_min = V_dsat5 + V_gs1
V_cm_max = VDD - V_sg3 + V_th1
```

These depend on threshold voltages (B), not on transistor count.

**B invariance verified**.

---

## Compensation Principle Application

The diff pair demonstrates the compensation principle in **cascoding**:

### Problem: Finite Output Resistance (Soft B)

Single diff pair has output resistance:
```
r_o = r_o1 || r_o3
```

This limits gain: A = g_m × r_o

### Solution: Cascode (Add L)

```
             VDD                     VDD
              │                       │
            [M7] ←─ V_casc_p        [M8]
              │                       │
            [M3]                    [M4]
              │                       │
   V_out- ────┤                       ├── V_out+
              │                       │
            [M5] ←─ V_casc_n        [M6]
              │                       │
            [M1]                    [M2]
              │                       │
              └───────────┬───────────┘
                         [M9]
                          │
                         GND
```

Cascoded output resistance:
```
r_o_cascode = g_m × r_o²
```

**L (cascading) compensates for B (finite output resistance)**.

---

## Summary

| Primitive | Diff Pair Manifestation | Scales with D? |
|-----------|------------------------|----------------|
| **B** | V_th, V_diff_max, CM range | No (topological) |
| **L** | C_gs, g_m, tail coupling | Yes (geometric) |
| **D** | Parallel pairs, width | Multiplier |

**BLD Formula for Diff Pair**:
```
g_m = D × g_m_single         # L property scales
C_in = D × C_gs              # L property scales
V_diff_max = constant        # B property invariant
V_cm_range = constant        # B property invariant
```

**Validated**: D multiplies L, not B.

---

## See Also

- [Op-Amp Analysis](./opamp-analysis.md) - Uses diff pair as input stage
- [Current Mirror Analysis](./current-mirror-analysis.md) - Used as active load
- [D×L Scaling Proof](../d_scaling_proof.md) - Mathematical proof
