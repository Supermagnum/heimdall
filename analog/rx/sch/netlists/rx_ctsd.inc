// rx_ctsd_ota — FD cascode integrator amp (P3.5)
subckt rx_ctsd_ota (inp inn outp outn vdd vss)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias (vdd nbias) resistor r=20k
  mtail (tail nbias vss vss) sg13_lv_nmos w=20u l=1.0u ng=2
  minp (xip inp tail vss) sg13_lv_nmos w=40u l=1.0u ng=4
  minn (xin inn tail vss) sg13_lv_nmos w=40u l=1.0u ng=4
  rnd1 (vdd vncas) resistor r=10k
  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mcn_p (outp vncas xip vss) sg13_lv_nmos w=40u l=1.0u ng=4
  mcn_n (outn vncas xin vss) sg13_lv_nmos w=40u l=1.0u ng=4
  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=4
  mln (outn vcmfb vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=4
  rcm1 (outp vsense) resistor r=100k
  rcm2 (outn vsense) resistor r=100k
  mct (ctail nbias vss vss) sg13_lv_nmos w=8u l=1.0u ng=1
  mep (nplus vsense ctail vss) sg13_lv_nmos w=8u l=1.0u ng=1
  men (nminus vcm ctail vss) sg13_lv_nmos w=8u l=1.0u ng=1
  mpd (nplus nplus vdd vdd) sg13_lv_pmos w=8u l=1.0u ng=1
  mpm (nminus nplus vdd vdd) sg13_lv_pmos w=8u l=1.0u ng=1
  rcmfb (nminus vcmfb) resistor r=1k
  ccmfb (vcmfb vss) capacitor c=0.5p
ends

// rx_ctsd — one channel CT Σ-Δ CIFB-3 + RZ DAC (P3.5 sized)
// fs=3.600e+07 Ci=2p R1/R2/R3=347.2k/92.59k/34.72k Rdac=347.2k
subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r=347.2k
  rin_n (ainn n1n) resistor r=347.2k
  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota
  c1p (x1p n1n) capacitor c=2p
  c1n (x1n n1p) capacitor c=2p
  r2p (x1p n2p) resistor r=92.59k
  r2n (x1n n2n) resistor r=92.59k
  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota
  c2p (x2p n2n) capacitor c=2p
  c2n (x2n n2p) capacitor c=2p
  r3p (x2p n3p) resistor r=34.72k
  r3n (x2n n3n) resistor r=34.72k
  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota
  c3p (x3p n3n) capacitor c=2p
  c3n (x3n n3p) capacitor c=2p
  mctail (ctail nbias_c vss vss) sg13_lv_nmos w=8u l=0.13u ng=2
  mcref (nbias_c nbias_c vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rcbias (vdd nbias_c) resistor r=30k
  mcinp (cp x3p ctail vss) sg13_lv_nmos w=8u l=0.13u ng=2
  mcinn (cn x3n ctail vss) sg13_lv_nmos w=8u l=0.13u ng=2
  rclp (cp vdd) resistor r=10k
  rcln (cn vdd) resistor r=10k
  inv1p (midb cp vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  inv1n (midb cp vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  inv2p (bit midb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  inv2n (bit midb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  inv3p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  inv3n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  rdac_p (tap_p n1p) resistor r=347.2k
  rdac_n (tap_n n1n) resistor r=347.2k
  rmid_p (vrefp vmid) resistor r=10k
  rmid_n (vrefn vmid) resistor r=10k
  mbp (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4
  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4
ends

