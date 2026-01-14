* Bandgap Reference - BLD Analysis Fixture
* Tests: B (temperature compensation point), L (resistor ratios)
*
* BLD Analysis:
*   B = Temperature compensation point (~1.2V) - TOPOLOGICAL
*       The bandgap voltage is a fundamental constant, invariant with sizing
*   L = Resistor network, current mirrors - GEOMETRIC
*       Scale with D (parallel BJTs for better matching)
*   D = Number of parallel BJTs for averaging

.include models.lib

.param vdd=3.3

* Power supply
VDD vdd 0 DC {vdd}

* Op-amp (simplified as VCVS for now)
* In real design, this would be a full op-amp
Eamp vp 0 vref vn 10000

* PTAT current generator
* Q1: 1× area, Q2: 8× area (emitter area ratio)
Q1 c1 c1 e1 npn
R1 e1 0 10k

* Q2 with 8× area (8 parallel BJTs = D=8)
Q2a c2 c1 e2 npn
Q2b c2 c1 e2 npn
Q2c c2 c1 e2 npn
Q2d c2 c1 e2 npn
Q2e c2 c1 e2 npn
Q2f c2 c1 e2 npn
Q2g c2 c1 e2 npn
Q2h c2 c1 e2 npn
R2 e2 0 10k

* Current mirror (PMOS)
MP1 c1 vp vdd vdd pmos W=10u L=1u
MP2 c2 vp vdd vdd pmos W=10u L=1u
MP3 vref vp vdd vdd pmos W=10u L=1u

* Output resistor network
* Vref = Vbe + (R3/R2) × ΔVbe
* For bandgap: R3/R2 chosen so Vref ≈ 1.2V
R3 vref vn 50k

* Feedback node
Rfb vn 0 10k

* BJT model (simple NPN)
.MODEL npn NPN BF=100 IS=1e-16 VAF=100

.op
.dc TEMP -40 125 5

* Measure reference voltage at different temperatures
.MEASURE DC vref_25 FIND V(vref) AT=25
.MEASURE DC vref_m40 FIND V(vref) AT=-40
.MEASURE DC vref_125 FIND V(vref) AT=125
.MEASURE DC tempco DERIV V(vref) AT=25

* BLD Predictions:
* - Vref ≈ 1.2V (B property - bandgap of silicon)
* - Temperature coefficient < 100 ppm/°C at compensation point
* - D (parallel BJTs) improves matching but doesn't change Vref

.end
