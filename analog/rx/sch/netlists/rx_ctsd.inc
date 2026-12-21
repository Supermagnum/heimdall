subckt sg13g2_dfrbp_1 (Q Q_N CLK D RESET_B VDD VSS)
  XN11 (net12 net2 VSS VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN10 (net5 clkneg net12 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN12 (net2 net5 net11 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN13 (net11 RESET_B VSS VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN14 (Q_N net5 VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN0 (Db D net10 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN1 (net10 RESET_B VSS VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN4 (Db clkneg net6 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN5 (net6 clkpos net9 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN6 (net9 net4 net8 VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN7 (net8 RESET_B VSS VSS) sg13_lv_nmos w=420.00n l=130.00n ng=1
  XN8 (net4 net6 VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN2 (clkneg CLK VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN9 (net4 clkpos net5 VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN3 (clkpos clkneg VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN16 (Q net1 VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XN15 (net1 net5 VSS VSS) sg13_lv_nmos w=740.00n l=130.00n ng=1
  XP11 (net5 clkpos net3 VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP12 (net2 net5 VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP13 (net2 RESET_B VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP14 (Q_N net5 VDD VDD) sg13_lv_pmos w=1.12u l=130.00n ng=1
  XP4 (Db clkpos net6 VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP0 (Db RESET_B VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP1 (Db D VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP5 (net7 net4 VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP6 (net6 clkneg net7 VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP7 (net6 RESET_B VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP2 (clkneg CLK VDD VDD) sg13_lv_pmos w=1.12u l=130.00n ng=1
  XP3 (clkpos clkneg VDD VDD) sg13_lv_pmos w=1.12u l=130.00n ng=1
  XP8 (net4 net6 VDD VDD) sg13_lv_pmos w=1.000u l=130.00n ng=1
  XP9 (net4 clkneg net5 VDD) sg13_lv_pmos w=1.000u l=130.00n ng=1
  XP16 (Q net1 VDD VDD) sg13_lv_pmos w=1.12u l=130.00n ng=1
  XP10 (net3 net2 VDD VDD) sg13_lv_pmos w=420.00n l=130.00n ng=1
  XP15 (net1 net5 VDD VDD) sg13_lv_pmos w=1.12u l=130.00n ng=1
ends

// rx_ctsd_ota — FD cascode (ng_t/in/ld=8/16/4 Rbias=8k)
subckt rx_ctsd_ota (inp inn outp outn vdd vss)
  rcmh (vdd vcm) resistor r=20k
  rcml (vcm vss) resistor r=20k
  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias (vdd nbias) resistor r=8k
  mtail (tail nbias vss vss) sg13_lv_nmos w=20u l=1.0u ng=8
  minp (xip inn tail vss) sg13_lv_nmos w=60u l=1.0u ng=16
  minn (xin inp tail vss) sg13_lv_nmos w=60u l=1.0u ng=16
  rnd1 (vdd vncas) resistor r=10k
  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1
  mcn_p (outp vncas xip vss) sg13_lv_nmos w=60u l=1.0u ng=16
  mcn_n (outn vncas xin vss) sg13_lv_nmos w=60u l=1.0u ng=16
  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=4
  mln (outn vcmfb vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=4
  rcm1 (outp vsense) resistor r=20k
  rcm2 (outn vsense) resistor r=20k
  mct (ctail nbias vss vss) sg13_lv_nmos w=8u l=1.0u ng=2
  mep (nplus vsense ctail vss) sg13_lv_nmos w=8u l=1.0u ng=2
  men (nminus vcm ctail vss) sg13_lv_nmos w=8u l=1.0u ng=2
  mpd (nplus nplus vdd vdd) sg13_lv_pmos w=8u l=1.0u ng=2
  mpm (nminus nplus vdd vdd) sg13_lv_pmos w=8u l=1.0u ng=2
  rcmfb (nminus vcmfb) resistor r=1k
  ccmfb (vcmfb vss) capacitor c=0.2p
ends

subckt sg13g2_buf_16 (X A VDD VSS)
  XN0 (net1 A VSS VSS) sg13_lv_nmos w=4.44u l=130.00n ng=6
  XN1 (X net1 VSS VSS) sg13_lv_nmos w=11.84u l=130.00n ng=16
  XP1 (X net1 VDD VDD) sg13_lv_pmos w=17.92u l=130.00n ng=16
  XP0 (net1 A VDD VDD) sg13_lv_pmos w=6.72u l=130.00n ng=6
ends

// rx_ctsd_cmp — PMOS preamp + sg13g2_dfrbp_1 + sg13g2_buf_16
subckt rx_ctsd_cmp (inp inn out outb clk vdd vss)
  mbi (pbias pbias vdd vdd) sg13_lv_pmos w=2u l=1.0u ng=1
  rbi (pbias vss) resistor r=40k
  mtail (tail pbias vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=2
  mip (dp inp tail vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  mim (dm inn tail vdd) sg13_lv_pmos w=4u l=0.13u ng=2
  mln (dp dp vss vss) sg13_lv_nmos w=2u l=0.5u ng=1
  mlm (dm dp vss vss) sg13_lv_nmos w=2u l=0.5u ng=1
  inv1p (mid dm vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv1n (mid dm vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  inv2p (d mid vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv2n (d mid vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  xdff (dq dqb clk d vdd vdd vss) sg13g2_dfrbp_1
  xbuf (out dq vdd vss) sg13g2_buf_16
  xbufb (outb dqb vdd vss) sg13g2_buf_16
ends

// rx_ctsd — CIFB-3 + NRZ DAC + ELD (P3.8b)
// fs=3.600e+07 Ci=14.47p a=0.04/0.15/0.4 c=0.15/0.4 k_eld=0.14 R1/R2/R3=48k/12.8k/4.8k cmp=dff
subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r=48k
  rin_n (ainn n1n) resistor r=48k
  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota
  c1p (x1p n1n) capacitor c=14.47p
  c1n (x1n n1p) capacitor c=14.47p
  r2p (x1p n2p) resistor r=12.8k
  r2n (x1n n2n) resistor r=12.8k
  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota
  c2p (x2p n2n) capacitor c=14.47p
  c2n (x2n n2p) capacitor c=14.47p
  r3p (x2p n3p) resistor r=4.8k
  r3n (x2n n3n) resistor r=4.8k
  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota
  c3p (x3p n3n) capacitor c=14.47p
  c3n (x3n n3p) capacitor c=14.47p
  xcmp (x3p x3n bit bitb clk vdd vss) rx_ctsd_cmp
  rdac_p (tap_p n1p) resistor r=48k
  rdac_n (tap_n n1n) resistor r=48k
  rmid_p (vrefp vmid) resistor r=10k
  rmid_n (vrefn vmid) resistor r=10k
  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4
  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
  rfb2_p (tap_p n2p) resistor r=85.33k
  rfb2_n (tap_n n2n) resistor r=85.33k
  rfb3_p (tap_p n3p) resistor r=12k
  rfb3_n (tap_n n3n) resistor r=12k
  reld_p (tap_p n3p) resistor r=13.71k
  reld_n (tap_n n3n) resistor r=13.71k
ends

