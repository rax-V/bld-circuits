* Current Mirror D=1 - Single output transistor
* Tests: I_out = 1 × I_ref

.include models.lib

.param vdd=1.8
.param iref=10u

* Power supply
VDD vdd 0 DC {vdd}

* Reference current source
Iref vdd drain_ref DC {iref}

* Diode-connected reference transistor
M_ref drain_ref drain_ref 0 0 nmos W=2u L=1u

* Output transistor (D=1)
M_out1 drain_out drain_ref 0 0 nmos W=2u L=1u

* Voltage source to measure output current (0V, acts as ammeter)
Vout drain_out 0 DC 0.9

.op

* Measure currents
.MEASURE DC i_ref FIND I(Iref) AT=0
.MEASURE DC i_out FIND I(Vout) AT=0

.end
