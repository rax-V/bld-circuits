* Transistor Array Test
* Tests D×L scaling: 4 parallel NMOS transistors
* Should have: 4× L (capacitance), same B (mode count)

.PARAM VDD=1.8

* Power supply
VDD vdd 0 DC 1.8
VIN gate 0 DC 0.9

* 4 parallel NMOS transistors (D=4)
* Each has same B (cutoff/linear/saturation)
* But total capacitance = 4 × single capacitance
M1 out gate 0 0 NMOS W=1u L=100n
M2 out gate 0 0 NMOS W=1u L=100n
M3 out gate 0 0 NMOS W=1u L=100n
M4 out gate 0 0 NMOS W=1u L=100n

* Alternative: single transistor with NF=4
* M_equiv out gate 0 0 NMOS W=1u L=100n NF=4

* Load
RL out vdd 1k

.END
