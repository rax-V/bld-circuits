* CMOS Inverter
* Simple test case for BLD analysis

.include models.lib

.PARAM VDD=1.8

* Power supply
VDD vdd 0 DC 1.8
VSS vss 0 DC 0

* Input
VIN in 0 PULSE(0 1.8 0 1n 1n 5n 10n)

* CMOS Inverter
* PMOS: drain=out, gate=in, source=vdd, bulk=vdd
MP1 out in vdd vdd PMOS W=2u L=100n

* NMOS: drain=out, gate=in, source=vss, bulk=vss
MN1 out in vss vss NMOS W=1u L=100n

* Load capacitor
CL out 0 10f

* Analysis
.OP
.TRAN 100p 20n UIC
.MEASURE TRAN t_rise TRIG V(out) VAL=0.18 RISE=1 TARG V(out) VAL=1.62 RISE=1
.MEASURE TRAN t_fall TRIG V(out) VAL=1.62 FALL=1 TARG V(out) VAL=0.18 FALL=1
.MEASURE TRAN t_pd PARAM='(t_rise+t_fall)/2'

.END
