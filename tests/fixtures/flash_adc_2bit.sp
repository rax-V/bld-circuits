* 2-bit Flash ADC Comparator Array - BLD Analysis Fixture
* Tests: D×L in comparator scaling, B in threshold structure
*
* BLD Analysis:
*   B = Comparator decision boundaries - TOPOLOGICAL
*       Each comparator has same structure, just different Vref
*       Number of boundaries = 2^N - 1 = 3 for 2-bit
*   L = Total power, input capacitance - GEOMETRIC
*       Scales linearly with number of comparators (D)
*   D = Number of comparators = 3 for 2-bit

.include models.lib

.param vdd=1.8
.param i_tail=50u

* Power supply for comparators only
VDD vdd 0 DC {vdd}

* Reference voltages (ideal sources for clean D×L measurement)
Vref1 ref1 0 DC 0.45
Vref2 ref2 0 DC 0.90
Vref3 ref3 0 DC 1.35

* Input signal (ramp for testing)
Vin in 0 PWL(0 0 100n 1.8)

* === 3 COMPARATORS (D=3) ===
* Each comparator: differential pair with resistor load and ideal tail current

* Comparator 1 (Vref1 = 0.45V)
M1a d1a in tail1 0 nmos W=1u L=100n
M1b d1b ref1 tail1 0 nmos W=1u L=100n
R1a vdd d1a 10k
R1b vdd d1b 10k
I1_tail tail1 0 DC {i_tail}

* Comparator 2 (Vref2 = 0.9V)
M2a d2a in tail2 0 nmos W=1u L=100n
M2b d2b ref2 tail2 0 nmos W=1u L=100n
R2a vdd d2a 10k
R2b vdd d2b 10k
I2_tail tail2 0 DC {i_tail}

* Comparator 3 (Vref3 = 1.35V)
M3a d3a in tail3 0 nmos W=1u L=100n
M3b d3b ref3 tail3 0 nmos W=1u L=100n
R3a vdd d3a 10k
R3b vdd d3b 10k
I3_tail tail3 0 DC {i_tail}

.op
.tran 1n 100n

* Measure total supply current (power)
.MEASURE TRAN i_total AVG I(VDD) FROM=10n TO=90n

* BLD Predictions:
* - 2-bit ADC has 3 decision boundaries (B)
* - Each comparator has identical structure (B invariant per comparator)
* - Total current = 3 × I_tail = 150µA (D×L)
* - Total power = 3 × P_single (D×L)

.end
