// rx_tia_core P3.4d — fixed Rf=4000 Cf=26.53p (0 dB bank)
subckt rx_tia_core (inp inn outp outn vdd vss)
  mp_p (outp inp vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=8
  mn_p (outp inp vss vss) sg13_lv_nmos w=40u l=0.5u ng=8
  mp_n (outn inn vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=8
  mn_n (outn inn vss vss) sg13_lv_nmos w=40u l=0.5u ng=8
  rfp (outp inp) resistor r=4000 noisy=1
  rfn (outn inn) resistor r=4000 noisy=1
  cfp (outp inp) capacitor c=26.53p
  cfn (outn inn) capacitor c=26.53p
ends

