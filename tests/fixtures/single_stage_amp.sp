* Single-Stage Amplifier - BLD Compensation Test
* Tests: B deficiency (limited per-stage gain)
* Compare with opamp_miller.sp (L compensation via 2 stages)

.include models.lib

.param vdd=1.8
.param vbias=0.7
.param vcm=0.9

* Power supply
VDD vdd 0 DC {vdd}

* Bias voltage
Vbias bias 0 DC {vbias}

*=== SINGLE GAIN STAGE ===
* This is equivalent to just Stage 1 of the two-stage op-amp
* Without Stage 2, the gain is limited (B deficiency)

* Tail current source
M5 source_common bias 0 0 nmos W=10u L=100n

* Input differential pair
M1 out inp source_common 0 nmos W=2u L=100n
M2 drain_p inn source_common 0 nmos W=2u L=100n

* Active load (current mirror)
M3 out out vdd vdd pmos W=2u L=100n
M4 drain_p out vdd vdd pmos W=2u L=100n

* Load capacitor
Cload out 0 5p

*=== INPUT ===
* Differential input using voltage sources
Vinp inp 0 DC {vcm} AC 0.5m
Vinn inn 0 DC {vcm} AC -0.5m

* BLD Analysis:
* - This single stage has LIMITED GAIN (B deficiency)
* - Gain A1 ≈ g_m × r_o ≈ 20-40 dB
* - Cannot achieve 60+ dB without adding more stages (L compensation)
*
* The key insight:
* - B (saturation mode) limits per-stage gain
* - L (cascading stages) compensates by multiplying gains
* - Total_gain = A1 × A2 × ... (exponential, not linear)

.op
.ac dec 20 1 1G
.print ac vdb(out)

* Measure DC gain
.MEASURE AC dc_gain MAX vdb(out) FROM=1 TO=100
* Measure gain at 1kHz
.MEASURE AC gain_1k FIND vdb(out) AT=1k

* Expected results:
* - DC gain ≈ 20-40 dB (LIMITED - B deficiency)
* - Compare with two-stage: 60+ dB (L compensation)

.end
