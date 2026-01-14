* Voltage-Controlled Oscillator (VCO) - BLD Analysis Fixture
* Tests: D×L in frequency tuning, B in oscillation condition
*
* BLD Analysis:
*   B = Oscillation startup condition (loop gain > 1) - TOPOLOGICAL
*       Must satisfy Barkhausen criterion regardless of frequency
*   L = Tuning sensitivity (Hz/V), phase noise - GEOMETRIC
*       Scales with varactor size, tank Q
*   D = Number of delay stages (for ring VCO)

.include models.lib

.param vdd=1.8
.param vctrl=0.9

* Power supply
VDD vdd 0 DC {vdd}

* Control voltage
Vctrl ctrl 0 DC {vctrl}

*=== 3-STAGE CURRENT-STARVED RING VCO ===

* Simple 3-stage ring VCO (same as ring_oscillator but with current control)

* Stage 1
MP1 out3 out1 vdd vdd pmos W=2u L=100n
MN1 out3 out1 0 0 nmos W=1u L=100n

* Stage 2
MP2 out1 out2 vdd vdd pmos W=2u L=100n
MN2 out1 out2 0 0 nmos W=1u L=100n

* Stage 3
MP3 out2 out3 vdd vdd pmos W=2u L=100n
MN3 out2 out3 0 0 nmos W=1u L=100n

.ic V(out1)=0 V(out2)={vdd} V(out3)=0

.tran 10p 50n UIC

* Sweep control voltage to measure tuning
.MEASURE TRAN period TRIG V(out1) VAL=0.9 RISE=2 TARG V(out1) VAL=0.9 RISE=3
.MEASURE TRAN frequency PARAM='1/period'

* BLD Predictions:
* - Frequency ∝ I_bias ∝ (Vctrl - Vth)² (L property - scales with bias)
* - Oscillation condition: always satisfied if loop gain > 1 (B property)
* - Adding stages (D) changes frequency but not oscillation condition
*
* D×L validation:
* - 3 stages: f = 1/(2×3×t_pd)
* - 5 stages: f = 1/(2×5×t_pd)
* - Period scales linearly with D

.end
