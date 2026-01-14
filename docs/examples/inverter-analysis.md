# CMOS Inverter: BLD Analysis

> **Status**: Reference Example

The CMOS inverter is the simplest logic gate and the ideal starting point for BLD circuit analysis.

---

## Circuit Schematic

```
         VDD
          │
          │
      ┌───┴───┐
      │ PMOS  │ M1
      │  ├────┤
      │  │    │
Vin ──┼──┤    ├──┬── Vout
      │  │    │  │
      │  ├────┤  │
      │ NMOS  │  │
      └───┬───┘  │
          │    C_load
          │      │
         GND    GND
```

---

## BLD Structure Extraction

### Q1: Where does behavior partition? (Boundaries)

**Ask**: "What values cause different interpretations or behaviors?"

| Boundary | Discriminator | Threshold | Regions |
|----------|--------------|-----------|---------|
| **B1: Inverter switching** | V_in | V_th_inv ≈ VDD/2 | {low_output, high_output} |
| **B2: NMOS mode** | V_gs_n - V_th_n | V_th_n | {cutoff, conducting} |
| **B3: PMOS mode** | V_sg_p - V_th_p | V_th_p | {cutoff, conducting} |
| **B4: NMOS region** | V_ds_n - V_dsat_n | V_dsat_n | {linear, saturation} |
| **B5: PMOS region** | V_sd_p - V_dsat_p | V_dsat_p | {linear, saturation} |

**Total B count**: 5 boundaries

**Key insight**: These boundaries are **TOPOLOGICAL** - they describe WHERE mode changes occur, not HOW MUCH current flows. If we add more inverters in parallel or cascade, **B count stays at 5**.

---

### Q2: What connects to what? (Links)

**Ask**: "What references, affects, or depends on what?"

| Link | Source | Target | Type | Value |
|------|--------|--------|------|-------|
| **L1: Input capacitance** | V_in | NMOS gate | Capacitive | C_gs_n + C_gd_n |
| **L2: Input capacitance** | V_in | PMOS gate | Capacitive | C_gs_p + C_gd_p |
| **L3: Output capacitance** | V_out | load | Capacitive | C_load |
| **L4: Miller capacitance** | V_in | V_out | Capacitive | C_gd_n + C_gd_p |
| **L5: NMOS channel** | V_out | GND | Resistive | R_on_n |
| **L6: PMOS channel** | VDD | V_out | Resistive | R_on_p |

**Total input capacitance**:
```
C_in = C_gs_n + C_gs_p + C_gd_n + C_gd_p
     ≈ 2 × C_ox × W × L  (for symmetric sizing)
```

**Key insight**: All L values are **GEOMETRIC** - they scale with device dimensions.

---

### Q3: What repeats? (Dimensions)

**Ask**: "What has multiple homogeneous instances?"

For a single inverter, D = 1.

**Scaling scenarios**:

| Configuration | D | L scales by | B scales by |
|---------------|---|-------------|-------------|
| Single inverter | 1 | 1× | 1× |
| 2 parallel inverters | 2 | 2× | 1× |
| 4 parallel inverters | 4 | 4× | 1× |
| N-stage buffer chain | N | N× | 1× |

---

## D×L Scaling Verification

### Parallel Inverters (Width Scaling)

When we put N inverters in parallel (equivalent to making W → N×W):

```
C_in(N) = N × C_in(1)     # L scales with D ✓
V_th_inv(N) = V_th_inv(1)  # B is invariant ✓
```

**Physical explanation**:
- Capacitance is C = ε × A / d, where A = W × L
- Doubling width doubles area, doubles capacitance
- Threshold voltage is V_th = V_FB + 2φ_F + γ√(2φ_F)
- No W or N in the formula - purely material property

### Cascaded Inverters (Buffer Chain)

When we cascade N inverters:

```
Delay = N × t_pd          # Total delay scales with D ✓
Power = N × P_single      # Total power scales with D ✓
V_th per stage = V_th     # B is invariant at each stage ✓
```

---

## Cost Predictions

### Power Dissipation

```
P_dynamic = C_load × VDD² × f
```

For N parallel transistors driving the same load:
```
P = (N × C_in_single) × VDD² × f = N × P_single
```

**D×L verified**: Power scales linearly with transistor count.

### Propagation Delay

```
t_pd = 0.69 × R_on × C_load
```

For N parallel transistors (R_on → R_on/N):
```
t_pd(N) = 0.69 × (R_on/N) × C_load = t_pd(1) / N
```

**Insight**: Parallel transistors reduce delay by factor D, which is equivalent to saying "D×L_resistive decreases total L_resistive."

### Noise Margins

```
NM_H = V_OH - V_IH
NM_L = V_IL - V_OL
```

These depend on V_th (a B parameter), NOT on transistor count. Adding parallel inverters doesn't change noise margins.

**B invariance verified**.

---

## Physical Interpretation

### Why B is Topological

The inverter switching threshold is:
```
V_th_inv = (V_th_n + (Vdd - |V_th_p|)√(k_p/k_n)) / (1 + √(k_p/k_n))
```

Where k = μ × C_ox × (W/L).

For symmetric sizing (k_p = k_n):
```
V_th_inv = (V_th_n + Vdd - |V_th_p|) / 2 ≈ VDD/2
```

This depends on:
- Material properties (V_th_n, V_th_p, μ, C_ox)
- Geometry **ratios** (W/L ratio, not absolute size)

**NOT on absolute dimensions or transistor count**.

### Why L is Geometric

Input capacitance is:
```
C_in = C_ox × W × L × (some geometry factor)
```

This **explicitly contains** the gate area W×L. Scaling W or adding parallel devices scales C proportionally.

---

## Compensation Principle Application

For an inverter, the compensation principle manifests in **buffer chains**:

**Problem**: Single inverter has limited drive strength (weak B sharpness in transition)

**Solution**: Cascade multiple stages with tapering

```
In → [×1] → [×4] → [×16] → [×64] → Out

Each stage has soft transition, but cascade sharpens overall response.
```

This is L compensating for B: adding stages (increasing L connectivity) compensates for each stage's limited gain.

**Optimal tapering factor**: e ≈ 2.72 (minimizes total delay)

---

## Summary

| Primitive | Inverter Manifestation | Scales with D? |
|-----------|----------------------|----------------|
| **B** | V_th, switching threshold | No (topological) |
| **L** | C_gs, C_gd, C_load, R_on | Yes (geometric) |
| **D** | Parallel count, cascade stages | Multiplier |

**BLD Formula for Inverter**:
```
Delay = B_invariant + D × L_RC
Power = D × L_C × V² × f
```

**Validated**: D multiplies L, not B.

---

## See Also

- [Current Mirror Analysis](./current-mirror-analysis.md) - B as saturation requirement
- [Ring Oscillator Analysis](./ring-oscillator-analysis.md) - D×L in timing
- [D×L Scaling Proof](../d_scaling_proof.md) - Mathematical proof
