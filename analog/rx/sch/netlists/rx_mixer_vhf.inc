// rx_tia_core P3.3 — FD cascode OTA + CMFB VG TIA
subckt rx_tia_core (inp inn outp outn vdd vss)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  ccm (vcm vss) capacitor c=1p
  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias (vdd nbias) resistor r=15k
  mtail (tail nbias vss vss) sg13_lv_nmos w=20u l=2.0u ng=2
  minp (xip inp tail vss) sg13_lv_nmos w=80u l=2.0u ng=8
  minn (xin inn tail vss) sg13_lv_nmos w=80u l=2.0u ng=8
  rnd1 (vdd vncas) resistor r=12k
  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mcn_p (outp vncas xip vss) sg13_lv_nmos w=80u l=2.0u ng=8
  mcn_n (outn vncas xin vss) sg13_lv_nmos w=80u l=2.0u ng=8
  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w=80u l=2.0u ng=4
  mln (outn vcmfb vdd vdd) sg13_lv_pmos w=80u l=2.0u ng=4
  rcm1 (outp vsense) resistor r=200k
  rcm2 (outn vsense) resistor r=200k
  csense (vsense vss) capacitor c=0.2p
  mct (ctail nbias vss vss) sg13_lv_nmos w=8u l=2.0u ng=1
  mep (nplus vsense ctail vss) sg13_lv_nmos w=8u l=2.0u ng=1
  men (nminus vcm ctail vss) sg13_lv_nmos w=8u l=2.0u ng=1
  mpd (nplus nplus vdd vdd) sg13_lv_pmos w=8u l=2.0u ng=1
  mpm (nminus nplus vdd vdd) sg13_lv_pmos w=8u l=2.0u ng=1
  rcmfb (nminus vcmfb) resistor r=1k
  ccmfb (vcmfb vss) capacitor c=0.5p
  rfp (outp inp) resistor r=2k
  rfn (outn inn) resistor r=2k
  cfp (outp inp) capacitor c=0.25p
  cfn (outn inn) capacitor c=0.25p
ends

// rx_mixer_vhf P3.3 — B-prime 50% Weldon + 100ohm I/Q + MOS VG TIA
subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)
  d10p (mid0 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d10n (mid0 lo0 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d20p (n0 mid0 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d20n (n0 mid0 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d30p (loc0 n0 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d30n (loc0 n0 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d11p (mid1 lo1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d11n (mid1 lo1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d21p (n1 mid1 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d21n (n1 mid1 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d31p (loc1 n1 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d31n (loc1 n1 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d12p (mid2 lo2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d12n (mid2 lo2 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d22p (n2 mid2 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d22n (n2 mid2 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d32p (loc2 n2 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d32n (loc2 n2 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d13p (mid3 lo3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d13n (mid3 lo3 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d23p (n3 mid3 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d23n (n3 mid3 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d33p (loc3 n3 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d33n (loc3 n3 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d14p (mid4 lo4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d14n (mid4 lo4 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d24p (n4 mid4 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d24n (n4 mid4 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d34p (loc4 n4 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d34n (loc4 n4 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d15p (mid5 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d15n (mid5 lo5 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d25p (n5 mid5 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d25n (n5 mid5 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d35p (loc5 n5 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d35n (loc5 n5 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d16p (mid6 lo6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d16n (mid6 lo6 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d26p (n6 mid6 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d26n (n6 mid6 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d36p (loc6 n6 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d36n (loc6 n6 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  d17p (mid7 lo7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d17n (mid7 lo7 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d27p (n7 mid7 vdd vdd) sg13_lv_pmos w=12u l=0.13u ng=2
  d27n (n7 mid7 vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  d37p (loc7 n7 vdd vdd) sg13_lv_pmos w=24u l=0.13u ng=4
  d37n (loc7 n7 vss vss) sg13_lv_nmos w=12u l=0.13u ng=4
  riso_i (rf rf_i) resistor r=100
  riso_q (rf rf_q) resistor r=100
  swi0 (rf_i loc0 bbi0 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi0 (bbi0 vss) capacitor c=1p
  swq0 (rf_q loc0 bbq0 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq0 (bbq0 vss) capacitor c=1p
  swi1 (rf_i loc1 bbi1 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi1 (bbi1 vss) capacitor c=1p
  swq1 (rf_q loc1 bbq1 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq1 (bbq1 vss) capacitor c=1p
  swi2 (rf_i loc2 bbi2 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi2 (bbi2 vss) capacitor c=1p
  swq2 (rf_q loc2 bbq2 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq2 (bbq2 vss) capacitor c=1p
  swi3 (rf_i loc3 bbi3 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi3 (bbi3 vss) capacitor c=1p
  swq3 (rf_q loc3 bbq3 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq3 (bbq3 vss) capacitor c=1p
  swi4 (rf_i loc4 bbi4 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi4 (bbi4 vss) capacitor c=1p
  swq4 (rf_q loc4 bbq4 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq4 (bbq4 vss) capacitor c=1p
  swi5 (rf_i loc5 bbi5 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi5 (bbi5 vss) capacitor c=1p
  swq5 (rf_q loc5 bbq5 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq5 (bbq5 vss) capacitor c=1p
  swi6 (rf_i loc6 bbi6 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi6 (bbi6 vss) capacitor c=1p
  swq6 (rf_q loc6 bbq6 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq6 (bbq6 vss) capacitor c=1p
  swi7 (rf_i loc7 bbi7 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi7 (bbi7 vss) capacitor c=1p
  swq7 (rf_q loc7 bbq7 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq7 (bbq7 vss) capacitor c=1p
  ri0 (bbi0 vg_i) resistor r=200
  ri1 (bbi1 vg_i) resistor r=141
  ri2 (bbi2 vg_i) resistor r=200
  ri4 (bbi4 vg_ib) resistor r=200
  ri5 (bbi5 vg_ib) resistor r=141
  ri6 (bbi6 vg_ib) resistor r=200
  rq1 (bbq1 vg_q) resistor r=200
  rq2 (bbq2 vg_q) resistor r=141
  rq3 (bbq3 vg_q) resistor r=200
  rq5 (bbq5 vg_qb) resistor r=200
  rq6 (bbq6 vg_qb) resistor r=141
  rq7 (bbq7 vg_qb) resistor r=200
  xti (vg_i vg_ib if_i if_ib vdd vss) rx_tia_core
  xtq (vg_q vg_qb if_q if_qb vdd vss) rx_tia_core
  ctia_i (if_i vss) capacitor c=0.5p
  ctia_ib (if_ib vss) capacitor c=0.5p
  ctia_q (if_q vss) capacitor c=0.5p
  ctia_qb (if_qb vss) capacitor c=0.5p
ends
