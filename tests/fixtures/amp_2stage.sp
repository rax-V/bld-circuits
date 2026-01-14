* Two-Stage Amplifier - Compensation Test (L Compensation)
* Two cascaded common-source stages

.include models.lib

* Power supply
VDD vdd 0 DC 1.8

* Bias current sources
Ibias1 vdd drain1 50u
Ibias2 vdd drain2 50u

* Input
Vin in 0 DC 0.9 AC 1

* Stage 1: First common-source amplifier
M1 drain1 in 0 0 nmos W=10u L=1u

* Coupling capacitor (AC coupling between stages)
Cc drain1 gate2 100p

* Bias for second stage gate
Rbias vdd gate2 1Meg
Rbias2 gate2 0 1Meg

* Stage 2: Second common-source amplifier
M2 drain2 gate2 0 0 nmos W=10u L=1u

.op
.ac dec 20 1 100Meg
.print ac vdb(drain1) vdb(drain2)

.MEASURE AC gain1_dc FIND vdb(drain1) AT=1
.MEASURE AC gain2_dc FIND vdb(drain2) AT=1
.MEASURE AC gain1_1k FIND vdb(drain1) AT=1k
.MEASURE AC gain2_1k FIND vdb(drain2) AT=1k

.end
