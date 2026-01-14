* Two-Stage Miller Op-Amp - BLD Analysis Fixture
* Tests: Compensation principle (L compensates for B), D×L in GBW

.include models.lib

.param vdd=1.8
.param vbias1=0.7
.param vbias2=1.4
.param vcm=0.9

* Power supply
VDD vdd 0 DC {vdd}

* Bias voltages
Vbias1 bias1 0 DC {vbias1}
Vbias2 bias2 0 DC {vbias2}

*=== STAGE 1: Differential Input Stage ===
* Tail current source
M5 source_common bias1 0 0 nmos W=10u L=100n

* Input differential pair
M1 stage1_out inp source_common 0 nmos W=2u L=100n
M2 drain_p inn source_common 0 nmos W=2u L=100n

* Active load (current mirror)
M3 stage1_out stage1_out vdd vdd pmos W=2u L=100n
M4 drain_p stage1_out vdd vdd pmos W=2u L=100n

*=== STAGE 2: Output Stage ===
* Output transistor
M6 out stage1_out vdd vdd pmos W=10u L=100n

* Output current source
M7 out bias1 0 0 nmos W=5u L=100n

*=== MILLER COMPENSATION ===
* Compensation capacitor (THE KEY L for compensation)
Cc stage1_out out 1p

* Load capacitor
Cload out 0 5p

*=== INPUT ===
* Differential input using voltage sources
Vinp inp 0 DC {vcm} AC 0.5m
Vinn inn 0 DC {vcm} AC -0.5m

* Test points for BLD analysis:
* - V(stage1_out) = first stage output (internal node)
* - V(out) = final output
* - Miller capacitor Cc creates dominant pole

* Compensation principle validation:
* - Stage 1 gain A1 ≈ g_m1 * r_o1 ≈ 50-100
* - Stage 2 gain A2 ≈ g_m6 * r_o6 ≈ 100-500
* - Total gain = A1 × A2 ≈ 10,000+ (L compensates for B)

* BLD predictions:
* - GBW = g_m1 / (2π × Cc) - scales with D through g_m
* - Phase margin ≈ 60° - B property (topology), invariant with sizing
* - Slew rate = I_tail / Cc - scales with D through current

.op
.ac dec 20 1 1G
.print ac vdb(out)

* Measure DC gain (at low frequency)
.MEASURE AC dc_gain MAX vdb(out) FROM=1 TO=100
* Measure gain at 1kHz
.MEASURE AC gain_1k FIND vdb(out) AT=1k

* Expected results:
* - DC gain > 60 dB (L compensation via 2 stages)
* - Unity-gain frequency ≈ g_m1/(2π×Cc)
* - Phase margin > 45°

.end
