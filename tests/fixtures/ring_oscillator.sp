* Ring Oscillator - BLD Analysis Fixture
* Tests: D×L in timing (period = 2 × N × t_pd)

.include models.lib

.param vdd=1.0
.param wp=2u
.param wn=1u
.param l=100n

* Power supply
VDD vdd 0 DC {vdd}

*=== 3-STAGE RING OSCILLATOR ===

* Inverter 1
M1p out3 out1 vdd vdd pmos W={wp} L={l}
M1n out3 out1 0 0 nmos W={wn} L={l}

* Inverter 2
M2p out1 out2 vdd vdd pmos W={wp} L={l}
M2n out1 out2 0 0 nmos W={wn} L={l}

* Inverter 3
M3p out2 out3 vdd vdd pmos W={wp} L={l}
M3n out2 out3 0 0 nmos W={wn} L={l}

* Initial condition to start oscillation
.ic V(out1)=0 V(out2)={vdd} V(out3)=0

* Test points for BLD analysis:
* - V(out1), V(out2), V(out3) = node voltages
* - Measure period T and calculate t_pd = T / (2 × N)

* D×L validation:
* For N=3 stages: T = 2 × 3 × t_pd = 6 × t_pd
* For N=5 stages: T = 2 × 5 × t_pd = 10 × t_pd
* Period scales LINEARLY with stage count (D)

*=== 5-STAGE RING OSCILLATOR (commented, enable for comparison) ===
* Uncomment to test D×L scaling directly

* .param N=5
* M4p out3 out4 vdd vdd pmos W={wp} L={l}
* M4n out3 out4 0 0 nmos W={wn} L={l}
* M5p out4 out5 vdd vdd pmos W={wp} L={l}
* M5n out4 out5 0 0 nmos W={wn} L={l}
* (reconnect out5 -> out1 for 5-stage ring)

.tran 10p 10n UIC

* Expected results (65nm-like parameters):
* t_pd ≈ 10-20 ps per stage
* T (3-stage) ≈ 60-120 ps
* f (3-stage) ≈ 8-16 GHz
*
* B invariance check:
* - V_th should be same for all stages
* - Switching point ≈ VDD/2 regardless of N
*
* L scaling check:
* - Adding stages increases period (D×L)
* - Power per stage is constant
* - Total delay = sum of individual delays

.measure tran period trig V(out1) val={vdd/2} rise=2 targ V(out1) val={vdd/2} rise=3
.measure tran t_pd param='period/6'
.measure tran frequency param='1/period'

.end
