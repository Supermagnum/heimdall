// rx_tia_core P3.2c / P3.3 — VCVS VG stand-in (A=-200) [SCH]
// Transistor OTA sizing is P3.3; .sch has 2-stage long-L inverter sketch.
subckt rx_tia_core (inp out vdd vss)
  vcm (vcm vss) vsource dc=0.6
  eg (out vcm inp vcm) vcvs gain=-500
  rf (out inp) resistor r=2k
  cf (out inp) capacitor c=0.25p
ends

