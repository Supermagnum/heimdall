// rx_lna P3.1c — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w=5u l=0.13u ng=1
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r=5k
  ms (cas gate src 0) sg13_lv_nmos w=100u l=0.13u ng=20
  mc (drain vcas cas 0) sg13_lv_nmos w=100u l=0.13u ng=20
  ls (src 0) inductor l=5.6n
  cex (gate src) capacitor c=3.3p
  cg (rf_in gate) capacitor c=20p
  mn_pb (n_pb vbias 0 0) sg13_lv_nmos w=5u l=0.13u ng=1
  mp_d (n_pb n_pb vr_ana2 vr_ana2) sg13_lv_pmos w=5u l=0.13u ng=1
  mp_l (drain n_pb vr_ana2 vr_ana2) sg13_lv_pmos w=100u l=0.13u ng=20
  rpar (vr_ana2 drain) resistor r=2.2k
  cout (drain buf_g) capacitor c=20p
  rbu (vr_ana2 buf_g) resistor r=100k
  rbd (buf_g 0) resistor r=150k
  mbuf (vr_ana2 buf_g att_in 0) sg13_lv_nmos w=40u l=0.13u ng=4
  mbuf_i (att_in vbias 0 0) sg13_lv_nmos w=18u l=0.13u ng=1
  rs6 (att_in n6) resistor r=40
  rs12 (att_in n12) resistor r=120
  rs24 (att_in n24) resistor r=680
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
  rout_dc (rf_out 0) resistor r=10k
ends
