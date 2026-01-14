* Inverter Power Test D=1 - Single inverter
* Tests: P = D × P_single

.include models.lib

.param vdd=1.8
.param freq=100Meg

* Power supply
VDD vdd 0 DC {vdd}

* Input clock (switching signal)
Vin in 0 PULSE(0 {vdd} 0 100p 100p 4.9n 10n)

* Single inverter (D=1)
MP1 out in vdd vdd pmos W=2u L=100n
MN1 out in 0 0 nmos W=1u L=100n

* Load capacitor
CL out 0 10f

.tran 10p 100n UIC

* Measure average supply current (power = VDD × I_avg)
.MEASURE TRAN i_avg AVG I(VDD) FROM=10n TO=100n
.MEASURE TRAN i_peak MAX I(VDD) FROM=10n TO=100n

.end
