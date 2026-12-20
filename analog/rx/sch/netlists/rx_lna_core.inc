// rx_lna P3.9j — keep in sync with build_lna.py
// PMOS load, stack replica, drain DC servo (P3.9j)
subckt rx_lna (rf_in rf_out vr_ana2 iref vcas g0 g1)
  mref (vbias vbias 0 0) sg13_lv_nmos w=7.5u l=0.13u ng=1 ad=2.55p as=2.55p pd=15.7u ps=15.7u
  r_iref_tie (iref vbias) resistor r=1
  rbias (vbias gate) resistor r=5k
  ms (cas gate src 0) sg13_lv_nmos w=150u l=0.13u ng=30 ad=29.70p as=29.70p pd=169.9u ps=169.9u
  mc (drain vcas cas 0) sg13_lv_nmos w=150u l=0.13u ng=30 ad=29.70p as=29.70p pd=169.9u ps=169.9u
  ls (src 0) inductor l=8.2n
  cex (gate src) capacitor c=3.3p
  cg (rf_in gate) capacitor c=20p
  mload (drain vgld vr_ana2 vr_ana2) sg13_lv_pmos w=1100u l=0.5u ng=110 ad=212p as=212p pd=1162.4u ps=1162.4u
  mrep (vrep vrep vr_ana2 vr_ana2) sg13_lv_pmos w=112u l=0.5u ng=11 ad=22.48p as=22.48p pd=125.6u ps=125.6u
  ms_r (cas_r gate 0 0) sg13_lv_nmos w=14.5u l=0.13u ng=2 ad=3.84p as=3.84p pd=22.8u ps=22.8u
  mc_r (vrep vcas cas_r 0) sg13_lv_nmos w=14.5u l=0.13u ng=2 ad=3.84p as=3.84p pd=22.8u ps=22.8u
  cvrep (vrep 0) capacitor c=20p
  rsns (drain vsns) resistor r=2Meg
  csns (vsns 0) capacitor c=10p
  rref1 (vr_ana2 vref) resistor r=175k
  rref2 (vref 0) resistor r=425k
  cgate (vgld 0) capacitor c=20p
  rtrim (vrep vgld) resistor r=100k
  mt_srv (tail_s vbias 0 0) sg13_lv_nmos w=0.5u l=4u ng=1
  mn_sns (n_sns vref tail_s 0) sg13_lv_nmos w=4u l=1u ng=1
  mn_ref (n_ref vsns tail_s 0) sg13_lv_nmos w=4u l=1u ng=1
  mp_sns (n_sns n_ref vr_ana2 vr_ana2) sg13_lv_pmos w=4u l=1u ng=1
  mp_ref (n_ref n_ref vr_ana2 vr_ana2) sg13_lv_pmos w=4u l=1u ng=1
  rgdrv (n_sns vgld) resistor r=20k
  cout (drain att_in) capacitor c=20p
  rbleed (att_in 0) resistor r=20k
  rs6 (att_in n6) resistor r=820
  rs12 (att_in n12) resistor r=2700
  rs24 (att_in n24) resistor r=12000
  inv0p (g0b g0 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1 ad=0.34p as=0.34p pd=2.7u ps=2.7u
  inv0n (g0b g0 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1 ad=0.17p as=0.17p pd=1.7u ps=1.7u
  inv1p (g1b g1 vr_ana2 vr_ana2) sg13_lv_pmos w=1u l=0.13u ng=1 ad=0.34p as=0.34p pd=2.7u ps=2.7u
  inv1n (g1b g1 0 0) sg13_lv_nmos w=0.5u l=0.13u ng=1 ad=0.17p as=0.17p pd=1.7u ps=1.7u
  p00a (mid00 g0b att_in 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p00b (rf_out g1b mid00 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p01a (mid01 g0 n6 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p01b (rf_out g1b mid01 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p10a (mid10 g0b n12 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p10b (rf_out g1 mid10 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p11a (mid11 g0 n24 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  p11b (rf_out g1 mid11 0) sg13_lv_nmos w=80u l=0.13u ng=16 ad=15.84p as=15.84p pd=90.6u ps=90.6u
  rout_dc (rf_out 0) resistor r=50k
ends
