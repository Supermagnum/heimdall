// rx_mixer_vhf P3.2 — 8-phase HR passive [D29]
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
  iu0 (rf loc0 mix_ip vss) sg13_lv_nmos w=20u l=0.13u ng=4
  ih1 (rf loc1 mix_ip vss) sg13_lv_nmos w=14u l=0.13u ng=4
  ih7 (rf loc7 mix_ip vss) sg13_lv_nmos w=14u l=0.13u ng=4
  iu4 (rf loc4 mix_in vss) sg13_lv_nmos w=20u l=0.13u ng=4
  ih3 (rf loc3 mix_in vss) sg13_lv_nmos w=14u l=0.13u ng=4
  ih5 (rf loc5 mix_in vss) sg13_lv_nmos w=14u l=0.13u ng=4
  qu2 (rf loc2 mix_qp vss) sg13_lv_nmos w=20u l=0.13u ng=4
  qh1 (rf loc1 mix_qp vss) sg13_lv_nmos w=14u l=0.13u ng=4
  qh3 (rf loc3 mix_qp vss) sg13_lv_nmos w=14u l=0.13u ng=4
  qu6 (rf loc6 mix_qn vss) sg13_lv_nmos w=20u l=0.13u ng=4
  qh5 (rf loc5 mix_qn vss) sg13_lv_nmos w=14u l=0.13u ng=4
  qh7 (rf loc7 mix_qn vss) sg13_lv_nmos w=14u l=0.13u ng=4
  cbb_ip (mix_ip vss) capacitor c=2p
  cbb_in (mix_in vss) capacitor c=2p
  cbb_qp (mix_qp vss) capacitor c=2p
  cbb_qn (mix_qn vss) capacitor c=2p
  cif_ip (mix_ip if_i) capacitor c=5p
  cif_in (mix_in if_ib) capacitor c=5p
  cif_qp (mix_qp if_q) capacitor c=5p
  cif_qn (mix_qn if_qb) capacitor c=5p
  rtia_i (if_i vss) resistor r=2k
  rtia_ib (if_ib vss) resistor r=2k
  rtia_q (if_q vss) resistor r=2k
  rtia_qb (if_qb vss) resistor r=2k
  ctia_i (if_i vss) capacitor c=0.5p
  ctia_ib (if_ib vss) capacitor c=0.5p
  ctia_q (if_q vss) capacitor c=0.5p
  ctia_qb (if_qb vss) capacitor c=0.5p
ends
