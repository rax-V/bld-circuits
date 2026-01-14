* 3-bit Flash ADC Comparator Array - BLD Analysis Fixture
* Tests: D×L in comparator scaling, B in threshold structure
*
* BLD Analysis:
*   B = Comparator decision boundaries - TOPOLOGICAL
*       Each comparator has same structure, just different Vref
*       Number of boundaries = 2^N - 1 = 7 for 3-bit
*   L = Total power, input capacitance - GEOMETRIC
*       Scales linearly with number of comparators (D)
*   D = Number of comparators = 7 for 3-bit

.include models.lib

.param vdd=1.8
.param i_tail=50u

* Power supply for comparators only
VDD vdd 0 DC {vdd}

* Reference voltages (ideal sources for clean D×L measurement)
Vref1 ref1 0 DC 0.225
Vref2 ref2 0 DC 0.450
Vref3 ref3 0 DC 0.675
Vref4 ref4 0 DC 0.900
Vref5 ref5 0 DC 1.125
Vref6 ref6 0 DC 1.350
Vref7 ref7 0 DC 1.575

* Input signal (ramp for testing)
Vin in 0 PWL(0 0 100n 1.8)

* === 7 COMPARATORS (D=7) ===
* Each comparator: differential pair with resistor load and ideal tail current

* Comparator 1 (Vref1 = 0.225V)
M1a d1a in tail1 0 nmos W=1u L=100n
M1b d1b ref1 tail1 0 nmos W=1u L=100n
R1a vdd d1a 10k
R1b vdd d1b 10k
I1_tail tail1 0 DC {i_tail}

* Comparator 2 (Vref2 = 0.45V)
M2a d2a in tail2 0 nmos W=1u L=100n
M2b d2b ref2 tail2 0 nmos W=1u L=100n
R2a vdd d2a 10k
R2b vdd d2b 10k
I2_tail tail2 0 DC {i_tail}

* Comparator 3 (Vref3 = 0.675V)
M3a d3a in tail3 0 nmos W=1u L=100n
M3b d3b ref3 tail3 0 nmos W=1u L=100n
R3a vdd d3a 10k
R3b vdd d3b 10k
I3_tail tail3 0 DC {i_tail}

* Comparator 4 (Vref4 = 0.9V)
M4a d4a in tail4 0 nmos W=1u L=100n
M4b d4b ref4 tail4 0 nmos W=1u L=100n
R4a vdd d4a 10k
R4b vdd d4b 10k
I4_tail tail4 0 DC {i_tail}

* Comparator 5 (Vref5 = 1.125V)
M5a d5a in tail5 0 nmos W=1u L=100n
M5b d5b ref5 tail5 0 nmos W=1u L=100n
R5a vdd d5a 10k
R5b vdd d5b 10k
I5_tail tail5 0 DC {i_tail}

* Comparator 6 (Vref6 = 1.35V)
M6a d6a in tail6 0 nmos W=1u L=100n
M6b d6b ref6 tail6 0 nmos W=1u L=100n
R6a vdd d6a 10k
R6b vdd d6b 10k
I6_tail tail6 0 DC {i_tail}

* Comparator 7 (Vref7 = 1.575V)
M7a d7a in tail7 0 nmos W=1u L=100n
M7b d7b ref7 tail7 0 nmos W=1u L=100n
R7a vdd d7a 10k
R7b vdd d7b 10k
I7_tail tail7 0 DC {i_tail}

.op
.tran 1n 100n

* Measure total supply current (power)
.MEASURE TRAN i_total AVG I(VDD) FROM=10n TO=90n

* BLD Predictions:
* - 3-bit ADC has 7 decision boundaries (B)
* - Each comparator has identical structure (B invariant per comparator)
* - Total current = 7 × I_tail = 350µA (D×L)
* - Total power = 7 × P_single (D×L)

.end
