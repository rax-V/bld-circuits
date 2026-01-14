* Single-Stage Amplifier - Compensation Test (B Deficiency)
* Common-source with active load

.include models.lib

* Power supply
VDD vdd 0 DC 1.8

* Bias current source (sets operating point)
Ibias vdd drain 50u

* Input
Vin in 0 DC 0.9 AC 1

* NMOS amplifier (common source)
M1 drain in 0 0 nmos W=10u L=1u

* Output is at drain node
.op
.ac dec 20 1 100Meg
.print ac vdb(drain) vp(drain)

.MEASURE AC gain_dc FIND vdb(drain) AT=1
.MEASURE AC gain_1k FIND vdb(drain) AT=1k
.MEASURE AC bw WHEN vdb(drain)='gain_dc-3' CROSS=1

.end
