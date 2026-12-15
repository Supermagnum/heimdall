// rx_ota_tia
subckt rx_ota_tia (inp inn outp outn vdd vss)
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
ends

// rx_tia_core P3.4 — FD cascode VG TIA (Rf 2k)
subckt rx_tia_core (inp inn outp outn vdd vss)
  xota (inp inn outp outn vdd vss) rx_ota_tia
  rfp (outp inp) resistor r=2k
  rfn (outn inn) resistor r=2k
  cfp (outp inp) capacitor c=0.25p
  cfn (outn inn) capacitor c=0.25p
ends

// rx_pga_bb — resistive divider PGA into AAF
subckt rx_pga_bb (inp inn outp outn vdd vss g0 g1)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  inv0p (g0b g0 vdd vdd) sg13_lv_pmos w=1u l=0.13u ng=1
  inv0n (g0b g0 vss vss) sg13_lv_nmos w=0.5u l=0.13u ng=1
  inv1p (g1b g1 vdd vdd) sg13_lv_pmos w=1u l=0.13u ng=1
  inv1n (g1b g1 vss vss) sg13_lv_nmos w=0.5u l=0.13u ng=1
  rshp (outp vcm) resistor r=2k
  rshn (outn vcm) resistor r=2k
  t00a (m00 g0b inp vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t00b (outp g1b m00 vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t00c (m00n g0b inn vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t00d (outn g1b m00n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  r6p (inp x6p) resistor r=1.2k
  r6n (inn x6n) resistor r=1.2k
  t01a (m01 g0 x6p vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t01b (outp g1b m01 vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t01c (m01n g0 x6n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t01d (outn g1b m01n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  r12p (inp x12p) resistor r=3.6k
  r12n (inn x12n) resistor r=3.6k
  t10a (m10 g0b x12p vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t10b (outp g1 m10 vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t10c (m10n g0b x12n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t10d (outn g1 m10n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  r24p (inp x24p) resistor r=14k
  r24n (inn x24n) resistor r=14k
  t11a (m11 g0 x24p vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t11b (outp g1 m11 vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t11c (m11n g0 x24n vss) sg13_lv_nmos w=10u l=0.13u ng=2
  t11d (outn g1 m11n vss) sg13_lv_nmos w=10u l=0.13u ng=2
ends

// rx_ota_aaf
subckt rx_ota_aaf (inp inn outp outn vdd vss)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  ccm (vcm vss) capacitor c=1p
  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias (vdd nbias) resistor r=40k
  mtail (tail nbias vss vss) sg13_lv_nmos w=6u l=2.0u ng=1
  minp (xip inp tail vss) sg13_lv_nmos w=20u l=2.0u ng=2
  minn (xin inn tail vss) sg13_lv_nmos w=20u l=2.0u ng=2
  rnd1 (vdd vncas) resistor r=12k
  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mcn_p (outp vncas xip vss) sg13_lv_nmos w=20u l=2.0u ng=2
  mcn_n (outn vncas xin vss) sg13_lv_nmos w=20u l=2.0u ng=2
  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w=20u l=2.0u ng=1
  mln (outn vcmfb vdd vdd) sg13_lv_pmos w=20u l=2.0u ng=1
  rcm1 (outp vsense) resistor r=200k
  rcm2 (outn vsense) resistor r=200k
  csense (vsense vss) capacitor c=0.2p
  mct (ctail nbias vss vss) sg13_lv_nmos w=4u l=2.0u ng=1
  mep (nplus vsense ctail vss) sg13_lv_nmos w=4u l=2.0u ng=1
  men (nminus vcm ctail vss) sg13_lv_nmos w=4u l=2.0u ng=1
  mpd (nplus nplus vdd vdd) sg13_lv_pmos w=4u l=2.0u ng=1
  mpm (nminus nplus vdd vdd) sg13_lv_pmos w=4u l=2.0u ng=1
  rcmfb (nminus vcmfb) resistor r=1k
  ccmfb (vcmfb vss) capacitor c=0.5p
ends

// rx_aaf3 — 3× real-pole OTA-RC (fc≈1.5 MHz) AAF
subckt rx_aaf3 (inp inn outp outn vdd vss)
  x1 (inp inn n1p n1n vdd vss) rx_ota_aaf
  rf1p (n1p inp) resistor r=200k
  rf1n (n1n inn) resistor r=200k
  c1p (n1p inp) capacitor c=1p
  c1n (n1n inn) capacitor c=1p
  x2 (n1p n1n n2p n2n vdd vss) rx_ota_aaf
  rf2p (n2p n1p) resistor r=200k
  rf2n (n2n n1n) resistor r=200k
  c2p (n2p n1p) capacitor c=1p
  c2n (n2n n1n) capacitor c=1p
  x3 (n2p n2n outp outn vdd vss) rx_ota_aaf
  rf3p (outp n2p) resistor r=200k
  rf3n (outn n2n) resistor r=200k
  c3p (outp n2p) capacitor c=1p
  c3n (outn n2n) capacitor c=1p
ends

// rx_tia_aaf — TIA + PGA + AAF3 (one BB path, differential)
subckt rx_tia_aaf (inp inn outp outn vdd vss g0 g1)
  xtia (inp inn tp tn vdd vss) rx_tia_core
  xpga (tp tn ap an vdd vss g0 g1) rx_pga_bb
  xaaf (ap an outp outn vdd vss) rx_aaf3
ends

