* Current Mirror - BLD Analysis Fixture
* Tests: B (saturation boundaries), L (gate coupling, capacitance), D (multiple outputs)

.param vdd=1.0

* Power supply
VDD vdd 0 DC {vdd}

* Reference current source
Iref vdd drain_ref DC 10u

* Diode-connected reference transistor (M1)
M1 drain_ref drain_ref 0 0 nmos W=1u L=100n

* Output transistor (M2) - basic mirror
M2 drain_out drain_ref 0 0 nmos W=1u L=100n

* Load resistor for output
Rload vdd drain_out 50k

* Test points for BLD analysis:
* - V(drain_ref) = V_gs = gate voltage (L: coupling node)
* - V(drain_out) = output voltage (should track reference when in saturation)
* - I(M1) = I_ref (reference current)
* - I(M2) = I_out (should equal I_ref for matched devices)

* Saturation check (B boundaries):
* M1: V_ds1 = V_gs1 > V_th (diode-connected, always saturated)
* M2: V_ds2 > V_gs - V_th (depends on load)

.op
.dc Iref 1u 50u 1u

* D×L scaling test: Add parallel output transistors
* M3 drain_out2 drain_ref 0 0 nmos W=1u L=100n
* M4 drain_out3 drain_ref 0 0 nmos W=1u L=100n
* Expected: I_out_total = 3 × I_ref, C_gate_total = 3 × C_gs

.end
