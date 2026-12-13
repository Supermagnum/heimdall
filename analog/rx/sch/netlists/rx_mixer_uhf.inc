// rx_tia_core P3.2c / P3.3 — VCVS VG stand-in (A=-200) [SCH]
// Transistor OTA sizing is P3.3; .sch has 2-stage long-L inverter sketch.
subckt rx_tia_core (inp out vdd vss)
  vcm (vcm vss) vsource dc=0.6
  eg (out vcm inp vcm) vcvs gain=-500
  rf (out inp) resistor r=2k
  cf (out inp) capacitor c=0.25p
ends

// rx_mixer_uhf P3.2 — 4-phase 25% passive IQ differential
subckt rx_mixer_uhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3)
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
  s0 (rf loc0 mix_ip vss) sg13_lv_nmos w=40u l=0.13u ng=8
  s2 (rf loc2 mix_in vss) sg13_lv_nmos w=40u l=0.13u ng=8
  s1 (rf loc1 mix_qp vss) sg13_lv_nmos w=40u l=0.13u ng=8
  s3 (rf loc3 mix_qn vss) sg13_lv_nmos w=40u l=0.13u ng=8
  cbb_ip (mix_ip vss) capacitor c=1p
  cbb_in (mix_in vss) capacitor c=1p
  cbb_qp (mix_qp vss) capacitor c=1p
  cbb_qn (mix_qn vss) capacitor c=1p
  cif_ip (mix_ip vg_i) capacitor c=5p
  cif_in (mix_in vg_ib) capacitor c=5p
  cif_qp (mix_qp vg_q) capacitor c=5p
  cif_qn (mix_qn vg_qb) capacitor c=5p
  xti (vg_i if_i vdd vss) rx_tia_core
  xtib (vg_ib if_ib vdd vss) rx_tia_core
  xtq (vg_q if_q vdd vss) rx_tia_core
  xtqb (vg_qb if_qb vdd vss) rx_tia_core
  ctia_i (if_i vss) capacitor c=0.5p
  ctia_ib (if_ib vss) capacitor c=0.5p
  ctia_q (if_q vss) capacitor c=0.5p
  ctia_qb (if_qb vss) capacitor c=0.5p
ends
