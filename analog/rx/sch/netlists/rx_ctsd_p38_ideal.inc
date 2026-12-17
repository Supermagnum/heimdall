
// p38 ideal CT CIFB-3 dac_inv=1
subckt rx_ctsd_ideal (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r=48000
  rin_n (ainn n1n) resistor r=48000
  e1p (x1p mid1 n1p n1n) vcvs gain=1e5
  e1n (x1n mid1 n1n n1p) vcvs gain=1e5
  r1cm (mid1 0) resistor r=1k
  c1p (x1p n1n) capacitor c=14.47p
  c1n (x1n n1p) capacitor c=14.47p
  r1lp (x1p mid1) resistor r=10meg
  r1ln (x1n mid1) resistor r=10meg
  r2p (x1p n2p) resistor r=12800
  r2n (x1n n2n) resistor r=12800
  e2p (x2p mid2 n2p n2n) vcvs gain=1e5
  e2n (x2n mid2 n2n n2p) vcvs gain=1e5
  r2cm (mid2 0) resistor r=1k
  c2p (x2p n2n) capacitor c=14.47p
  c2n (x2n n2p) capacitor c=14.47p
  r2lp (x2p mid2) resistor r=10meg
  r2ln (x2n mid2) resistor r=10meg
  r3p (x2p n3p) resistor r=4800
  r3n (x2n n3n) resistor r=4800
  e3p (x3p mid3 n3p n3n) vcvs gain=1e5
  e3n (x3n mid3 n3n n3p) vcvs gain=1e5
  r3cm (mid3 0) resistor r=1k
  c3p (x3p n3n) capacitor c=14.47p
  c3n (x3n n3p) capacitor c=14.47p
  r3lp (x3p mid3) resistor r=10meg
  r3ln (x3n mid3) resistor r=10meg
  ecmp (cmp_raw 0 x3p x3n) vcvs gain=1e4
  rclip_p (cmp_raw vdd) resistor r=10k
  rclip_n (cmp_raw vss) resistor r=10k
  inv1_p (bit_n cmp_raw vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  inv1_n (bit_n cmp_raw vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  inv2_p (bit bit_n vdd vdd) sg13_lv_pmos w=8u l=0.13u ng=1
  inv2_n (bit bit_n vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  invb_p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  invb_n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  rdac_p (tap_p n1p) resistor r=48000
  rdac_n (tap_n n1n) resistor r=48000
  mbn (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_p bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_n bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
ends
