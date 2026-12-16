// rx_tia_core P3.6b — fixed Rf=4000 Cf=26.53p topo=twostage
subckt rx_tia_core (inp inn outp outn vdd vss)
  mp1_p (m1_p inp vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=8
  mn1_p (m1_p inp vss vss) sg13_lv_nmos w=40u l=0.5u ng=8
  mp2_p (m2_p m1_p vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=4
  mn2_p (m2_p m1_p vss vss) sg13_lv_nmos w=40u l=0.5u ng=4
  mp3_p (outp m2_p vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=2
  mn3_p (outp m2_p vss vss) sg13_lv_nmos w=40u l=0.5u ng=2
  cm_p (outp m2_p) capacitor c=500f
  mp1_n (m1_n inn vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=8
  mn1_n (m1_n inn vss vss) sg13_lv_nmos w=40u l=0.5u ng=8
  mp2_n (m2_n m1_n vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=4
  mn2_n (m2_n m1_n vss vss) sg13_lv_nmos w=40u l=0.5u ng=4
  mp3_n (outn m2_n vdd vdd) sg13_lv_pmos w=80u l=0.5u ng=2
  mn3_n (outn m2_n vss vss) sg13_lv_nmos w=40u l=0.5u ng=2
  cm_n (outn m2_n) capacitor c=500f
  rfp (outp inp) resistor r=4000 noisy=1
  rfn (outn inn) resistor r=4000 noisy=1
  cfp (outp inp) capacitor c=26.53p
  cfn (outn inn) capacitor c=26.53p
ends

