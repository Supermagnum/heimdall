// rx_lna P3.9h — keep in sync with build_lna.py
// PMOS current-source load, stack replica (P3.9h)
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w=7.5u l=0.13u ng=1
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r=5k
  ms (cas gate src 0) sg13_lv_nmos w=150u l=0.13u ng=30
  mc (drain vcas cas 0) sg13_lv_nmos w=150u l=0.13u ng=30
  ls (src 0) inductor l=8.2n
  cex (gate src) capacitor c=3.3p
  cg (rf_in gate) capacitor c=20p
  mload (drain vrep vr_ana2 vr_ana2) sg13_lv_pmos w=1100u l=0.5u ng=110
  mrep (vrep vrep vr_ana2 vr_ana2) sg13_lv_pmos w=112u l=0.5u ng=11
  ms_r (cas_r gate 0 0) sg13_lv_nmos w=14.5u l=0.13u ng=2
  mc_r (vrep vcas cas_r 0) sg13_lv_nmos w=14.5u l=0.13u ng=2
  cvrep (vrep 0) capacitor c=20p
  cout (drain att_in) capacitor c=20p
  rbleed (att_in 0) resistor r=20k
  rs6 (att_in n6) resistor r=820
  rs12 (att_in n12) resistor r=2700
  rs24 (att_in n24) resistor r=12000
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p01a (mid01 g0 n6 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p10a (mid10 g0b n12 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p11a (mid11 g0 n24 0) sg13_lv_nmos w=80u l=0.13u ng=16
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w=80u l=0.13u ng=16
  rout_dc (rf_out 0) resistor r=50k
ends
