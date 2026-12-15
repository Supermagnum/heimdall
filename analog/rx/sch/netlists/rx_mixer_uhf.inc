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

// rx_mixer_uhf P3.3 — 4-phase 25% IQ into MOS VG TIA
subckt rx_mixer_uhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3)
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
  xti (vg_i vg_ib if_i if_ib vdd vss) rx_tia_core
  xtq (vg_q vg_qb if_q if_qb vdd vss) rx_tia_core
  ctia_i (if_i vss) capacitor c=0.5p
  ctia_ib (if_ib vss) capacitor c=0.5p
  ctia_q (if_q vss) capacitor c=0.5p
  ctia_qb (if_qb vss) capacitor c=0.5p
ends
