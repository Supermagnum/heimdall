// rx_ctsd_ota — FD cascode for CT integrator
subckt rx_ctsd_ota (inp inn outp outn vdd vss)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias (vdd nbias) resistor r=30k
  mtail (tail nbias vss vss) sg13_lv_nmos w=10u l=2.0u ng=1
  minp (xip inp tail vss) sg13_lv_nmos w=40u l=2.0u ng=4
  minn (xin inn tail vss) sg13_lv_nmos w=40u l=2.0u ng=4
  rnd1 (vdd vncas) resistor r=12k
  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mcn_p (outp vncas xip vss) sg13_lv_nmos w=40u l=2.0u ng=4
  mcn_n (outn vncas xin vss) sg13_lv_nmos w=40u l=2.0u ng=4
  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w=40u l=2.0u ng=2
  mln (outn vcmfb vdd vdd) sg13_lv_pmos w=40u l=2.0u ng=2
  rcm1 (outp vsense) resistor r=200k
  rcm2 (outn vsense) resistor r=200k
  mct (ctail nbias vss vss) sg13_lv_nmos w=4u l=2.0u ng=1
  mep (nplus vsense ctail vss) sg13_lv_nmos w=4u l=2.0u ng=1
  men (nminus vcm ctail vss) sg13_lv_nmos w=4u l=2.0u ng=1
  mpd (nplus nplus vdd vdd) sg13_lv_pmos w=4u l=2.0u ng=1
  mpm (nminus nplus vdd vdd) sg13_lv_pmos w=4u l=2.0u ng=1
  rcmfb (nminus vcmfb) resistor r=1k
  ccmfb (vcmfb vss) capacitor c=0.5p
ends

// rx_ctsd_iq — one channel CT Σ-Δ CIFB-3 (leaf start)
// Ports: ainp/ainn analog in; clk / clkb for RZ; bit / bitb 1-bit out;
// vrefp/vrefn DAC refs. Quantizer = clocked comparator (placeholder).
subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  x1 (ainp ainn x1p x1n vdd vss) rx_ctsd_ota
  c1p (x1p ainn) capacitor c=2p
  c1n (x1n ainp) capacitor c=2p
  x2 (x1p x1n x2p x2n vdd vss) rx_ctsd_ota
  c2p (x2p x1n) capacitor c=2p
  c2n (x2n x1p) capacitor c=2p
  x3 (x2p x2n x3p x3n vdd vss) rx_ctsd_ota
  c3p (x3p x2n) capacitor c=2p
  c3n (x3n x2p) capacitor c=2p
  mqp (bit clk x3p vss) sg13_lv_nmos w=4u l=0.13u ng=1
  mqn (bitb clk x3n vss) sg13_lv_nmos w=4u l=0.13u ng=1
  mqp2 (bit bitb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mqn2 (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mqpn (bit bitb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  mqnn (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  rdac_p (vrefp mid_dp) resistor r=10k
  rdac_n (vrefn mid_dn) resistor r=10k
  srz_p (mid_dp clkb ainp vss) sg13_lv_nmos w=8u l=0.13u ng=2
  srz_n (mid_dn clkb ainn vss) sg13_lv_nmos w=8u l=0.13u ng=2
  sbit_p (mid_dp bit ainp vss) sg13_lv_nmos w=8u l=0.13u ng=2
  sbit_n (mid_dn bitb ainn vss) sg13_lv_nmos w=8u l=0.13u ng=2
ends

