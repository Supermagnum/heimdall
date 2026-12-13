// rx_mixer_vhf P3.2b — 50% LO three-path BB R 1:sqrt2:1 [D29]
subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)
  d10p (mid0 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d10n (mid0 lo0 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d20p (loc0 mid0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d20n (loc0 mid0 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d11p (mid1 lo1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d11n (mid1 lo1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d21p (loc1 mid1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d21n (loc1 mid1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d12p (mid2 lo2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d12n (mid2 lo2 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d22p (loc2 mid2 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d22n (loc2 mid2 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d13p (mid3 lo3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d13n (mid3 lo3 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d23p (loc3 mid3 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d23n (loc3 mid3 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d14p (mid4 lo4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d14n (mid4 lo4 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d24p (loc4 mid4 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d24n (loc4 mid4 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d15p (mid5 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d15n (mid5 lo5 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d25p (loc5 mid5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d25n (loc5 mid5 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d16p (mid6 lo6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d16n (mid6 lo6 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d26p (loc6 mid6 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d26n (loc6 mid6 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  d17p (mid7 lo7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  d17n (mid7 lo7 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  d27p (loc7 mid7 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  d27n (loc7 mid7 vss vss) sg13_lv_nmos w=2u l=0.13u ng=2
  i0p (rf loc0 bb_i0p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  i0n (rf loc4 bb_i0n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  i45p (rf loc1 bb_i45p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  i45n (rf loc5 bb_i45n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  i90p (rf loc2 bb_i90p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  i90n (rf loc6 bb_i90n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q0p (rf loc2 bb_q0p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q0n (rf loc6 bb_q0n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q45p (rf loc3 bb_q45p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q45n (rf loc7 bb_q45n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q90p (rf loc4 bb_q90p vss) sg13_lv_nmos w=20u l=0.13u ng=4
  q90n (rf loc0 bb_q90n vss) sg13_lv_nmos w=20u l=0.13u ng=4
  c_i0p (bb_i0p vss) capacitor c=5p
  c_i0n (bb_i0n vss) capacitor c=5p
  c_i45p (bb_i45p vss) capacitor c=5p
  c_i45n (bb_i45n vss) capacitor c=5p
  c_i90p (bb_i90p vss) capacitor c=5p
  c_i90n (bb_i90n vss) capacitor c=5p
  c_q0p (bb_q0p vss) capacitor c=5p
  c_q0n (bb_q0n vss) capacitor c=5p
  c_q45p (bb_q45p vss) capacitor c=5p
  c_q45n (bb_q45n vss) capacitor c=5p
  c_q90p (bb_q90p vss) capacitor c=5p
  c_q90n (bb_q90n vss) capacitor c=5p
  r_i0p (bb_i0p if_i) resistor r=500
  r_i0n (bb_i0n if_ib) resistor r=500
  r_i45p (bb_i45p if_i) resistor r=354
  r_i45n (bb_i45n if_ib) resistor r=354
  r_i90p (bb_i90p if_i) resistor r=500
  r_i90n (bb_i90n if_ib) resistor r=500
  r_q0p (bb_q0p if_q) resistor r=500
  r_q0n (bb_q0n if_qb) resistor r=500
  r_q45p (bb_q45p if_q) resistor r=354
  r_q45n (bb_q45n if_qb) resistor r=354
  r_q90p (bb_q90p if_q) resistor r=500
  r_q90n (bb_q90n if_qb) resistor r=500
  rtia_i (if_i vss) resistor r=2k
  rtia_ib (if_ib vss) resistor r=2k
  rtia_q (if_q vss) resistor r=2k
  rtia_qb (if_qb vss) resistor r=2k
  ctia_i (if_i vss) capacitor c=1p
  ctia_ib (if_ib vss) capacitor c=1p
  ctia_q (if_q vss) capacitor c=1p
  ctia_qb (if_qb vss) capacitor c=1p
ends
