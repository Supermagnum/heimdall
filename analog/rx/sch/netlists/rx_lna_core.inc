// rx_lna P3.1b — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w=5u l=0.13u ng=1
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r=5k
  ms (cas gate src 0) sg13_lv_nmos w=100u l=0.13u ng=20
  mc (drain vcas cas 0) sg13_lv_nmos w=100u l=0.13u ng=20
  ls (src 0) inductor l=2.2n
  cex (gate src) capacitor c=1.2p
  cg (rf_in gate) capacitor c=20p
  rload (vr_ana2 drain) resistor r=280
  cout (drain att_in) capacitor c=8p
  ra1 (att_in t1) resistor r=70.7
  ra2 (t1 t2) resistor r=100
  ra3 (t2 t3) resistor r=200
  ra4 (t3 0) resistor r=50
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p01a (mid01 g0 t1 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p10a (mid10 g0b t2 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p11a (mid11 g0 t3 0) sg13_lv_nmos w=40u l=0.13u ng=8
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w=40u l=0.13u ng=8
  rout_dc (rf_out 0) resistor r=10k
ends
