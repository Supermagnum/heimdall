// rx_tia_core P3.2c / P3.3 — VCVS VG stand-in (A=-200) [SCH]
// Transistor OTA sizing is P3.3; .sch has 2-stage long-L inverter sketch.
subckt rx_tia_core (inp out vdd vss)
  vcm (vcm vss) vsource dc=0.6
  eg (out vcm inp vcm) vcvs gain=-500
  rf (out inp) resistor r=2k
  cf (out inp) capacitor c=0.25p
ends

// rx_mixer_vhf P3.2c B′ — AND leaf load + 50% SW + Weldon BB-R + VG TIA [D29]
subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)
  na0p (nnd0 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb0p (nnd0 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na0n (nnd0 lo0 nmid0 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb0n (nmid0 lo5 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi0p (pls0 nnd0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi0n (pls0 nnd0 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d10p (mid0 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d10n (mid0 lo0 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d20p (loc0 mid0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d20n (loc0 mid0 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na1p (nnd1 lo1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb1p (nnd1 lo6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na1n (nnd1 lo1 nmid1 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb1n (nmid1 lo6 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi1p (pls1 nnd1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi1n (pls1 nnd1 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d11p (mid1 lo1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d11n (mid1 lo1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d21p (loc1 mid1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d21n (loc1 mid1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na2p (nnd2 lo2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb2p (nnd2 lo7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na2n (nnd2 lo2 nmid2 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb2n (nmid2 lo7 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi2p (pls2 nnd2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi2n (pls2 nnd2 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d12p (mid2 lo2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d12n (mid2 lo2 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d22p (loc2 mid2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d22n (loc2 mid2 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na3p (nnd3 lo3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb3p (nnd3 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na3n (nnd3 lo3 nmid3 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb3n (nmid3 lo0 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi3p (pls3 nnd3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi3n (pls3 nnd3 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d13p (mid3 lo3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d13n (mid3 lo3 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d23p (loc3 mid3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d23n (loc3 mid3 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na4p (nnd4 lo4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb4p (nnd4 lo1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na4n (nnd4 lo4 nmid4 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb4n (nmid4 lo1 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi4p (pls4 nnd4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi4n (pls4 nnd4 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d14p (mid4 lo4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d14n (mid4 lo4 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d24p (loc4 mid4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d24n (loc4 mid4 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na5p (nnd5 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb5p (nnd5 lo2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na5n (nnd5 lo5 nmid5 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb5n (nmid5 lo2 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi5p (pls5 nnd5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi5n (pls5 nnd5 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d15p (mid5 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d15n (mid5 lo5 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d25p (loc5 mid5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d25n (loc5 mid5 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na6p (nnd6 lo6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb6p (nnd6 lo3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na6n (nnd6 lo6 nmid6 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb6n (nmid6 lo3 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi6p (pls6 nnd6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi6n (pls6 nnd6 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d16p (mid6 lo6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d16n (mid6 lo6 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d26p (loc6 mid6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d26n (loc6 mid6 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  na7p (nnd7 lo7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  nb7p (nnd7 lo4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na7n (nnd7 lo7 nmid7 vss) sg13_lv_nmos w=4u l=0.13u ng=1
  nb7n (nmid7 lo4 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  pi7p (pls7 nnd7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  pi7n (pls7 nnd7 vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  d17p (mid7 lo7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d17n (mid7 lo7 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d27p (loc7 mid7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d27n (loc7 mid7 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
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
  xti (vg_i if_i vdd vss) rx_tia_core
  xtib (vg_ib if_ib vdd vss) rx_tia_core
  xtq (vg_q if_q vdd vss) rx_tia_core
  xtqb (vg_qb if_qb vdd vss) rx_tia_core
  ctia_i (if_i vss) capacitor c=0.5p
  ctia_ib (if_ib vss) capacitor c=0.5p
  ctia_q (if_q vss) capacitor c=0.5p
  ctia_qb (if_qb vss) capacitor c=0.5p
ends
