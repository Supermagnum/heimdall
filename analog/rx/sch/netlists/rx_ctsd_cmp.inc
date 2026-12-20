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

