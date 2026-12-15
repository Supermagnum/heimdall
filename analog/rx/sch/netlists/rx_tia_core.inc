// rx_tia_core P3.4 — FD cascode OTA + CMFB VG TIA (flat, mixer-compatible)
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

