* Simple Common-Source Amplifier for AC Test
* Minimal circuit to verify AC analysis works

.include models.lib

* Power supply
VDD vdd 0 DC 1.8

* Bias resistor
Rbias vdd gate 100k

* Input coupling
Cin in gate 1u
Vin in 0 DC 0 AC 1m

* NMOS amplifier
M1 drain gate 0 0 nmos W=10u L=1u

* Load resistor
Rload vdd drain 10k

* Output
Cout drain out 1u
Rout out 0 1Meg

.op
.ac dec 10 100 100Meg

.MEASURE AC gain_mid FIND vdb(out) AT=10k
.MEASURE AC gain_low FIND vdb(out) AT=100

.end
