* 4-bit Flash ADC Comparator Array - BLD Analysis Fixture
* Tests: D×L in comparator scaling, B in threshold structure
*
* BLD Analysis:
*   B = Comparator decision boundaries - TOPOLOGICAL
*       Each comparator has same structure, just different Vref
*       Number of boundaries = 2^N - 1 = 15 for 4-bit
*   L = Total power, input capacitance - GEOMETRIC
*       Scales linearly with number of comparators (D)
*   D = Number of comparators = 15 for 4-bit

.include models.lib

.param vdd=1.8
.param i_tail=50u

* Power supply for comparators only
VDD vdd 0 DC {vdd}

* Reference voltages (ideal sources for clean D×L measurement)
* Vref_n = n × (1.8 / 16) for n = 1..15
Vref1 ref1 0 DC 0.1125
Vref2 ref2 0 DC 0.225
Vref3 ref3 0 DC 0.3375
Vref4 ref4 0 DC 0.45
Vref5 ref5 0 DC 0.5625
Vref6 ref6 0 DC 0.675
Vref7 ref7 0 DC 0.7875
Vref8 ref8 0 DC 0.9
Vref9 ref9 0 DC 1.0125
Vref10 ref10 0 DC 1.125
Vref11 ref11 0 DC 1.2375
Vref12 ref12 0 DC 1.35
Vref13 ref13 0 DC 1.4625
Vref14 ref14 0 DC 1.575
Vref15 ref15 0 DC 1.6875

* Input signal (ramp for testing)
Vin in 0 PWL(0 0 100n 1.8)

* === 15 COMPARATORS (D=15) ===
* Each comparator: differential pair with resistor load and ideal tail current

* Comparator 1
M1a d1a in tail1 0 nmos W=1u L=100n
M1b d1b ref1 tail1 0 nmos W=1u L=100n
R1a vdd d1a 10k
R1b vdd d1b 10k
I1_tail tail1 0 DC {i_tail}

* Comparator 2
M2a d2a in tail2 0 nmos W=1u L=100n
M2b d2b ref2 tail2 0 nmos W=1u L=100n
R2a vdd d2a 10k
R2b vdd d2b 10k
I2_tail tail2 0 DC {i_tail}

* Comparator 3
M3a d3a in tail3 0 nmos W=1u L=100n
M3b d3b ref3 tail3 0 nmos W=1u L=100n
R3a vdd d3a 10k
R3b vdd d3b 10k
I3_tail tail3 0 DC {i_tail}

* Comparator 4
M4a d4a in tail4 0 nmos W=1u L=100n
M4b d4b ref4 tail4 0 nmos W=1u L=100n
R4a vdd d4a 10k
R4b vdd d4b 10k
I4_tail tail4 0 DC {i_tail}

* Comparator 5
M5a d5a in tail5 0 nmos W=1u L=100n
M5b d5b ref5 tail5 0 nmos W=1u L=100n
R5a vdd d5a 10k
R5b vdd d5b 10k
I5_tail tail5 0 DC {i_tail}

* Comparator 6
M6a d6a in tail6 0 nmos W=1u L=100n
M6b d6b ref6 tail6 0 nmos W=1u L=100n
R6a vdd d6a 10k
R6b vdd d6b 10k
I6_tail tail6 0 DC {i_tail}

* Comparator 7
M7a d7a in tail7 0 nmos W=1u L=100n
M7b d7b ref7 tail7 0 nmos W=1u L=100n
R7a vdd d7a 10k
R7b vdd d7b 10k
I7_tail tail7 0 DC {i_tail}

* Comparator 8
M8a d8a in tail8 0 nmos W=1u L=100n
M8b d8b ref8 tail8 0 nmos W=1u L=100n
R8a vdd d8a 10k
R8b vdd d8b 10k
I8_tail tail8 0 DC {i_tail}

* Comparator 9
M9a d9a in tail9 0 nmos W=1u L=100n
M9b d9b ref9 tail9 0 nmos W=1u L=100n
R9a vdd d9a 10k
R9b vdd d9b 10k
I9_tail tail9 0 DC {i_tail}

* Comparator 10
M10a d10a in tail10 0 nmos W=1u L=100n
M10b d10b ref10 tail10 0 nmos W=1u L=100n
R10a vdd d10a 10k
R10b vdd d10b 10k
I10_tail tail10 0 DC {i_tail}

* Comparator 11
M11a d11a in tail11 0 nmos W=1u L=100n
M11b d11b ref11 tail11 0 nmos W=1u L=100n
R11a vdd d11a 10k
R11b vdd d11b 10k
I11_tail tail11 0 DC {i_tail}

* Comparator 12
M12a d12a in tail12 0 nmos W=1u L=100n
M12b d12b ref12 tail12 0 nmos W=1u L=100n
R12a vdd d12a 10k
R12b vdd d12b 10k
I12_tail tail12 0 DC {i_tail}

* Comparator 13
M13a d13a in tail13 0 nmos W=1u L=100n
M13b d13b ref13 tail13 0 nmos W=1u L=100n
R13a vdd d13a 10k
R13b vdd d13b 10k
I13_tail tail13 0 DC {i_tail}

* Comparator 14
M14a d14a in tail14 0 nmos W=1u L=100n
M14b d14b ref14 tail14 0 nmos W=1u L=100n
R14a vdd d14a 10k
R14b vdd d14b 10k
I14_tail tail14 0 DC {i_tail}

* Comparator 15
M15a d15a in tail15 0 nmos W=1u L=100n
M15b d15b ref15 tail15 0 nmos W=1u L=100n
R15a vdd d15a 10k
R15b vdd d15b 10k
I15_tail tail15 0 DC {i_tail}

.op
.tran 1n 100n

* Measure total supply current (power)
.MEASURE TRAN i_total AVG I(VDD) FROM=10n TO=90n

* BLD Predictions:
* - 4-bit ADC has 15 decision boundaries (B)
* - Each comparator has identical structure (B invariant per comparator)
* - Total current = 15 × I_tail = 750µA (D×L)
* - Total power = 15 × P_single (D×L)
*
* This is why flash ADCs don't scale well:
* - 4-bit: D=15, power = 15×
* - 8-bit: D=255, power = 255×
* - The exponential D growth makes high-resolution flash impractical

.end
