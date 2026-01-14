* Inverter Power Test D=4 - Four parallel inverters
* Tests: P = D × P_single

.include models.lib

.param vdd=1.8

* Power supply
VDD vdd 0 DC {vdd}

* Input clock (switching signal)
Vin in 0 PULSE(0 {vdd} 0 100p 100p 4.9n 10n)

* Inverter 1
MP1 out1 in vdd vdd pmos W=2u L=100n
MN1 out1 in 0 0 nmos W=1u L=100n
CL1 out1 0 10f

* Inverter 2
MP2 out2 in vdd vdd pmos W=2u L=100n
MN2 out2 in 0 0 nmos W=1u L=100n
CL2 out2 0 10f

* Inverter 3
MP3 out3 in vdd vdd pmos W=2u L=100n
MN3 out3 in 0 0 nmos W=1u L=100n
CL3 out3 0 10f

* Inverter 4
MP4 out4 in vdd vdd pmos W=2u L=100n
MN4 out4 in 0 0 nmos W=1u L=100n
CL4 out4 0 10f

.tran 10p 100n UIC

.MEASURE TRAN i_avg AVG I(VDD) FROM=10n TO=100n
.MEASURE TRAN i_peak MAX I(VDD) FROM=10n TO=100n

.end
