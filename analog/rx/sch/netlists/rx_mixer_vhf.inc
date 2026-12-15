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

// rx_mixer_vhf P3.3f — B-prime 50% Weldon, no LO driver, MOS VG TIA
subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)
  riso_i (rf rf_i) resistor r=100
  riso_q (rf rf_q) resistor r=100
  swi0 (rf_i lo0 bbi0 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi0 (bbi0 vss) capacitor c=1p
  swq0 (rf_q lo0 bbq0 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq0 (bbq0 vss) capacitor c=1p
  swi1 (rf_i lo1 bbi1 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi1 (bbi1 vss) capacitor c=1p
  swq1 (rf_q lo1 bbq1 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq1 (bbq1 vss) capacitor c=1p
  swi2 (rf_i lo2 bbi2 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi2 (bbi2 vss) capacitor c=1p
  swq2 (rf_q lo2 bbq2 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq2 (bbq2 vss) capacitor c=1p
  swi3 (rf_i lo3 bbi3 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi3 (bbi3 vss) capacitor c=1p
  swq3 (rf_q lo3 bbq3 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq3 (bbq3 vss) capacitor c=1p
  swi4 (rf_i lo4 bbi4 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi4 (bbi4 vss) capacitor c=1p
  swq4 (rf_q lo4 bbq4 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq4 (bbq4 vss) capacitor c=1p
  swi5 (rf_i lo5 bbi5 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi5 (bbi5 vss) capacitor c=1p
  swq5 (rf_q lo5 bbq5 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq5 (bbq5 vss) capacitor c=1p
  swi6 (rf_i lo6 bbi6 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi6 (bbi6 vss) capacitor c=1p
  swq6 (rf_q lo6 bbq6 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbq6 (bbq6 vss) capacitor c=1p
  swi7 (rf_i lo7 bbi7 vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbbi7 (bbi7 vss) capacitor c=1p
  swq7 (rf_q lo7 bbq7 vss) sg13_lv_nmos w=40u l=0.13u ng=8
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
