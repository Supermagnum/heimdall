// rx_tia_core P3.4 — fixed Rf=2000 inverter TIA (0 dB bank)
subckt rx_tia_core (inp inn outp outn vdd vss)
  mp_p (outp inp vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=4
  mn_p (outp inp vss vss) sg13_lv_nmos w=20u l=0.5u ng=4
  mp_n (outn inn vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=4
  mn_n (outn inn vss vss) sg13_lv_nmos w=20u l=0.5u ng=4
  rfp (outp inp) resistor r=2000
  rfn (outn inn) resistor r=2000
  cfp (outp inp) capacitor c=0.25p
  cfn (outn inn) capacitor c=0.25p
ends

