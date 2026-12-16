
// rx_ctsd_cmp P3.7b — StrongARM + NAND-SR
subckt rx_ctsd_cmp (inp inn out outb clk vdd vss)
  mtail (tail clk vss vss) sg13_lv_nmos w=6u l=0.13u ng=2
  minp (di inp tail vss) sg13_lv_nmos w=12u l=0.13u ng=4
  minn (dib inn tail vss) sg13_lv_nmos w=12u l=0.13u ng=4
  // Regenerative latch on lat/latb
  mln1 (latb latb di vss) sg13_lv_nmos w=4u l=0.13u ng=2
  mln2 (lat lat dib vss) sg13_lv_nmos w=4u l=0.13u ng=2
  mlp1 (latb lat vdd vdd) sg13_lv_pmos w=6u l=0.13u ng=2
  mlp2 (lat latb vdd vdd) sg13_lv_pmos w=6u l=0.13u ng=2
  mpc1 (di clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mpc2 (dib clk vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  mpc3 (lat clk vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1
  mpc4 (latb clk vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1
  // Capture: inverters sense lat during evaluate (lat low → s high)
  inv1 (s latb vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv2 (s latb vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  inv3 (r lat vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv4 (r lat vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  // NAND SR → Q
  n1p (q r vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  n1n1 (q r m1 vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n1n2 (m1 qb vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n2p (qb s vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  n2n1 (qb s m2 vss) sg13_lv_nmos w=1u l=0.13u ng=1
  n2n2 (m2 q vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  b1 (out q vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  b2 (out q vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  b3 (outb qb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  b4 (outb qb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
ends
