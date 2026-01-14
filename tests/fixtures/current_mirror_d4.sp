* Current Mirror D=4 - Four parallel output transistors
* Tests: I_out = 4 × I_ref

.include models.lib

.param vdd=1.8
.param iref=10u

* Power supply
VDD vdd 0 DC {vdd}

* Reference current source
Iref vdd drain_ref DC {iref}

* Diode-connected reference transistor
M_ref drain_ref drain_ref 0 0 nmos W=2u L=1u

* Output transistors (D=4, parallel)
M_out1 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out2 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out3 drain_out drain_ref 0 0 nmos W=2u L=1u
M_out4 drain_out drain_ref 0 0 nmos W=2u L=1u

* Voltage source to measure output current
Vout drain_out 0 DC 0.9

.op

.end
