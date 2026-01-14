* Differential Pair - BLD Analysis Fixture
* Tests: B (CM range, diff range), L (source coupling, g_m), D (parallel scaling)

.param vdd=1.8
.param vbias=0.4
.param vcm=0.9

* Power supply
VDD vdd 0 DC {vdd}

* Tail current source
Vbias bias 0 DC {vbias}
M5 source_common bias 0 0 nmos W=10u L=100n

* Differential pair transistors
M1 drain_n inp source_common 0 nmos W=2u L=100n
M2 drain_p inn source_common 0 nmos W=2u L=100n

* Active load (current mirror)
M3 drain_n drain_n vdd vdd pmos W=2u L=100n
M4 drain_p drain_n vdd vdd pmos W=2u L=100n

* Input sources
Vcm cm 0 DC {vcm}
Vdiff inp cm AC 1m
Ein inn cm inp cm -1

* Test points for BLD analysis:
* - V(drain_n), V(drain_p) = differential outputs
* - V(source_common) = tail node (L: coupling)
* - I(M5) = tail current (sets operating point)

* Boundary tests:
* B1: Common-mode range: V_cm_min < V_cm < V_cm_max
* B2: Differential range: |V_diff| < sqrt(2*I_tail/k)

* Link tests:
* L1: g_m = sqrt(2 * k * I_tail)
* L2: Source coupling creates differential action

.op
.dc Vdiff -100m 100m 1m
.ac dec 10 1 1G

* D×L scaling test: Double W for 2× g_m, 2× C_gs
* Expected: Bandwidth stays same (g_m/C ratio constant)

.end
