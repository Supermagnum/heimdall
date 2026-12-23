v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.2"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_ch}
C {devices/iopin.sym} -260 0 0 0 {name=io1 lab=din}
N -260 0 -260 0 {lab=din}
C {devices/lab_pin.sym} -260 0 0 0 {name=p2 sig_type=std_logic lab=din}
C {devices/iopin.sym} -260 -40 0 0 {name=io3 lab=clk}
N -260 -40 -260 -40 {lab=clk}
C {devices/lab_pin.sym} -260 -40 0 0 {name=p4 sig_type=std_logic lab=clk}
C {devices/iopin.sym} -260 -80 0 0 {name=io5 lab=ref_36}
N -260 -80 -260 -80 {lab=ref_36}
C {devices/lab_pin.sym} -260 -80 0 0 {name=p6 sig_type=std_logic lab=ref_36}
C {devices/iopin.sym} -260 -120 0 0 {name=io7 lab=reset_b}
N -260 -120 -260 -120 {lab=reset_b}
C {devices/lab_pin.sym} -260 -120 0 0 {name=p8 sig_type=std_logic lab=reset_b}
C {devices/iopin.sym} -260 -160 0 0 {name=io9 lab=vg}
N -260 -160 -260 -160 {lab=vg}
C {devices/lab_pin.sym} -260 -160 0 0 {name=p10 sig_type=std_logic lab=vg}
C {devices/iopin.sym} -260 -200 0 0 {name=io11 lab=vcas}
N -260 -200 -260 -200 {lab=vcas}
C {devices/lab_pin.sym} -260 -200 0 0 {name=p12 sig_type=std_logic lab=vcas}
C {devices/iopin.sym} -260 -240 0 0 {name=io13 lab=out}
N -260 -240 -260 -240 {lab=out}
C {devices/lab_pin.sym} -260 -240 0 0 {name=p14 sig_type=std_logic lab=out}
C {devices/iopin.sym} -260 -280 0 0 {name=io15 lab=dump}
N -260 -280 -260 -280 {lab=dump}
C {devices/lab_pin.sym} -260 -280 0 0 {name=p16 sig_type=std_logic lab=dump}
C {devices/iopin.sym} -260 -320 0 0 {name=io17 lab=vdd}
N -260 -320 -260 -320 {lab=vdd}
C {devices/lab_pin.sym} -260 -320 0 0 {name=p18 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -260 -360 0 0 {name=io19 lab=vss}
N -260 -360 -260 -360 {lab=vss}
C {devices/lab_pin.sym} -260 -360 0 0 {name=p20 sig_type=std_logic lab=vss}
C {sg13g2_inv_8.sym} 0 -200 0 0 {name=xclki VDD=vdd VSS=vss prefix=sg13g2_}
N -40 -200 -40 -200 {lab=clk}
C {devices/lab_pin.sym} -40 -200 0 0 {name=p21 sig_type=std_logic lab=clk}
N 40 -200 40 -200 {lab=clk_b}
C {devices/lab_pin.sym} 40 -200 0 0 {name=p22 sig_type=std_logic lab=clk_b}
C {sg13g2_buf_8.sym} 160 -200 0 0 {name=xclk0 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -200 120 -200 {lab=clk_b}
C {devices/lab_pin.sym} 120 -200 0 0 {name=p23 sig_type=std_logic lab=clk_b}
N 200 -200 200 -200 {lab=clka}
C {devices/lab_pin.sym} 200 -200 0 0 {name=p24 sig_type=std_logic lab=clka}
C {sg13g2_buf_8.sym} 160 -280 0 0 {name=xclk1 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -280 120 -280 {lab=clk_b}
C {devices/lab_pin.sym} 120 -280 0 0 {name=p25 sig_type=std_logic lab=clk_b}
N 200 -280 200 -280 {lab=clkb}
C {devices/lab_pin.sym} 200 -280 0 0 {name=p26 sig_type=std_logic lab=clkb}
C {sg13g2_buf_8.sym} 160 -360 0 0 {name=xclk2 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -360 120 -360 {lab=clk_b}
C {devices/lab_pin.sym} 120 -360 0 0 {name=p27 sig_type=std_logic lab=clk_b}
N 200 -360 200 -360 {lab=clkc}
C {devices/lab_pin.sym} 200 -360 0 0 {name=p28 sig_type=std_logic lab=clkc}
C {sg13g2_buf_8.sym} 160 -440 0 0 {name=xclk3 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -440 120 -440 {lab=clk_b}
C {devices/lab_pin.sym} 120 -440 0 0 {name=p29 sig_type=std_logic lab=clk_b}
N 200 -440 200 -440 {lab=clkd}
C {devices/lab_pin.sym} 200 -440 0 0 {name=p30 sig_type=std_logic lab=clkd}
C {sg13g2_inv_1.sym} 0 -80 0 0 {name=xrefi VDD=vdd VSS=vss prefix=sg13g2_}
N -40 -80 -40 -80 {lab=ref_36}
C {devices/lab_pin.sym} -40 -80 0 0 {name=p31 sig_type=std_logic lab=ref_36}
N 40 -80 40 -80 {lab=ref_32}
C {devices/lab_pin.sym} 40 -80 0 0 {name=p32 sig_type=std_logic lab=ref_32}
C {sg13g2_pr/sg13_lv_nmos.sym} -40 40 0 0 {name=mp32
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N -20 10 -20 10 {lab=vg32}
C {devices/lab_pin.sym} -20 10 0 0 {name=p33 sig_type=std_logic lab=vg32}
N -60 40 -60 40 {lab=ref_32}
C {devices/lab_pin.sym} -60 40 1 0 {name=p34 sig_type=std_logic lab=ref_32}
N -20 70 -20 70 {lab=vg}
C {devices/lab_pin.sym} -20 70 0 0 {name=p35 sig_type=std_logic lab=vg}
N -20 40 -20 40 {lab=vss}
C {devices/lab_pin.sym} -20 40 0 0 {name=p36 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} -40 140 0 0 {name=mn32
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N -20 110 -20 110 {lab=vg32}
C {devices/lab_pin.sym} -20 110 0 0 {name=p37 sig_type=std_logic lab=vg32}
N -60 140 -60 140 {lab=ref_36}
C {devices/lab_pin.sym} -60 140 1 0 {name=p38 sig_type=std_logic lab=ref_36}
N -20 170 -20 170 {lab=vss}
C {devices/lab_pin.sym} -20 170 0 0 {name=p39 sig_type=std_logic lab=vss}
N -20 140 -20 140 {lab=vss}
C {devices/lab_pin.sym} -20 140 0 0 {name=p40 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} -40 240 0 0 {name=mp36
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N -20 210 -20 210 {lab=vg36}
C {devices/lab_pin.sym} -20 210 0 0 {name=p41 sig_type=std_logic lab=vg36}
N -60 240 -60 240 {lab=ref_36}
C {devices/lab_pin.sym} -60 240 1 0 {name=p42 sig_type=std_logic lab=ref_36}
N -20 270 -20 270 {lab=vg}
C {devices/lab_pin.sym} -20 270 0 0 {name=p43 sig_type=std_logic lab=vg}
N -20 240 -20 240 {lab=vss}
C {devices/lab_pin.sym} -20 240 0 0 {name=p44 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} -40 340 0 0 {name=mn36
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N -20 310 -20 310 {lab=vg36}
C {devices/lab_pin.sym} -20 310 0 0 {name=p45 sig_type=std_logic lab=vg36}
N -60 340 -60 340 {lab=ref_32}
C {devices/lab_pin.sym} -60 340 1 0 {name=p46 sig_type=std_logic lab=ref_32}
N -20 370 -20 370 {lab=vss}
C {devices/lab_pin.sym} -20 370 0 0 {name=p47 sig_type=std_logic lab=vss}
N -20 340 -20 340 {lab=vss}
C {devices/lab_pin.sym} -20 340 0 0 {name=p48 sig_type=std_logic lab=vss}
C {sg13g2_dfrbp_1.sym} 520 -200 0 0 {name=xrt VDD=vdd VSS=vss prefix=sg13g2_}
N 430 -220 430 -220 {lab=clka}
C {devices/lab_pin.sym} 430 -220 0 0 {name=p49 sig_type=std_logic lab=clka}
N 430 -200 430 -200 {lab=din}
C {devices/lab_pin.sym} 430 -200 0 0 {name=p50 sig_type=std_logic lab=din}
N 430 -180 430 -180 {lab=reset_b}
C {devices/lab_pin.sym} 430 -180 0 0 {name=p51 sig_type=std_logic lab=reset_b}
N 610 -220 610 -220 {lab=b0}
C {devices/lab_pin.sym} 610 -220 0 0 {name=p52 sig_type=std_logic lab=b0}
N 610 -200 610 -200 {lab=b0n}
C {devices/lab_pin.sym} 610 -200 0 0 {name=p53 sig_type=std_logic lab=b0n}
C {sg13g2_dfrbp_1.sym} 740 -200 0 0 {name=xd1 VDD=vdd VSS=vss prefix=sg13g2_}
N 650 -220 650 -220 {lab=clka}
C {devices/lab_pin.sym} 650 -220 0 0 {name=p54 sig_type=std_logic lab=clka}
N 650 -200 650 -200 {lab=b0}
C {devices/lab_pin.sym} 650 -200 0 0 {name=p55 sig_type=std_logic lab=b0}
N 650 -180 650 -180 {lab=reset_b}
C {devices/lab_pin.sym} 650 -180 0 0 {name=p56 sig_type=std_logic lab=reset_b}
N 830 -220 830 -220 {lab=b1}
C {devices/lab_pin.sym} 830 -220 0 0 {name=p57 sig_type=std_logic lab=b1}
N 830 -200 830 -200 {lab=b1n}
C {devices/lab_pin.sym} 830 -200 0 0 {name=p58 sig_type=std_logic lab=b1n}
C {sg13g2_dfrbp_1.sym} 960 -200 0 0 {name=xd2 VDD=vdd VSS=vss prefix=sg13g2_}
N 870 -220 870 -220 {lab=clka}
C {devices/lab_pin.sym} 870 -220 0 0 {name=p59 sig_type=std_logic lab=clka}
N 870 -200 870 -200 {lab=b1}
C {devices/lab_pin.sym} 870 -200 0 0 {name=p60 sig_type=std_logic lab=b1}
N 870 -180 870 -180 {lab=reset_b}
C {devices/lab_pin.sym} 870 -180 0 0 {name=p61 sig_type=std_logic lab=reset_b}
N 1050 -220 1050 -220 {lab=b2}
C {devices/lab_pin.sym} 1050 -220 0 0 {name=p62 sig_type=std_logic lab=b2}
N 1050 -200 1050 -200 {lab=b2n}
C {devices/lab_pin.sym} 1050 -200 0 0 {name=p63 sig_type=std_logic lab=b2n}
C {sg13g2_dfrbp_1.sym} 1180 -200 0 0 {name=xd3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1090 -220 1090 -220 {lab=clka}
C {devices/lab_pin.sym} 1090 -220 0 0 {name=p64 sig_type=std_logic lab=clka}
N 1090 -200 1090 -200 {lab=b2}
C {devices/lab_pin.sym} 1090 -200 0 0 {name=p65 sig_type=std_logic lab=b2}
N 1090 -180 1090 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1090 -180 0 0 {name=p66 sig_type=std_logic lab=reset_b}
N 1270 -220 1270 -220 {lab=b3}
C {devices/lab_pin.sym} 1270 -220 0 0 {name=p67 sig_type=std_logic lab=b3}
N 1270 -200 1270 -200 {lab=b3n}
C {devices/lab_pin.sym} 1270 -200 0 0 {name=p68 sig_type=std_logic lab=b3n}
C {sg13g2_dfrbp_1.sym} 1400 -200 0 0 {name=xd4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1310 -220 1310 -220 {lab=clka}
C {devices/lab_pin.sym} 1310 -220 0 0 {name=p69 sig_type=std_logic lab=clka}
N 1310 -200 1310 -200 {lab=b3}
C {devices/lab_pin.sym} 1310 -200 0 0 {name=p70 sig_type=std_logic lab=b3}
N 1310 -180 1310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1310 -180 0 0 {name=p71 sig_type=std_logic lab=reset_b}
N 1490 -220 1490 -220 {lab=b4}
C {devices/lab_pin.sym} 1490 -220 0 0 {name=p72 sig_type=std_logic lab=b4}
N 1490 -200 1490 -200 {lab=b4n}
C {devices/lab_pin.sym} 1490 -200 0 0 {name=p73 sig_type=std_logic lab=b4n}
C {sg13g2_dfrbp_1.sym} 1620 -200 0 0 {name=xd5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1530 -220 1530 -220 {lab=clka}
C {devices/lab_pin.sym} 1530 -220 0 0 {name=p74 sig_type=std_logic lab=clka}
N 1530 -200 1530 -200 {lab=b4}
C {devices/lab_pin.sym} 1530 -200 0 0 {name=p75 sig_type=std_logic lab=b4}
N 1530 -180 1530 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1530 -180 0 0 {name=p76 sig_type=std_logic lab=reset_b}
N 1710 -220 1710 -220 {lab=b5}
C {devices/lab_pin.sym} 1710 -220 0 0 {name=p77 sig_type=std_logic lab=b5}
N 1710 -200 1710 -200 {lab=b5n}
C {devices/lab_pin.sym} 1710 -200 0 0 {name=p78 sig_type=std_logic lab=b5n}
C {sg13g2_dfrbp_1.sym} 1840 -200 0 0 {name=xd6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1750 -220 1750 -220 {lab=clka}
C {devices/lab_pin.sym} 1750 -220 0 0 {name=p79 sig_type=std_logic lab=clka}
N 1750 -200 1750 -200 {lab=b5}
C {devices/lab_pin.sym} 1750 -200 0 0 {name=p80 sig_type=std_logic lab=b5}
N 1750 -180 1750 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1750 -180 0 0 {name=p81 sig_type=std_logic lab=reset_b}
N 1930 -220 1930 -220 {lab=b6}
C {devices/lab_pin.sym} 1930 -220 0 0 {name=p82 sig_type=std_logic lab=b6}
N 1930 -200 1930 -200 {lab=b6n}
C {devices/lab_pin.sym} 1930 -200 0 0 {name=p83 sig_type=std_logic lab=b6n}
C {sg13g2_dfrbp_1.sym} 2060 -200 0 0 {name=xd7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1970 -220 1970 -220 {lab=clka}
C {devices/lab_pin.sym} 1970 -220 0 0 {name=p84 sig_type=std_logic lab=clka}
N 1970 -200 1970 -200 {lab=b6}
C {devices/lab_pin.sym} 1970 -200 0 0 {name=p85 sig_type=std_logic lab=b6}
N 1970 -180 1970 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1970 -180 0 0 {name=p86 sig_type=std_logic lab=reset_b}
N 2150 -220 2150 -220 {lab=b7}
C {devices/lab_pin.sym} 2150 -220 0 0 {name=p87 sig_type=std_logic lab=b7}
N 2150 -200 2150 -200 {lab=b7n}
C {devices/lab_pin.sym} 2150 -200 0 0 {name=p88 sig_type=std_logic lab=b7n}
C {sg13g2_dfrbp_1.sym} 2280 -200 0 0 {name=xd8 VDD=vdd VSS=vss prefix=sg13g2_}
N 2190 -220 2190 -220 {lab=clka}
C {devices/lab_pin.sym} 2190 -220 0 0 {name=p89 sig_type=std_logic lab=clka}
N 2190 -200 2190 -200 {lab=b7}
C {devices/lab_pin.sym} 2190 -200 0 0 {name=p90 sig_type=std_logic lab=b7}
N 2190 -180 2190 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2190 -180 0 0 {name=p91 sig_type=std_logic lab=reset_b}
N 2370 -220 2370 -220 {lab=b8}
C {devices/lab_pin.sym} 2370 -220 0 0 {name=p92 sig_type=std_logic lab=b8}
N 2370 -200 2370 -200 {lab=b8n}
C {devices/lab_pin.sym} 2370 -200 0 0 {name=p93 sig_type=std_logic lab=b8n}
C {sg13g2_dfrbp_1.sym} 2500 -200 0 0 {name=xd9 VDD=vdd VSS=vss prefix=sg13g2_}
N 2410 -220 2410 -220 {lab=clka}
C {devices/lab_pin.sym} 2410 -220 0 0 {name=p94 sig_type=std_logic lab=clka}
N 2410 -200 2410 -200 {lab=b8}
C {devices/lab_pin.sym} 2410 -200 0 0 {name=p95 sig_type=std_logic lab=b8}
N 2410 -180 2410 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2410 -180 0 0 {name=p96 sig_type=std_logic lab=reset_b}
N 2590 -220 2590 -220 {lab=b9}
C {devices/lab_pin.sym} 2590 -220 0 0 {name=p97 sig_type=std_logic lab=b9}
N 2590 -200 2590 -200 {lab=b9n}
C {devices/lab_pin.sym} 2590 -200 0 0 {name=p98 sig_type=std_logic lab=b9n}
C {sg13g2_dfrbp_1.sym} 2720 -200 0 0 {name=xd10 VDD=vdd VSS=vss prefix=sg13g2_}
N 2630 -220 2630 -220 {lab=clkb}
C {devices/lab_pin.sym} 2630 -220 0 0 {name=p99 sig_type=std_logic lab=clkb}
N 2630 -200 2630 -200 {lab=b9}
C {devices/lab_pin.sym} 2630 -200 0 0 {name=p100 sig_type=std_logic lab=b9}
N 2630 -180 2630 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2630 -180 0 0 {name=p101 sig_type=std_logic lab=reset_b}
N 2810 -220 2810 -220 {lab=b10}
C {devices/lab_pin.sym} 2810 -220 0 0 {name=p102 sig_type=std_logic lab=b10}
N 2810 -200 2810 -200 {lab=b10n}
C {devices/lab_pin.sym} 2810 -200 0 0 {name=p103 sig_type=std_logic lab=b10n}
C {sg13g2_dfrbp_1.sym} 2940 -200 0 0 {name=xd11 VDD=vdd VSS=vss prefix=sg13g2_}
N 2850 -220 2850 -220 {lab=clkb}
C {devices/lab_pin.sym} 2850 -220 0 0 {name=p104 sig_type=std_logic lab=clkb}
N 2850 -200 2850 -200 {lab=b10}
C {devices/lab_pin.sym} 2850 -200 0 0 {name=p105 sig_type=std_logic lab=b10}
N 2850 -180 2850 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2850 -180 0 0 {name=p106 sig_type=std_logic lab=reset_b}
N 3030 -220 3030 -220 {lab=b11}
C {devices/lab_pin.sym} 3030 -220 0 0 {name=p107 sig_type=std_logic lab=b11}
N 3030 -200 3030 -200 {lab=b11n}
C {devices/lab_pin.sym} 3030 -200 0 0 {name=p108 sig_type=std_logic lab=b11n}
C {sg13g2_dfrbp_1.sym} 3160 -200 0 0 {name=xd12 VDD=vdd VSS=vss prefix=sg13g2_}
N 3070 -220 3070 -220 {lab=clkb}
C {devices/lab_pin.sym} 3070 -220 0 0 {name=p109 sig_type=std_logic lab=clkb}
N 3070 -200 3070 -200 {lab=b11}
C {devices/lab_pin.sym} 3070 -200 0 0 {name=p110 sig_type=std_logic lab=b11}
N 3070 -180 3070 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3070 -180 0 0 {name=p111 sig_type=std_logic lab=reset_b}
N 3250 -220 3250 -220 {lab=b12}
C {devices/lab_pin.sym} 3250 -220 0 0 {name=p112 sig_type=std_logic lab=b12}
N 3250 -200 3250 -200 {lab=b12n}
C {devices/lab_pin.sym} 3250 -200 0 0 {name=p113 sig_type=std_logic lab=b12n}
C {sg13g2_dfrbp_1.sym} 3380 -200 0 0 {name=xd13 VDD=vdd VSS=vss prefix=sg13g2_}
N 3290 -220 3290 -220 {lab=clkb}
C {devices/lab_pin.sym} 3290 -220 0 0 {name=p114 sig_type=std_logic lab=clkb}
N 3290 -200 3290 -200 {lab=b12}
C {devices/lab_pin.sym} 3290 -200 0 0 {name=p115 sig_type=std_logic lab=b12}
N 3290 -180 3290 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3290 -180 0 0 {name=p116 sig_type=std_logic lab=reset_b}
N 3470 -220 3470 -220 {lab=b13}
C {devices/lab_pin.sym} 3470 -220 0 0 {name=p117 sig_type=std_logic lab=b13}
N 3470 -200 3470 -200 {lab=b13n}
C {devices/lab_pin.sym} 3470 -200 0 0 {name=p118 sig_type=std_logic lab=b13n}
C {sg13g2_dfrbp_1.sym} 3600 -200 0 0 {name=xd14 VDD=vdd VSS=vss prefix=sg13g2_}
N 3510 -220 3510 -220 {lab=clkb}
C {devices/lab_pin.sym} 3510 -220 0 0 {name=p119 sig_type=std_logic lab=clkb}
N 3510 -200 3510 -200 {lab=b13}
C {devices/lab_pin.sym} 3510 -200 0 0 {name=p120 sig_type=std_logic lab=b13}
N 3510 -180 3510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3510 -180 0 0 {name=p121 sig_type=std_logic lab=reset_b}
N 3690 -220 3690 -220 {lab=b14}
C {devices/lab_pin.sym} 3690 -220 0 0 {name=p122 sig_type=std_logic lab=b14}
N 3690 -200 3690 -200 {lab=b14n}
C {devices/lab_pin.sym} 3690 -200 0 0 {name=p123 sig_type=std_logic lab=b14n}
C {sg13g2_dfrbp_1.sym} 3820 -200 0 0 {name=xd15 VDD=vdd VSS=vss prefix=sg13g2_}
N 3730 -220 3730 -220 {lab=clkb}
C {devices/lab_pin.sym} 3730 -220 0 0 {name=p124 sig_type=std_logic lab=clkb}
N 3730 -200 3730 -200 {lab=b14}
C {devices/lab_pin.sym} 3730 -200 0 0 {name=p125 sig_type=std_logic lab=b14}
N 3730 -180 3730 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3730 -180 0 0 {name=p126 sig_type=std_logic lab=reset_b}
N 3910 -220 3910 -220 {lab=b15}
C {devices/lab_pin.sym} 3910 -220 0 0 {name=p127 sig_type=std_logic lab=b15}
N 3910 -200 3910 -200 {lab=b15n}
C {devices/lab_pin.sym} 3910 -200 0 0 {name=p128 sig_type=std_logic lab=b15n}
C {sg13g2_dfrbp_1.sym} 4040 -200 0 0 {name=xd16 VDD=vdd VSS=vss prefix=sg13g2_}
N 3950 -220 3950 -220 {lab=clkb}
C {devices/lab_pin.sym} 3950 -220 0 0 {name=p129 sig_type=std_logic lab=clkb}
N 3950 -200 3950 -200 {lab=b15}
C {devices/lab_pin.sym} 3950 -200 0 0 {name=p130 sig_type=std_logic lab=b15}
N 3950 -180 3950 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3950 -180 0 0 {name=p131 sig_type=std_logic lab=reset_b}
N 4130 -220 4130 -220 {lab=b16}
C {devices/lab_pin.sym} 4130 -220 0 0 {name=p132 sig_type=std_logic lab=b16}
N 4130 -200 4130 -200 {lab=b16n}
C {devices/lab_pin.sym} 4130 -200 0 0 {name=p133 sig_type=std_logic lab=b16n}
C {sg13g2_dfrbp_1.sym} 4260 -200 0 0 {name=xd17 VDD=vdd VSS=vss prefix=sg13g2_}
N 4170 -220 4170 -220 {lab=clkb}
C {devices/lab_pin.sym} 4170 -220 0 0 {name=p134 sig_type=std_logic lab=clkb}
N 4170 -200 4170 -200 {lab=b16}
C {devices/lab_pin.sym} 4170 -200 0 0 {name=p135 sig_type=std_logic lab=b16}
N 4170 -180 4170 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4170 -180 0 0 {name=p136 sig_type=std_logic lab=reset_b}
N 4350 -220 4350 -220 {lab=b17}
C {devices/lab_pin.sym} 4350 -220 0 0 {name=p137 sig_type=std_logic lab=b17}
N 4350 -200 4350 -200 {lab=b17n}
C {devices/lab_pin.sym} 4350 -200 0 0 {name=p138 sig_type=std_logic lab=b17n}
C {sg13g2_dfrbp_1.sym} 4480 -200 0 0 {name=xd18 VDD=vdd VSS=vss prefix=sg13g2_}
N 4390 -220 4390 -220 {lab=clkb}
C {devices/lab_pin.sym} 4390 -220 0 0 {name=p139 sig_type=std_logic lab=clkb}
N 4390 -200 4390 -200 {lab=b17}
C {devices/lab_pin.sym} 4390 -200 0 0 {name=p140 sig_type=std_logic lab=b17}
N 4390 -180 4390 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4390 -180 0 0 {name=p141 sig_type=std_logic lab=reset_b}
N 4570 -220 4570 -220 {lab=b18}
C {devices/lab_pin.sym} 4570 -220 0 0 {name=p142 sig_type=std_logic lab=b18}
N 4570 -200 4570 -200 {lab=b18n}
C {devices/lab_pin.sym} 4570 -200 0 0 {name=p143 sig_type=std_logic lab=b18n}
C {sg13g2_dfrbp_1.sym} 4700 -200 0 0 {name=xd19 VDD=vdd VSS=vss prefix=sg13g2_}
N 4610 -220 4610 -220 {lab=clkb}
C {devices/lab_pin.sym} 4610 -220 0 0 {name=p144 sig_type=std_logic lab=clkb}
N 4610 -200 4610 -200 {lab=b18}
C {devices/lab_pin.sym} 4610 -200 0 0 {name=p145 sig_type=std_logic lab=b18}
N 4610 -180 4610 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4610 -180 0 0 {name=p146 sig_type=std_logic lab=reset_b}
N 4790 -220 4790 -220 {lab=b19}
C {devices/lab_pin.sym} 4790 -220 0 0 {name=p147 sig_type=std_logic lab=b19}
N 4790 -200 4790 -200 {lab=b19n}
C {devices/lab_pin.sym} 4790 -200 0 0 {name=p148 sig_type=std_logic lab=b19n}
C {sg13g2_dfrbp_1.sym} 4920 -200 0 0 {name=xd20 VDD=vdd VSS=vss prefix=sg13g2_}
N 4830 -220 4830 -220 {lab=clkc}
C {devices/lab_pin.sym} 4830 -220 0 0 {name=p149 sig_type=std_logic lab=clkc}
N 4830 -200 4830 -200 {lab=b19}
C {devices/lab_pin.sym} 4830 -200 0 0 {name=p150 sig_type=std_logic lab=b19}
N 4830 -180 4830 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4830 -180 0 0 {name=p151 sig_type=std_logic lab=reset_b}
N 5010 -220 5010 -220 {lab=b20}
C {devices/lab_pin.sym} 5010 -220 0 0 {name=p152 sig_type=std_logic lab=b20}
N 5010 -200 5010 -200 {lab=b20n}
C {devices/lab_pin.sym} 5010 -200 0 0 {name=p153 sig_type=std_logic lab=b20n}
C {sg13g2_dfrbp_1.sym} 5140 -200 0 0 {name=xd21 VDD=vdd VSS=vss prefix=sg13g2_}
N 5050 -220 5050 -220 {lab=clkc}
C {devices/lab_pin.sym} 5050 -220 0 0 {name=p154 sig_type=std_logic lab=clkc}
N 5050 -200 5050 -200 {lab=b20}
C {devices/lab_pin.sym} 5050 -200 0 0 {name=p155 sig_type=std_logic lab=b20}
N 5050 -180 5050 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5050 -180 0 0 {name=p156 sig_type=std_logic lab=reset_b}
N 5230 -220 5230 -220 {lab=b21}
C {devices/lab_pin.sym} 5230 -220 0 0 {name=p157 sig_type=std_logic lab=b21}
N 5230 -200 5230 -200 {lab=b21n}
C {devices/lab_pin.sym} 5230 -200 0 0 {name=p158 sig_type=std_logic lab=b21n}
C {sg13g2_dfrbp_1.sym} 5360 -200 0 0 {name=xd22 VDD=vdd VSS=vss prefix=sg13g2_}
N 5270 -220 5270 -220 {lab=clkc}
C {devices/lab_pin.sym} 5270 -220 0 0 {name=p159 sig_type=std_logic lab=clkc}
N 5270 -200 5270 -200 {lab=b21}
C {devices/lab_pin.sym} 5270 -200 0 0 {name=p160 sig_type=std_logic lab=b21}
N 5270 -180 5270 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5270 -180 0 0 {name=p161 sig_type=std_logic lab=reset_b}
N 5450 -220 5450 -220 {lab=b22}
C {devices/lab_pin.sym} 5450 -220 0 0 {name=p162 sig_type=std_logic lab=b22}
N 5450 -200 5450 -200 {lab=b22n}
C {devices/lab_pin.sym} 5450 -200 0 0 {name=p163 sig_type=std_logic lab=b22n}
C {sg13g2_dfrbp_1.sym} 5580 -200 0 0 {name=xd23 VDD=vdd VSS=vss prefix=sg13g2_}
N 5490 -220 5490 -220 {lab=clkc}
C {devices/lab_pin.sym} 5490 -220 0 0 {name=p164 sig_type=std_logic lab=clkc}
N 5490 -200 5490 -200 {lab=b22}
C {devices/lab_pin.sym} 5490 -200 0 0 {name=p165 sig_type=std_logic lab=b22}
N 5490 -180 5490 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5490 -180 0 0 {name=p166 sig_type=std_logic lab=reset_b}
N 5670 -220 5670 -220 {lab=b23}
C {devices/lab_pin.sym} 5670 -220 0 0 {name=p167 sig_type=std_logic lab=b23}
N 5670 -200 5670 -200 {lab=b23n}
C {devices/lab_pin.sym} 5670 -200 0 0 {name=p168 sig_type=std_logic lab=b23n}
C {sg13g2_dfrbp_1.sym} 5800 -200 0 0 {name=xd24 VDD=vdd VSS=vss prefix=sg13g2_}
N 5710 -220 5710 -220 {lab=clkc}
C {devices/lab_pin.sym} 5710 -220 0 0 {name=p169 sig_type=std_logic lab=clkc}
N 5710 -200 5710 -200 {lab=b23}
C {devices/lab_pin.sym} 5710 -200 0 0 {name=p170 sig_type=std_logic lab=b23}
N 5710 -180 5710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5710 -180 0 0 {name=p171 sig_type=std_logic lab=reset_b}
N 5890 -220 5890 -220 {lab=b24}
C {devices/lab_pin.sym} 5890 -220 0 0 {name=p172 sig_type=std_logic lab=b24}
N 5890 -200 5890 -200 {lab=b24n}
C {devices/lab_pin.sym} 5890 -200 0 0 {name=p173 sig_type=std_logic lab=b24n}
C {sg13g2_dfrbp_1.sym} 6020 -200 0 0 {name=xd25 VDD=vdd VSS=vss prefix=sg13g2_}
N 5930 -220 5930 -220 {lab=clkc}
C {devices/lab_pin.sym} 5930 -220 0 0 {name=p174 sig_type=std_logic lab=clkc}
N 5930 -200 5930 -200 {lab=b24}
C {devices/lab_pin.sym} 5930 -200 0 0 {name=p175 sig_type=std_logic lab=b24}
N 5930 -180 5930 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5930 -180 0 0 {name=p176 sig_type=std_logic lab=reset_b}
N 6110 -220 6110 -220 {lab=b25}
C {devices/lab_pin.sym} 6110 -220 0 0 {name=p177 sig_type=std_logic lab=b25}
N 6110 -200 6110 -200 {lab=b25n}
C {devices/lab_pin.sym} 6110 -200 0 0 {name=p178 sig_type=std_logic lab=b25n}
C {sg13g2_dfrbp_1.sym} 6240 -200 0 0 {name=xd26 VDD=vdd VSS=vss prefix=sg13g2_}
N 6150 -220 6150 -220 {lab=clkc}
C {devices/lab_pin.sym} 6150 -220 0 0 {name=p179 sig_type=std_logic lab=clkc}
N 6150 -200 6150 -200 {lab=b25}
C {devices/lab_pin.sym} 6150 -200 0 0 {name=p180 sig_type=std_logic lab=b25}
N 6150 -180 6150 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6150 -180 0 0 {name=p181 sig_type=std_logic lab=reset_b}
N 6330 -220 6330 -220 {lab=b26}
C {devices/lab_pin.sym} 6330 -220 0 0 {name=p182 sig_type=std_logic lab=b26}
N 6330 -200 6330 -200 {lab=b26n}
C {devices/lab_pin.sym} 6330 -200 0 0 {name=p183 sig_type=std_logic lab=b26n}
C {sg13g2_dfrbp_1.sym} 6460 -200 0 0 {name=xd27 VDD=vdd VSS=vss prefix=sg13g2_}
N 6370 -220 6370 -220 {lab=clkc}
C {devices/lab_pin.sym} 6370 -220 0 0 {name=p184 sig_type=std_logic lab=clkc}
N 6370 -200 6370 -200 {lab=b26}
C {devices/lab_pin.sym} 6370 -200 0 0 {name=p185 sig_type=std_logic lab=b26}
N 6370 -180 6370 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6370 -180 0 0 {name=p186 sig_type=std_logic lab=reset_b}
N 6550 -220 6550 -220 {lab=b27}
C {devices/lab_pin.sym} 6550 -220 0 0 {name=p187 sig_type=std_logic lab=b27}
N 6550 -200 6550 -200 {lab=b27n}
C {devices/lab_pin.sym} 6550 -200 0 0 {name=p188 sig_type=std_logic lab=b27n}
C {sg13g2_dfrbp_1.sym} 6680 -200 0 0 {name=xd28 VDD=vdd VSS=vss prefix=sg13g2_}
N 6590 -220 6590 -220 {lab=clkc}
C {devices/lab_pin.sym} 6590 -220 0 0 {name=p189 sig_type=std_logic lab=clkc}
N 6590 -200 6590 -200 {lab=b27}
C {devices/lab_pin.sym} 6590 -200 0 0 {name=p190 sig_type=std_logic lab=b27}
N 6590 -180 6590 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6590 -180 0 0 {name=p191 sig_type=std_logic lab=reset_b}
N 6770 -220 6770 -220 {lab=b28}
C {devices/lab_pin.sym} 6770 -220 0 0 {name=p192 sig_type=std_logic lab=b28}
N 6770 -200 6770 -200 {lab=b28n}
C {devices/lab_pin.sym} 6770 -200 0 0 {name=p193 sig_type=std_logic lab=b28n}
C {sg13g2_dfrbp_1.sym} 6900 -200 0 0 {name=xd29 VDD=vdd VSS=vss prefix=sg13g2_}
N 6810 -220 6810 -220 {lab=clkc}
C {devices/lab_pin.sym} 6810 -220 0 0 {name=p194 sig_type=std_logic lab=clkc}
N 6810 -200 6810 -200 {lab=b28}
C {devices/lab_pin.sym} 6810 -200 0 0 {name=p195 sig_type=std_logic lab=b28}
N 6810 -180 6810 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6810 -180 0 0 {name=p196 sig_type=std_logic lab=reset_b}
N 6990 -220 6990 -220 {lab=b29}
C {devices/lab_pin.sym} 6990 -220 0 0 {name=p197 sig_type=std_logic lab=b29}
N 6990 -200 6990 -200 {lab=b29n}
C {devices/lab_pin.sym} 6990 -200 0 0 {name=p198 sig_type=std_logic lab=b29n}
C {sg13g2_dfrbp_1.sym} 7120 -200 0 0 {name=xd30 VDD=vdd VSS=vss prefix=sg13g2_}
N 7030 -220 7030 -220 {lab=clkd}
C {devices/lab_pin.sym} 7030 -220 0 0 {name=p199 sig_type=std_logic lab=clkd}
N 7030 -200 7030 -200 {lab=b29}
C {devices/lab_pin.sym} 7030 -200 0 0 {name=p200 sig_type=std_logic lab=b29}
N 7030 -180 7030 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7030 -180 0 0 {name=p201 sig_type=std_logic lab=reset_b}
N 7210 -220 7210 -220 {lab=b30}
C {devices/lab_pin.sym} 7210 -220 0 0 {name=p202 sig_type=std_logic lab=b30}
N 7210 -200 7210 -200 {lab=b30n}
C {devices/lab_pin.sym} 7210 -200 0 0 {name=p203 sig_type=std_logic lab=b30n}
C {sg13g2_dfrbp_1.sym} 7340 -200 0 0 {name=xd31 VDD=vdd VSS=vss prefix=sg13g2_}
N 7250 -220 7250 -220 {lab=clkd}
C {devices/lab_pin.sym} 7250 -220 0 0 {name=p204 sig_type=std_logic lab=clkd}
N 7250 -200 7250 -200 {lab=b30}
C {devices/lab_pin.sym} 7250 -200 0 0 {name=p205 sig_type=std_logic lab=b30}
N 7250 -180 7250 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7250 -180 0 0 {name=p206 sig_type=std_logic lab=reset_b}
N 7430 -220 7430 -220 {lab=b31}
C {devices/lab_pin.sym} 7430 -220 0 0 {name=p207 sig_type=std_logic lab=b31}
N 7430 -200 7430 -200 {lab=b31n}
C {devices/lab_pin.sym} 7430 -200 0 0 {name=p208 sig_type=std_logic lab=b31n}
C {sg13g2_dfrbp_1.sym} 7560 -200 0 0 {name=xd32 VDD=vdd VSS=vss prefix=sg13g2_}
N 7470 -220 7470 -220 {lab=clkd}
C {devices/lab_pin.sym} 7470 -220 0 0 {name=p209 sig_type=std_logic lab=clkd}
N 7470 -200 7470 -200 {lab=b31}
C {devices/lab_pin.sym} 7470 -200 0 0 {name=p210 sig_type=std_logic lab=b31}
N 7470 -180 7470 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7470 -180 0 0 {name=p211 sig_type=std_logic lab=reset_b}
N 7650 -220 7650 -220 {lab=b32}
C {devices/lab_pin.sym} 7650 -220 0 0 {name=p212 sig_type=std_logic lab=b32}
N 7650 -200 7650 -200 {lab=b32n}
C {devices/lab_pin.sym} 7650 -200 0 0 {name=p213 sig_type=std_logic lab=b32n}
C {sg13g2_dfrbp_1.sym} 7780 -200 0 0 {name=xd33 VDD=vdd VSS=vss prefix=sg13g2_}
N 7690 -220 7690 -220 {lab=clkd}
C {devices/lab_pin.sym} 7690 -220 0 0 {name=p214 sig_type=std_logic lab=clkd}
N 7690 -200 7690 -200 {lab=b32}
C {devices/lab_pin.sym} 7690 -200 0 0 {name=p215 sig_type=std_logic lab=b32}
N 7690 -180 7690 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7690 -180 0 0 {name=p216 sig_type=std_logic lab=reset_b}
N 7870 -220 7870 -220 {lab=b33}
C {devices/lab_pin.sym} 7870 -220 0 0 {name=p217 sig_type=std_logic lab=b33}
N 7870 -200 7870 -200 {lab=b33n}
C {devices/lab_pin.sym} 7870 -200 0 0 {name=p218 sig_type=std_logic lab=b33n}
C {sg13g2_dfrbp_1.sym} 8000 -200 0 0 {name=xd34 VDD=vdd VSS=vss prefix=sg13g2_}
N 7910 -220 7910 -220 {lab=clkd}
C {devices/lab_pin.sym} 7910 -220 0 0 {name=p219 sig_type=std_logic lab=clkd}
N 7910 -200 7910 -200 {lab=b33}
C {devices/lab_pin.sym} 7910 -200 0 0 {name=p220 sig_type=std_logic lab=b33}
N 7910 -180 7910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7910 -180 0 0 {name=p221 sig_type=std_logic lab=reset_b}
N 8090 -220 8090 -220 {lab=b34}
C {devices/lab_pin.sym} 8090 -220 0 0 {name=p222 sig_type=std_logic lab=b34}
N 8090 -200 8090 -200 {lab=b34n}
C {devices/lab_pin.sym} 8090 -200 0 0 {name=p223 sig_type=std_logic lab=b34n}
C {sg13g2_and2_1.sym} 200 80 0 0 {name=xa32_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 60 140 60 {lab=b0}
C {devices/lab_pin.sym} 140 60 0 0 {name=p224 sig_type=std_logic lab=b0}
N 140 100 140 100 {lab=ref_32}
C {devices/lab_pin.sym} 140 100 0 0 {name=p225 sig_type=std_logic lab=ref_32}
N 260 80 260 80 {lab=s32_0}
C {devices/lab_pin.sym} 260 80 0 0 {name=p226 sig_type=std_logic lab=s32_0}
C {sg13g2_inv_2.sym} 400 80 0 0 {name=xi32_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 80 360 80 {lab=s32_0}
C {devices/lab_pin.sym} 360 80 0 0 {name=p227 sig_type=std_logic lab=s32_0}
N 440 80 440 80 {lab=s32_0n}
C {devices/lab_pin.sym} 440 80 0 0 {name=p228 sig_type=std_logic lab=s32_0n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 80 0 0 {name=ms32_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 50 640 50 {lab=n32_0}
C {devices/lab_pin.sym} 640 50 0 0 {name=p229 sig_type=std_logic lab=n32_0}
N 600 80 600 80 {lab=vg32}
C {devices/lab_pin.sym} 600 80 1 0 {name=p230 sig_type=std_logic lab=vg32}
N 640 110 640 110 {lab=vss}
C {devices/lab_pin.sym} 640 110 0 0 {name=p231 sig_type=std_logic lab=vss}
N 640 80 640 80 {lab=vss}
C {devices/lab_pin.sym} 640 80 0 0 {name=p232 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 80 0 0 {name=mc32_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 50 800 50 {lab=w32_0}
C {devices/lab_pin.sym} 800 50 0 0 {name=p233 sig_type=std_logic lab=w32_0}
N 760 80 760 80 {lab=vcas}
C {devices/lab_pin.sym} 760 80 1 0 {name=p234 sig_type=std_logic lab=vcas}
N 800 110 800 110 {lab=n32_0}
C {devices/lab_pin.sym} 800 110 0 0 {name=p235 sig_type=std_logic lab=n32_0}
N 800 80 800 80 {lab=vss}
C {devices/lab_pin.sym} 800 80 0 0 {name=p236 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 40 0 0 {name=mo32_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 10 960 10 {lab=out}
C {devices/lab_pin.sym} 960 10 0 0 {name=p237 sig_type=std_logic lab=out}
N 920 40 920 40 {lab=s32_0}
C {devices/lab_pin.sym} 920 40 1 0 {name=p238 sig_type=std_logic lab=s32_0}
N 960 70 960 70 {lab=w32_0}
C {devices/lab_pin.sym} 960 70 0 0 {name=p239 sig_type=std_logic lab=w32_0}
N 960 40 960 40 {lab=vss}
C {devices/lab_pin.sym} 960 40 0 0 {name=p240 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 120 0 0 {name=md32_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 90 960 90 {lab=dump}
C {devices/lab_pin.sym} 960 90 0 0 {name=p241 sig_type=std_logic lab=dump}
N 920 120 920 120 {lab=s32_0n}
C {devices/lab_pin.sym} 920 120 1 0 {name=p242 sig_type=std_logic lab=s32_0n}
N 960 150 960 150 {lab=w32_0}
C {devices/lab_pin.sym} 960 150 0 0 {name=p243 sig_type=std_logic lab=w32_0}
N 960 120 960 120 {lab=vss}
C {devices/lab_pin.sym} 960 120 0 0 {name=p244 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 320 0 0 {name=xa32_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 300 140 300 {lab=b1}
C {devices/lab_pin.sym} 140 300 0 0 {name=p245 sig_type=std_logic lab=b1}
N 140 340 140 340 {lab=ref_32}
C {devices/lab_pin.sym} 140 340 0 0 {name=p246 sig_type=std_logic lab=ref_32}
N 260 320 260 320 {lab=s32_1}
C {devices/lab_pin.sym} 260 320 0 0 {name=p247 sig_type=std_logic lab=s32_1}
C {sg13g2_inv_2.sym} 400 320 0 0 {name=xi32_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 320 360 320 {lab=s32_1}
C {devices/lab_pin.sym} 360 320 0 0 {name=p248 sig_type=std_logic lab=s32_1}
N 440 320 440 320 {lab=s32_1n}
C {devices/lab_pin.sym} 440 320 0 0 {name=p249 sig_type=std_logic lab=s32_1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 320 0 0 {name=ms32_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 290 640 290 {lab=n32_1}
C {devices/lab_pin.sym} 640 290 0 0 {name=p250 sig_type=std_logic lab=n32_1}
N 600 320 600 320 {lab=vg32}
C {devices/lab_pin.sym} 600 320 1 0 {name=p251 sig_type=std_logic lab=vg32}
N 640 350 640 350 {lab=vss}
C {devices/lab_pin.sym} 640 350 0 0 {name=p252 sig_type=std_logic lab=vss}
N 640 320 640 320 {lab=vss}
C {devices/lab_pin.sym} 640 320 0 0 {name=p253 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 320 0 0 {name=mc32_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 290 800 290 {lab=w32_1}
C {devices/lab_pin.sym} 800 290 0 0 {name=p254 sig_type=std_logic lab=w32_1}
N 760 320 760 320 {lab=vcas}
C {devices/lab_pin.sym} 760 320 1 0 {name=p255 sig_type=std_logic lab=vcas}
N 800 350 800 350 {lab=n32_1}
C {devices/lab_pin.sym} 800 350 0 0 {name=p256 sig_type=std_logic lab=n32_1}
N 800 320 800 320 {lab=vss}
C {devices/lab_pin.sym} 800 320 0 0 {name=p257 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 280 0 0 {name=mo32_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 250 960 250 {lab=out}
C {devices/lab_pin.sym} 960 250 0 0 {name=p258 sig_type=std_logic lab=out}
N 920 280 920 280 {lab=s32_1}
C {devices/lab_pin.sym} 920 280 1 0 {name=p259 sig_type=std_logic lab=s32_1}
N 960 310 960 310 {lab=w32_1}
C {devices/lab_pin.sym} 960 310 0 0 {name=p260 sig_type=std_logic lab=w32_1}
N 960 280 960 280 {lab=vss}
C {devices/lab_pin.sym} 960 280 0 0 {name=p261 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 360 0 0 {name=md32_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 330 960 330 {lab=dump}
C {devices/lab_pin.sym} 960 330 0 0 {name=p262 sig_type=std_logic lab=dump}
N 920 360 920 360 {lab=s32_1n}
C {devices/lab_pin.sym} 920 360 1 0 {name=p263 sig_type=std_logic lab=s32_1n}
N 960 390 960 390 {lab=w32_1}
C {devices/lab_pin.sym} 960 390 0 0 {name=p264 sig_type=std_logic lab=w32_1}
N 960 360 960 360 {lab=vss}
C {devices/lab_pin.sym} 960 360 0 0 {name=p265 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 560 0 0 {name=xa32_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 540 140 540 {lab=b2}
C {devices/lab_pin.sym} 140 540 0 0 {name=p266 sig_type=std_logic lab=b2}
N 140 580 140 580 {lab=ref_32}
C {devices/lab_pin.sym} 140 580 0 0 {name=p267 sig_type=std_logic lab=ref_32}
N 260 560 260 560 {lab=s32_2}
C {devices/lab_pin.sym} 260 560 0 0 {name=p268 sig_type=std_logic lab=s32_2}
C {sg13g2_inv_4.sym} 400 560 0 0 {name=xi32_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 560 360 560 {lab=s32_2}
C {devices/lab_pin.sym} 360 560 0 0 {name=p269 sig_type=std_logic lab=s32_2}
N 440 560 440 560 {lab=s32_2n}
C {devices/lab_pin.sym} 440 560 0 0 {name=p270 sig_type=std_logic lab=s32_2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 560 0 0 {name=ms32_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 530 640 530 {lab=n32_2}
C {devices/lab_pin.sym} 640 530 0 0 {name=p271 sig_type=std_logic lab=n32_2}
N 600 560 600 560 {lab=vg32}
C {devices/lab_pin.sym} 600 560 1 0 {name=p272 sig_type=std_logic lab=vg32}
N 640 590 640 590 {lab=vss}
C {devices/lab_pin.sym} 640 590 0 0 {name=p273 sig_type=std_logic lab=vss}
N 640 560 640 560 {lab=vss}
C {devices/lab_pin.sym} 640 560 0 0 {name=p274 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 560 0 0 {name=mc32_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 530 800 530 {lab=w32_2}
C {devices/lab_pin.sym} 800 530 0 0 {name=p275 sig_type=std_logic lab=w32_2}
N 760 560 760 560 {lab=vcas}
C {devices/lab_pin.sym} 760 560 1 0 {name=p276 sig_type=std_logic lab=vcas}
N 800 590 800 590 {lab=n32_2}
C {devices/lab_pin.sym} 800 590 0 0 {name=p277 sig_type=std_logic lab=n32_2}
N 800 560 800 560 {lab=vss}
C {devices/lab_pin.sym} 800 560 0 0 {name=p278 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 520 0 0 {name=mo32_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 490 960 490 {lab=out}
C {devices/lab_pin.sym} 960 490 0 0 {name=p279 sig_type=std_logic lab=out}
N 920 520 920 520 {lab=s32_2}
C {devices/lab_pin.sym} 920 520 1 0 {name=p280 sig_type=std_logic lab=s32_2}
N 960 550 960 550 {lab=w32_2}
C {devices/lab_pin.sym} 960 550 0 0 {name=p281 sig_type=std_logic lab=w32_2}
N 960 520 960 520 {lab=vss}
C {devices/lab_pin.sym} 960 520 0 0 {name=p282 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 600 0 0 {name=md32_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 570 960 570 {lab=dump}
C {devices/lab_pin.sym} 960 570 0 0 {name=p283 sig_type=std_logic lab=dump}
N 920 600 920 600 {lab=s32_2n}
C {devices/lab_pin.sym} 920 600 1 0 {name=p284 sig_type=std_logic lab=s32_2n}
N 960 630 960 630 {lab=w32_2}
C {devices/lab_pin.sym} 960 630 0 0 {name=p285 sig_type=std_logic lab=w32_2}
N 960 600 960 600 {lab=vss}
C {devices/lab_pin.sym} 960 600 0 0 {name=p286 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 800 0 0 {name=xa32_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 780 140 780 {lab=b3}
C {devices/lab_pin.sym} 140 780 0 0 {name=p287 sig_type=std_logic lab=b3}
N 140 820 140 820 {lab=ref_32}
C {devices/lab_pin.sym} 140 820 0 0 {name=p288 sig_type=std_logic lab=ref_32}
N 260 800 260 800 {lab=s32_3}
C {devices/lab_pin.sym} 260 800 0 0 {name=p289 sig_type=std_logic lab=s32_3}
C {sg13g2_inv_4.sym} 400 800 0 0 {name=xi32_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 800 360 800 {lab=s32_3}
C {devices/lab_pin.sym} 360 800 0 0 {name=p290 sig_type=std_logic lab=s32_3}
N 440 800 440 800 {lab=s32_3n}
C {devices/lab_pin.sym} 440 800 0 0 {name=p291 sig_type=std_logic lab=s32_3n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 800 0 0 {name=ms32_3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 770 640 770 {lab=n32_3}
C {devices/lab_pin.sym} 640 770 0 0 {name=p292 sig_type=std_logic lab=n32_3}
N 600 800 600 800 {lab=vg32}
C {devices/lab_pin.sym} 600 800 1 0 {name=p293 sig_type=std_logic lab=vg32}
N 640 830 640 830 {lab=vss}
C {devices/lab_pin.sym} 640 830 0 0 {name=p294 sig_type=std_logic lab=vss}
N 640 800 640 800 {lab=vss}
C {devices/lab_pin.sym} 640 800 0 0 {name=p295 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 800 0 0 {name=mc32_3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 770 800 770 {lab=w32_3}
C {devices/lab_pin.sym} 800 770 0 0 {name=p296 sig_type=std_logic lab=w32_3}
N 760 800 760 800 {lab=vcas}
C {devices/lab_pin.sym} 760 800 1 0 {name=p297 sig_type=std_logic lab=vcas}
N 800 830 800 830 {lab=n32_3}
C {devices/lab_pin.sym} 800 830 0 0 {name=p298 sig_type=std_logic lab=n32_3}
N 800 800 800 800 {lab=vss}
C {devices/lab_pin.sym} 800 800 0 0 {name=p299 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 760 0 0 {name=mo32_3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 730 960 730 {lab=out}
C {devices/lab_pin.sym} 960 730 0 0 {name=p300 sig_type=std_logic lab=out}
N 920 760 920 760 {lab=s32_3}
C {devices/lab_pin.sym} 920 760 1 0 {name=p301 sig_type=std_logic lab=s32_3}
N 960 790 960 790 {lab=w32_3}
C {devices/lab_pin.sym} 960 790 0 0 {name=p302 sig_type=std_logic lab=w32_3}
N 960 760 960 760 {lab=vss}
C {devices/lab_pin.sym} 960 760 0 0 {name=p303 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 840 0 0 {name=md32_3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 810 960 810 {lab=dump}
C {devices/lab_pin.sym} 960 810 0 0 {name=p304 sig_type=std_logic lab=dump}
N 920 840 920 840 {lab=s32_3n}
C {devices/lab_pin.sym} 920 840 1 0 {name=p305 sig_type=std_logic lab=s32_3n}
N 960 870 960 870 {lab=w32_3}
C {devices/lab_pin.sym} 960 870 0 0 {name=p306 sig_type=std_logic lab=w32_3}
N 960 840 960 840 {lab=vss}
C {devices/lab_pin.sym} 960 840 0 0 {name=p307 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1040 0 0 {name=xa32_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1020 140 1020 {lab=b4}
C {devices/lab_pin.sym} 140 1020 0 0 {name=p308 sig_type=std_logic lab=b4}
N 140 1060 140 1060 {lab=ref_32}
C {devices/lab_pin.sym} 140 1060 0 0 {name=p309 sig_type=std_logic lab=ref_32}
N 260 1040 260 1040 {lab=s32_4}
C {devices/lab_pin.sym} 260 1040 0 0 {name=p310 sig_type=std_logic lab=s32_4}
C {sg13g2_inv_4.sym} 400 1040 0 0 {name=xi32_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1040 360 1040 {lab=s32_4}
C {devices/lab_pin.sym} 360 1040 0 0 {name=p311 sig_type=std_logic lab=s32_4}
N 440 1040 440 1040 {lab=s32_4n}
C {devices/lab_pin.sym} 440 1040 0 0 {name=p312 sig_type=std_logic lab=s32_4n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 1040 0 0 {name=ms32_4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 1010 640 1010 {lab=n32_4}
C {devices/lab_pin.sym} 640 1010 0 0 {name=p313 sig_type=std_logic lab=n32_4}
N 600 1040 600 1040 {lab=vg32}
C {devices/lab_pin.sym} 600 1040 1 0 {name=p314 sig_type=std_logic lab=vg32}
N 640 1070 640 1070 {lab=vss}
C {devices/lab_pin.sym} 640 1070 0 0 {name=p315 sig_type=std_logic lab=vss}
N 640 1040 640 1040 {lab=vss}
C {devices/lab_pin.sym} 640 1040 0 0 {name=p316 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 1040 0 0 {name=mc32_4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 1010 800 1010 {lab=w32_4}
C {devices/lab_pin.sym} 800 1010 0 0 {name=p317 sig_type=std_logic lab=w32_4}
N 760 1040 760 1040 {lab=vcas}
C {devices/lab_pin.sym} 760 1040 1 0 {name=p318 sig_type=std_logic lab=vcas}
N 800 1070 800 1070 {lab=n32_4}
C {devices/lab_pin.sym} 800 1070 0 0 {name=p319 sig_type=std_logic lab=n32_4}
N 800 1040 800 1040 {lab=vss}
C {devices/lab_pin.sym} 800 1040 0 0 {name=p320 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1000 0 0 {name=mo32_4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 970 960 970 {lab=out}
C {devices/lab_pin.sym} 960 970 0 0 {name=p321 sig_type=std_logic lab=out}
N 920 1000 920 1000 {lab=s32_4}
C {devices/lab_pin.sym} 920 1000 1 0 {name=p322 sig_type=std_logic lab=s32_4}
N 960 1030 960 1030 {lab=w32_4}
C {devices/lab_pin.sym} 960 1030 0 0 {name=p323 sig_type=std_logic lab=w32_4}
N 960 1000 960 1000 {lab=vss}
C {devices/lab_pin.sym} 960 1000 0 0 {name=p324 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1080 0 0 {name=md32_4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1050 960 1050 {lab=dump}
C {devices/lab_pin.sym} 960 1050 0 0 {name=p325 sig_type=std_logic lab=dump}
N 920 1080 920 1080 {lab=s32_4n}
C {devices/lab_pin.sym} 920 1080 1 0 {name=p326 sig_type=std_logic lab=s32_4n}
N 960 1110 960 1110 {lab=w32_4}
C {devices/lab_pin.sym} 960 1110 0 0 {name=p327 sig_type=std_logic lab=w32_4}
N 960 1080 960 1080 {lab=vss}
C {devices/lab_pin.sym} 960 1080 0 0 {name=p328 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1280 0 0 {name=xa32_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1260 140 1260 {lab=b5}
C {devices/lab_pin.sym} 140 1260 0 0 {name=p329 sig_type=std_logic lab=b5}
N 140 1300 140 1300 {lab=ref_32}
C {devices/lab_pin.sym} 140 1300 0 0 {name=p330 sig_type=std_logic lab=ref_32}
N 260 1280 260 1280 {lab=s32_5}
C {devices/lab_pin.sym} 260 1280 0 0 {name=p331 sig_type=std_logic lab=s32_5}
C {sg13g2_inv_4.sym} 400 1280 0 0 {name=xi32_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1280 360 1280 {lab=s32_5}
C {devices/lab_pin.sym} 360 1280 0 0 {name=p332 sig_type=std_logic lab=s32_5}
N 440 1280 440 1280 {lab=s32_5n}
C {devices/lab_pin.sym} 440 1280 0 0 {name=p333 sig_type=std_logic lab=s32_5n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 1280 0 0 {name=ms32_5
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 1250 640 1250 {lab=n32_5}
C {devices/lab_pin.sym} 640 1250 0 0 {name=p334 sig_type=std_logic lab=n32_5}
N 600 1280 600 1280 {lab=vg32}
C {devices/lab_pin.sym} 600 1280 1 0 {name=p335 sig_type=std_logic lab=vg32}
N 640 1310 640 1310 {lab=vss}
C {devices/lab_pin.sym} 640 1310 0 0 {name=p336 sig_type=std_logic lab=vss}
N 640 1280 640 1280 {lab=vss}
C {devices/lab_pin.sym} 640 1280 0 0 {name=p337 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 1280 0 0 {name=mc32_5
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 1250 800 1250 {lab=w32_5}
C {devices/lab_pin.sym} 800 1250 0 0 {name=p338 sig_type=std_logic lab=w32_5}
N 760 1280 760 1280 {lab=vcas}
C {devices/lab_pin.sym} 760 1280 1 0 {name=p339 sig_type=std_logic lab=vcas}
N 800 1310 800 1310 {lab=n32_5}
C {devices/lab_pin.sym} 800 1310 0 0 {name=p340 sig_type=std_logic lab=n32_5}
N 800 1280 800 1280 {lab=vss}
C {devices/lab_pin.sym} 800 1280 0 0 {name=p341 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1240 0 0 {name=mo32_5
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1210 960 1210 {lab=out}
C {devices/lab_pin.sym} 960 1210 0 0 {name=p342 sig_type=std_logic lab=out}
N 920 1240 920 1240 {lab=s32_5}
C {devices/lab_pin.sym} 920 1240 1 0 {name=p343 sig_type=std_logic lab=s32_5}
N 960 1270 960 1270 {lab=w32_5}
C {devices/lab_pin.sym} 960 1270 0 0 {name=p344 sig_type=std_logic lab=w32_5}
N 960 1240 960 1240 {lab=vss}
C {devices/lab_pin.sym} 960 1240 0 0 {name=p345 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1320 0 0 {name=md32_5
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1290 960 1290 {lab=dump}
C {devices/lab_pin.sym} 960 1290 0 0 {name=p346 sig_type=std_logic lab=dump}
N 920 1320 920 1320 {lab=s32_5n}
C {devices/lab_pin.sym} 920 1320 1 0 {name=p347 sig_type=std_logic lab=s32_5n}
N 960 1350 960 1350 {lab=w32_5}
C {devices/lab_pin.sym} 960 1350 0 0 {name=p348 sig_type=std_logic lab=w32_5}
N 960 1320 960 1320 {lab=vss}
C {devices/lab_pin.sym} 960 1320 0 0 {name=p349 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1520 0 0 {name=xa32_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1500 140 1500 {lab=b6}
C {devices/lab_pin.sym} 140 1500 0 0 {name=p350 sig_type=std_logic lab=b6}
N 140 1540 140 1540 {lab=ref_32}
C {devices/lab_pin.sym} 140 1540 0 0 {name=p351 sig_type=std_logic lab=ref_32}
N 260 1520 260 1520 {lab=s32_6}
C {devices/lab_pin.sym} 260 1520 0 0 {name=p352 sig_type=std_logic lab=s32_6}
C {sg13g2_inv_8.sym} 400 1520 0 0 {name=xi32_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1520 360 1520 {lab=s32_6}
C {devices/lab_pin.sym} 360 1520 0 0 {name=p353 sig_type=std_logic lab=s32_6}
N 440 1520 440 1520 {lab=s32_6n}
C {devices/lab_pin.sym} 440 1520 0 0 {name=p354 sig_type=std_logic lab=s32_6n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 1520 0 0 {name=ms32_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 1490 640 1490 {lab=n32_6}
C {devices/lab_pin.sym} 640 1490 0 0 {name=p355 sig_type=std_logic lab=n32_6}
N 600 1520 600 1520 {lab=vg32}
C {devices/lab_pin.sym} 600 1520 1 0 {name=p356 sig_type=std_logic lab=vg32}
N 640 1550 640 1550 {lab=vss}
C {devices/lab_pin.sym} 640 1550 0 0 {name=p357 sig_type=std_logic lab=vss}
N 640 1520 640 1520 {lab=vss}
C {devices/lab_pin.sym} 640 1520 0 0 {name=p358 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 1520 0 0 {name=mc32_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 1490 800 1490 {lab=w32_6}
C {devices/lab_pin.sym} 800 1490 0 0 {name=p359 sig_type=std_logic lab=w32_6}
N 760 1520 760 1520 {lab=vcas}
C {devices/lab_pin.sym} 760 1520 1 0 {name=p360 sig_type=std_logic lab=vcas}
N 800 1550 800 1550 {lab=n32_6}
C {devices/lab_pin.sym} 800 1550 0 0 {name=p361 sig_type=std_logic lab=n32_6}
N 800 1520 800 1520 {lab=vss}
C {devices/lab_pin.sym} 800 1520 0 0 {name=p362 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1480 0 0 {name=mo32_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1450 960 1450 {lab=out}
C {devices/lab_pin.sym} 960 1450 0 0 {name=p363 sig_type=std_logic lab=out}
N 920 1480 920 1480 {lab=s32_6}
C {devices/lab_pin.sym} 920 1480 1 0 {name=p364 sig_type=std_logic lab=s32_6}
N 960 1510 960 1510 {lab=w32_6}
C {devices/lab_pin.sym} 960 1510 0 0 {name=p365 sig_type=std_logic lab=w32_6}
N 960 1480 960 1480 {lab=vss}
C {devices/lab_pin.sym} 960 1480 0 0 {name=p366 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1560 0 0 {name=md32_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1530 960 1530 {lab=dump}
C {devices/lab_pin.sym} 960 1530 0 0 {name=p367 sig_type=std_logic lab=dump}
N 920 1560 920 1560 {lab=s32_6n}
C {devices/lab_pin.sym} 920 1560 1 0 {name=p368 sig_type=std_logic lab=s32_6n}
N 960 1590 960 1590 {lab=w32_6}
C {devices/lab_pin.sym} 960 1590 0 0 {name=p369 sig_type=std_logic lab=w32_6}
N 960 1560 960 1560 {lab=vss}
C {devices/lab_pin.sym} 960 1560 0 0 {name=p370 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1760 0 0 {name=xa32_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1740 140 1740 {lab=b7}
C {devices/lab_pin.sym} 140 1740 0 0 {name=p371 sig_type=std_logic lab=b7}
N 140 1780 140 1780 {lab=ref_32}
C {devices/lab_pin.sym} 140 1780 0 0 {name=p372 sig_type=std_logic lab=ref_32}
N 260 1760 260 1760 {lab=s32_7}
C {devices/lab_pin.sym} 260 1760 0 0 {name=p373 sig_type=std_logic lab=s32_7}
C {sg13g2_inv_8.sym} 400 1760 0 0 {name=xi32_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1760 360 1760 {lab=s32_7}
C {devices/lab_pin.sym} 360 1760 0 0 {name=p374 sig_type=std_logic lab=s32_7}
N 440 1760 440 1760 {lab=s32_7n}
C {devices/lab_pin.sym} 440 1760 0 0 {name=p375 sig_type=std_logic lab=s32_7n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 1760 0 0 {name=ms32_7
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 1730 640 1730 {lab=n32_7}
C {devices/lab_pin.sym} 640 1730 0 0 {name=p376 sig_type=std_logic lab=n32_7}
N 600 1760 600 1760 {lab=vg32}
C {devices/lab_pin.sym} 600 1760 1 0 {name=p377 sig_type=std_logic lab=vg32}
N 640 1790 640 1790 {lab=vss}
C {devices/lab_pin.sym} 640 1790 0 0 {name=p378 sig_type=std_logic lab=vss}
N 640 1760 640 1760 {lab=vss}
C {devices/lab_pin.sym} 640 1760 0 0 {name=p379 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 1760 0 0 {name=mc32_7
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 1730 800 1730 {lab=w32_7}
C {devices/lab_pin.sym} 800 1730 0 0 {name=p380 sig_type=std_logic lab=w32_7}
N 760 1760 760 1760 {lab=vcas}
C {devices/lab_pin.sym} 760 1760 1 0 {name=p381 sig_type=std_logic lab=vcas}
N 800 1790 800 1790 {lab=n32_7}
C {devices/lab_pin.sym} 800 1790 0 0 {name=p382 sig_type=std_logic lab=n32_7}
N 800 1760 800 1760 {lab=vss}
C {devices/lab_pin.sym} 800 1760 0 0 {name=p383 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1720 0 0 {name=mo32_7
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1690 960 1690 {lab=out}
C {devices/lab_pin.sym} 960 1690 0 0 {name=p384 sig_type=std_logic lab=out}
N 920 1720 920 1720 {lab=s32_7}
C {devices/lab_pin.sym} 920 1720 1 0 {name=p385 sig_type=std_logic lab=s32_7}
N 960 1750 960 1750 {lab=w32_7}
C {devices/lab_pin.sym} 960 1750 0 0 {name=p386 sig_type=std_logic lab=w32_7}
N 960 1720 960 1720 {lab=vss}
C {devices/lab_pin.sym} 960 1720 0 0 {name=p387 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1800 0 0 {name=md32_7
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1770 960 1770 {lab=dump}
C {devices/lab_pin.sym} 960 1770 0 0 {name=p388 sig_type=std_logic lab=dump}
N 920 1800 920 1800 {lab=s32_7n}
C {devices/lab_pin.sym} 920 1800 1 0 {name=p389 sig_type=std_logic lab=s32_7n}
N 960 1830 960 1830 {lab=w32_7}
C {devices/lab_pin.sym} 960 1830 0 0 {name=p390 sig_type=std_logic lab=w32_7}
N 960 1800 960 1800 {lab=vss}
C {devices/lab_pin.sym} 960 1800 0 0 {name=p391 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2000 0 0 {name=xa32_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1980 140 1980 {lab=b8}
C {devices/lab_pin.sym} 140 1980 0 0 {name=p392 sig_type=std_logic lab=b8}
N 140 2020 140 2020 {lab=ref_32}
C {devices/lab_pin.sym} 140 2020 0 0 {name=p393 sig_type=std_logic lab=ref_32}
N 260 2000 260 2000 {lab=s32_8}
C {devices/lab_pin.sym} 260 2000 0 0 {name=p394 sig_type=std_logic lab=s32_8}
C {sg13g2_inv_8.sym} 400 2000 0 0 {name=xi32_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2000 360 2000 {lab=s32_8}
C {devices/lab_pin.sym} 360 2000 0 0 {name=p395 sig_type=std_logic lab=s32_8}
N 440 2000 440 2000 {lab=s32_8n}
C {devices/lab_pin.sym} 440 2000 0 0 {name=p396 sig_type=std_logic lab=s32_8n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 2000 0 0 {name=ms32_8
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 1970 640 1970 {lab=n32_8}
C {devices/lab_pin.sym} 640 1970 0 0 {name=p397 sig_type=std_logic lab=n32_8}
N 600 2000 600 2000 {lab=vg32}
C {devices/lab_pin.sym} 600 2000 1 0 {name=p398 sig_type=std_logic lab=vg32}
N 640 2030 640 2030 {lab=vss}
C {devices/lab_pin.sym} 640 2030 0 0 {name=p399 sig_type=std_logic lab=vss}
N 640 2000 640 2000 {lab=vss}
C {devices/lab_pin.sym} 640 2000 0 0 {name=p400 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 2000 0 0 {name=mc32_8
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 1970 800 1970 {lab=w32_8}
C {devices/lab_pin.sym} 800 1970 0 0 {name=p401 sig_type=std_logic lab=w32_8}
N 760 2000 760 2000 {lab=vcas}
C {devices/lab_pin.sym} 760 2000 1 0 {name=p402 sig_type=std_logic lab=vcas}
N 800 2030 800 2030 {lab=n32_8}
C {devices/lab_pin.sym} 800 2030 0 0 {name=p403 sig_type=std_logic lab=n32_8}
N 800 2000 800 2000 {lab=vss}
C {devices/lab_pin.sym} 800 2000 0 0 {name=p404 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 1960 0 0 {name=mo32_8
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 1930 960 1930 {lab=out}
C {devices/lab_pin.sym} 960 1930 0 0 {name=p405 sig_type=std_logic lab=out}
N 920 1960 920 1960 {lab=s32_8}
C {devices/lab_pin.sym} 920 1960 1 0 {name=p406 sig_type=std_logic lab=s32_8}
N 960 1990 960 1990 {lab=w32_8}
C {devices/lab_pin.sym} 960 1990 0 0 {name=p407 sig_type=std_logic lab=w32_8}
N 960 1960 960 1960 {lab=vss}
C {devices/lab_pin.sym} 960 1960 0 0 {name=p408 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2040 0 0 {name=md32_8
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2010 960 2010 {lab=dump}
C {devices/lab_pin.sym} 960 2010 0 0 {name=p409 sig_type=std_logic lab=dump}
N 920 2040 920 2040 {lab=s32_8n}
C {devices/lab_pin.sym} 920 2040 1 0 {name=p410 sig_type=std_logic lab=s32_8n}
N 960 2070 960 2070 {lab=w32_8}
C {devices/lab_pin.sym} 960 2070 0 0 {name=p411 sig_type=std_logic lab=w32_8}
N 960 2040 960 2040 {lab=vss}
C {devices/lab_pin.sym} 960 2040 0 0 {name=p412 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2240 0 0 {name=xa32_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2220 140 2220 {lab=b9}
C {devices/lab_pin.sym} 140 2220 0 0 {name=p413 sig_type=std_logic lab=b9}
N 140 2260 140 2260 {lab=ref_32}
C {devices/lab_pin.sym} 140 2260 0 0 {name=p414 sig_type=std_logic lab=ref_32}
N 260 2240 260 2240 {lab=s32_9}
C {devices/lab_pin.sym} 260 2240 0 0 {name=p415 sig_type=std_logic lab=s32_9}
C {sg13g2_inv_8.sym} 400 2240 0 0 {name=xi32_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2240 360 2240 {lab=s32_9}
C {devices/lab_pin.sym} 360 2240 0 0 {name=p416 sig_type=std_logic lab=s32_9}
N 440 2240 440 2240 {lab=s32_9n}
C {devices/lab_pin.sym} 440 2240 0 0 {name=p417 sig_type=std_logic lab=s32_9n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 2240 0 0 {name=ms32_9
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 2210 640 2210 {lab=n32_9}
C {devices/lab_pin.sym} 640 2210 0 0 {name=p418 sig_type=std_logic lab=n32_9}
N 600 2240 600 2240 {lab=vg32}
C {devices/lab_pin.sym} 600 2240 1 0 {name=p419 sig_type=std_logic lab=vg32}
N 640 2270 640 2270 {lab=vss}
C {devices/lab_pin.sym} 640 2270 0 0 {name=p420 sig_type=std_logic lab=vss}
N 640 2240 640 2240 {lab=vss}
C {devices/lab_pin.sym} 640 2240 0 0 {name=p421 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 2240 0 0 {name=mc32_9
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 2210 800 2210 {lab=w32_9}
C {devices/lab_pin.sym} 800 2210 0 0 {name=p422 sig_type=std_logic lab=w32_9}
N 760 2240 760 2240 {lab=vcas}
C {devices/lab_pin.sym} 760 2240 1 0 {name=p423 sig_type=std_logic lab=vcas}
N 800 2270 800 2270 {lab=n32_9}
C {devices/lab_pin.sym} 800 2270 0 0 {name=p424 sig_type=std_logic lab=n32_9}
N 800 2240 800 2240 {lab=vss}
C {devices/lab_pin.sym} 800 2240 0 0 {name=p425 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2200 0 0 {name=mo32_9
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2170 960 2170 {lab=out}
C {devices/lab_pin.sym} 960 2170 0 0 {name=p426 sig_type=std_logic lab=out}
N 920 2200 920 2200 {lab=s32_9}
C {devices/lab_pin.sym} 920 2200 1 0 {name=p427 sig_type=std_logic lab=s32_9}
N 960 2230 960 2230 {lab=w32_9}
C {devices/lab_pin.sym} 960 2230 0 0 {name=p428 sig_type=std_logic lab=w32_9}
N 960 2200 960 2200 {lab=vss}
C {devices/lab_pin.sym} 960 2200 0 0 {name=p429 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2280 0 0 {name=md32_9
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2250 960 2250 {lab=dump}
C {devices/lab_pin.sym} 960 2250 0 0 {name=p430 sig_type=std_logic lab=dump}
N 920 2280 920 2280 {lab=s32_9n}
C {devices/lab_pin.sym} 920 2280 1 0 {name=p431 sig_type=std_logic lab=s32_9n}
N 960 2310 960 2310 {lab=w32_9}
C {devices/lab_pin.sym} 960 2310 0 0 {name=p432 sig_type=std_logic lab=w32_9}
N 960 2280 960 2280 {lab=vss}
C {devices/lab_pin.sym} 960 2280 0 0 {name=p433 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2480 0 0 {name=xa32_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2460 140 2460 {lab=b10}
C {devices/lab_pin.sym} 140 2460 0 0 {name=p434 sig_type=std_logic lab=b10}
N 140 2500 140 2500 {lab=ref_32}
C {devices/lab_pin.sym} 140 2500 0 0 {name=p435 sig_type=std_logic lab=ref_32}
N 260 2480 260 2480 {lab=s32_10}
C {devices/lab_pin.sym} 260 2480 0 0 {name=p436 sig_type=std_logic lab=s32_10}
C {sg13g2_inv_8.sym} 400 2480 0 0 {name=xi32_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2480 360 2480 {lab=s32_10}
C {devices/lab_pin.sym} 360 2480 0 0 {name=p437 sig_type=std_logic lab=s32_10}
N 440 2480 440 2480 {lab=s32_10n}
C {devices/lab_pin.sym} 440 2480 0 0 {name=p438 sig_type=std_logic lab=s32_10n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 2480 0 0 {name=ms32_10
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 2450 640 2450 {lab=n32_10}
C {devices/lab_pin.sym} 640 2450 0 0 {name=p439 sig_type=std_logic lab=n32_10}
N 600 2480 600 2480 {lab=vg32}
C {devices/lab_pin.sym} 600 2480 1 0 {name=p440 sig_type=std_logic lab=vg32}
N 640 2510 640 2510 {lab=vss}
C {devices/lab_pin.sym} 640 2510 0 0 {name=p441 sig_type=std_logic lab=vss}
N 640 2480 640 2480 {lab=vss}
C {devices/lab_pin.sym} 640 2480 0 0 {name=p442 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 2480 0 0 {name=mc32_10
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 2450 800 2450 {lab=w32_10}
C {devices/lab_pin.sym} 800 2450 0 0 {name=p443 sig_type=std_logic lab=w32_10}
N 760 2480 760 2480 {lab=vcas}
C {devices/lab_pin.sym} 760 2480 1 0 {name=p444 sig_type=std_logic lab=vcas}
N 800 2510 800 2510 {lab=n32_10}
C {devices/lab_pin.sym} 800 2510 0 0 {name=p445 sig_type=std_logic lab=n32_10}
N 800 2480 800 2480 {lab=vss}
C {devices/lab_pin.sym} 800 2480 0 0 {name=p446 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2440 0 0 {name=mo32_10
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2410 960 2410 {lab=out}
C {devices/lab_pin.sym} 960 2410 0 0 {name=p447 sig_type=std_logic lab=out}
N 920 2440 920 2440 {lab=s32_10}
C {devices/lab_pin.sym} 920 2440 1 0 {name=p448 sig_type=std_logic lab=s32_10}
N 960 2470 960 2470 {lab=w32_10}
C {devices/lab_pin.sym} 960 2470 0 0 {name=p449 sig_type=std_logic lab=w32_10}
N 960 2440 960 2440 {lab=vss}
C {devices/lab_pin.sym} 960 2440 0 0 {name=p450 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2520 0 0 {name=md32_10
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2490 960 2490 {lab=dump}
C {devices/lab_pin.sym} 960 2490 0 0 {name=p451 sig_type=std_logic lab=dump}
N 920 2520 920 2520 {lab=s32_10n}
C {devices/lab_pin.sym} 920 2520 1 0 {name=p452 sig_type=std_logic lab=s32_10n}
N 960 2550 960 2550 {lab=w32_10}
C {devices/lab_pin.sym} 960 2550 0 0 {name=p453 sig_type=std_logic lab=w32_10}
N 960 2520 960 2520 {lab=vss}
C {devices/lab_pin.sym} 960 2520 0 0 {name=p454 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2720 0 0 {name=xa32_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2700 140 2700 {lab=b11}
C {devices/lab_pin.sym} 140 2700 0 0 {name=p455 sig_type=std_logic lab=b11}
N 140 2740 140 2740 {lab=ref_32}
C {devices/lab_pin.sym} 140 2740 0 0 {name=p456 sig_type=std_logic lab=ref_32}
N 260 2720 260 2720 {lab=s32_11}
C {devices/lab_pin.sym} 260 2720 0 0 {name=p457 sig_type=std_logic lab=s32_11}
C {sg13g2_inv_8.sym} 400 2720 0 0 {name=xi32_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2720 360 2720 {lab=s32_11}
C {devices/lab_pin.sym} 360 2720 0 0 {name=p458 sig_type=std_logic lab=s32_11}
N 440 2720 440 2720 {lab=s32_11n}
C {devices/lab_pin.sym} 440 2720 0 0 {name=p459 sig_type=std_logic lab=s32_11n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 2720 0 0 {name=ms32_11
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 2690 640 2690 {lab=n32_11}
C {devices/lab_pin.sym} 640 2690 0 0 {name=p460 sig_type=std_logic lab=n32_11}
N 600 2720 600 2720 {lab=vg32}
C {devices/lab_pin.sym} 600 2720 1 0 {name=p461 sig_type=std_logic lab=vg32}
N 640 2750 640 2750 {lab=vss}
C {devices/lab_pin.sym} 640 2750 0 0 {name=p462 sig_type=std_logic lab=vss}
N 640 2720 640 2720 {lab=vss}
C {devices/lab_pin.sym} 640 2720 0 0 {name=p463 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 2720 0 0 {name=mc32_11
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 2690 800 2690 {lab=w32_11}
C {devices/lab_pin.sym} 800 2690 0 0 {name=p464 sig_type=std_logic lab=w32_11}
N 760 2720 760 2720 {lab=vcas}
C {devices/lab_pin.sym} 760 2720 1 0 {name=p465 sig_type=std_logic lab=vcas}
N 800 2750 800 2750 {lab=n32_11}
C {devices/lab_pin.sym} 800 2750 0 0 {name=p466 sig_type=std_logic lab=n32_11}
N 800 2720 800 2720 {lab=vss}
C {devices/lab_pin.sym} 800 2720 0 0 {name=p467 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2680 0 0 {name=mo32_11
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2650 960 2650 {lab=out}
C {devices/lab_pin.sym} 960 2650 0 0 {name=p468 sig_type=std_logic lab=out}
N 920 2680 920 2680 {lab=s32_11}
C {devices/lab_pin.sym} 920 2680 1 0 {name=p469 sig_type=std_logic lab=s32_11}
N 960 2710 960 2710 {lab=w32_11}
C {devices/lab_pin.sym} 960 2710 0 0 {name=p470 sig_type=std_logic lab=w32_11}
N 960 2680 960 2680 {lab=vss}
C {devices/lab_pin.sym} 960 2680 0 0 {name=p471 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2760 0 0 {name=md32_11
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2730 960 2730 {lab=dump}
C {devices/lab_pin.sym} 960 2730 0 0 {name=p472 sig_type=std_logic lab=dump}
N 920 2760 920 2760 {lab=s32_11n}
C {devices/lab_pin.sym} 920 2760 1 0 {name=p473 sig_type=std_logic lab=s32_11n}
N 960 2790 960 2790 {lab=w32_11}
C {devices/lab_pin.sym} 960 2790 0 0 {name=p474 sig_type=std_logic lab=w32_11}
N 960 2760 960 2760 {lab=vss}
C {devices/lab_pin.sym} 960 2760 0 0 {name=p475 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2960 0 0 {name=xa32_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2940 140 2940 {lab=b12}
C {devices/lab_pin.sym} 140 2940 0 0 {name=p476 sig_type=std_logic lab=b12}
N 140 2980 140 2980 {lab=ref_32}
C {devices/lab_pin.sym} 140 2980 0 0 {name=p477 sig_type=std_logic lab=ref_32}
N 260 2960 260 2960 {lab=s32_12}
C {devices/lab_pin.sym} 260 2960 0 0 {name=p478 sig_type=std_logic lab=s32_12}
C {sg13g2_inv_16.sym} 400 2960 0 0 {name=xi32_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2960 360 2960 {lab=s32_12}
C {devices/lab_pin.sym} 360 2960 0 0 {name=p479 sig_type=std_logic lab=s32_12}
N 440 2960 440 2960 {lab=s32_12n}
C {devices/lab_pin.sym} 440 2960 0 0 {name=p480 sig_type=std_logic lab=s32_12n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 2960 0 0 {name=ms32_12
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 2930 640 2930 {lab=n32_12}
C {devices/lab_pin.sym} 640 2930 0 0 {name=p481 sig_type=std_logic lab=n32_12}
N 600 2960 600 2960 {lab=vg32}
C {devices/lab_pin.sym} 600 2960 1 0 {name=p482 sig_type=std_logic lab=vg32}
N 640 2990 640 2990 {lab=vss}
C {devices/lab_pin.sym} 640 2990 0 0 {name=p483 sig_type=std_logic lab=vss}
N 640 2960 640 2960 {lab=vss}
C {devices/lab_pin.sym} 640 2960 0 0 {name=p484 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 2960 0 0 {name=mc32_12
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 2930 800 2930 {lab=w32_12}
C {devices/lab_pin.sym} 800 2930 0 0 {name=p485 sig_type=std_logic lab=w32_12}
N 760 2960 760 2960 {lab=vcas}
C {devices/lab_pin.sym} 760 2960 1 0 {name=p486 sig_type=std_logic lab=vcas}
N 800 2990 800 2990 {lab=n32_12}
C {devices/lab_pin.sym} 800 2990 0 0 {name=p487 sig_type=std_logic lab=n32_12}
N 800 2960 800 2960 {lab=vss}
C {devices/lab_pin.sym} 800 2960 0 0 {name=p488 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 2920 0 0 {name=mo32_12
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2890 960 2890 {lab=out}
C {devices/lab_pin.sym} 960 2890 0 0 {name=p489 sig_type=std_logic lab=out}
N 920 2920 920 2920 {lab=s32_12}
C {devices/lab_pin.sym} 920 2920 1 0 {name=p490 sig_type=std_logic lab=s32_12}
N 960 2950 960 2950 {lab=w32_12}
C {devices/lab_pin.sym} 960 2950 0 0 {name=p491 sig_type=std_logic lab=w32_12}
N 960 2920 960 2920 {lab=vss}
C {devices/lab_pin.sym} 960 2920 0 0 {name=p492 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3000 0 0 {name=md32_12
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 2970 960 2970 {lab=dump}
C {devices/lab_pin.sym} 960 2970 0 0 {name=p493 sig_type=std_logic lab=dump}
N 920 3000 920 3000 {lab=s32_12n}
C {devices/lab_pin.sym} 920 3000 1 0 {name=p494 sig_type=std_logic lab=s32_12n}
N 960 3030 960 3030 {lab=w32_12}
C {devices/lab_pin.sym} 960 3030 0 0 {name=p495 sig_type=std_logic lab=w32_12}
N 960 3000 960 3000 {lab=vss}
C {devices/lab_pin.sym} 960 3000 0 0 {name=p496 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3200 0 0 {name=xa32_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3180 140 3180 {lab=b13}
C {devices/lab_pin.sym} 140 3180 0 0 {name=p497 sig_type=std_logic lab=b13}
N 140 3220 140 3220 {lab=ref_32}
C {devices/lab_pin.sym} 140 3220 0 0 {name=p498 sig_type=std_logic lab=ref_32}
N 260 3200 260 3200 {lab=s32_13}
C {devices/lab_pin.sym} 260 3200 0 0 {name=p499 sig_type=std_logic lab=s32_13}
C {sg13g2_inv_16.sym} 400 3200 0 0 {name=xi32_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3200 360 3200 {lab=s32_13}
C {devices/lab_pin.sym} 360 3200 0 0 {name=p500 sig_type=std_logic lab=s32_13}
N 440 3200 440 3200 {lab=s32_13n}
C {devices/lab_pin.sym} 440 3200 0 0 {name=p501 sig_type=std_logic lab=s32_13n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 3200 0 0 {name=ms32_13
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 3170 640 3170 {lab=n32_13}
C {devices/lab_pin.sym} 640 3170 0 0 {name=p502 sig_type=std_logic lab=n32_13}
N 600 3200 600 3200 {lab=vg32}
C {devices/lab_pin.sym} 600 3200 1 0 {name=p503 sig_type=std_logic lab=vg32}
N 640 3230 640 3230 {lab=vss}
C {devices/lab_pin.sym} 640 3230 0 0 {name=p504 sig_type=std_logic lab=vss}
N 640 3200 640 3200 {lab=vss}
C {devices/lab_pin.sym} 640 3200 0 0 {name=p505 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 3200 0 0 {name=mc32_13
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 3170 800 3170 {lab=w32_13}
C {devices/lab_pin.sym} 800 3170 0 0 {name=p506 sig_type=std_logic lab=w32_13}
N 760 3200 760 3200 {lab=vcas}
C {devices/lab_pin.sym} 760 3200 1 0 {name=p507 sig_type=std_logic lab=vcas}
N 800 3230 800 3230 {lab=n32_13}
C {devices/lab_pin.sym} 800 3230 0 0 {name=p508 sig_type=std_logic lab=n32_13}
N 800 3200 800 3200 {lab=vss}
C {devices/lab_pin.sym} 800 3200 0 0 {name=p509 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3160 0 0 {name=mo32_13
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3130 960 3130 {lab=out}
C {devices/lab_pin.sym} 960 3130 0 0 {name=p510 sig_type=std_logic lab=out}
N 920 3160 920 3160 {lab=s32_13}
C {devices/lab_pin.sym} 920 3160 1 0 {name=p511 sig_type=std_logic lab=s32_13}
N 960 3190 960 3190 {lab=w32_13}
C {devices/lab_pin.sym} 960 3190 0 0 {name=p512 sig_type=std_logic lab=w32_13}
N 960 3160 960 3160 {lab=vss}
C {devices/lab_pin.sym} 960 3160 0 0 {name=p513 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3240 0 0 {name=md32_13
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3210 960 3210 {lab=dump}
C {devices/lab_pin.sym} 960 3210 0 0 {name=p514 sig_type=std_logic lab=dump}
N 920 3240 920 3240 {lab=s32_13n}
C {devices/lab_pin.sym} 920 3240 1 0 {name=p515 sig_type=std_logic lab=s32_13n}
N 960 3270 960 3270 {lab=w32_13}
C {devices/lab_pin.sym} 960 3270 0 0 {name=p516 sig_type=std_logic lab=w32_13}
N 960 3240 960 3240 {lab=vss}
C {devices/lab_pin.sym} 960 3240 0 0 {name=p517 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3440 0 0 {name=xa32_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3420 140 3420 {lab=b14}
C {devices/lab_pin.sym} 140 3420 0 0 {name=p518 sig_type=std_logic lab=b14}
N 140 3460 140 3460 {lab=ref_32}
C {devices/lab_pin.sym} 140 3460 0 0 {name=p519 sig_type=std_logic lab=ref_32}
N 260 3440 260 3440 {lab=s32_14}
C {devices/lab_pin.sym} 260 3440 0 0 {name=p520 sig_type=std_logic lab=s32_14}
C {sg13g2_inv_16.sym} 400 3440 0 0 {name=xi32_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3440 360 3440 {lab=s32_14}
C {devices/lab_pin.sym} 360 3440 0 0 {name=p521 sig_type=std_logic lab=s32_14}
N 440 3440 440 3440 {lab=s32_14n}
C {devices/lab_pin.sym} 440 3440 0 0 {name=p522 sig_type=std_logic lab=s32_14n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 3440 0 0 {name=ms32_14
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 3410 640 3410 {lab=n32_14}
C {devices/lab_pin.sym} 640 3410 0 0 {name=p523 sig_type=std_logic lab=n32_14}
N 600 3440 600 3440 {lab=vg32}
C {devices/lab_pin.sym} 600 3440 1 0 {name=p524 sig_type=std_logic lab=vg32}
N 640 3470 640 3470 {lab=vss}
C {devices/lab_pin.sym} 640 3470 0 0 {name=p525 sig_type=std_logic lab=vss}
N 640 3440 640 3440 {lab=vss}
C {devices/lab_pin.sym} 640 3440 0 0 {name=p526 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 3440 0 0 {name=mc32_14
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 3410 800 3410 {lab=w32_14}
C {devices/lab_pin.sym} 800 3410 0 0 {name=p527 sig_type=std_logic lab=w32_14}
N 760 3440 760 3440 {lab=vcas}
C {devices/lab_pin.sym} 760 3440 1 0 {name=p528 sig_type=std_logic lab=vcas}
N 800 3470 800 3470 {lab=n32_14}
C {devices/lab_pin.sym} 800 3470 0 0 {name=p529 sig_type=std_logic lab=n32_14}
N 800 3440 800 3440 {lab=vss}
C {devices/lab_pin.sym} 800 3440 0 0 {name=p530 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3400 0 0 {name=mo32_14
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3370 960 3370 {lab=out}
C {devices/lab_pin.sym} 960 3370 0 0 {name=p531 sig_type=std_logic lab=out}
N 920 3400 920 3400 {lab=s32_14}
C {devices/lab_pin.sym} 920 3400 1 0 {name=p532 sig_type=std_logic lab=s32_14}
N 960 3430 960 3430 {lab=w32_14}
C {devices/lab_pin.sym} 960 3430 0 0 {name=p533 sig_type=std_logic lab=w32_14}
N 960 3400 960 3400 {lab=vss}
C {devices/lab_pin.sym} 960 3400 0 0 {name=p534 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3480 0 0 {name=md32_14
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3450 960 3450 {lab=dump}
C {devices/lab_pin.sym} 960 3450 0 0 {name=p535 sig_type=std_logic lab=dump}
N 920 3480 920 3480 {lab=s32_14n}
C {devices/lab_pin.sym} 920 3480 1 0 {name=p536 sig_type=std_logic lab=s32_14n}
N 960 3510 960 3510 {lab=w32_14}
C {devices/lab_pin.sym} 960 3510 0 0 {name=p537 sig_type=std_logic lab=w32_14}
N 960 3480 960 3480 {lab=vss}
C {devices/lab_pin.sym} 960 3480 0 0 {name=p538 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3680 0 0 {name=xa32_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3660 140 3660 {lab=b15}
C {devices/lab_pin.sym} 140 3660 0 0 {name=p539 sig_type=std_logic lab=b15}
N 140 3700 140 3700 {lab=ref_32}
C {devices/lab_pin.sym} 140 3700 0 0 {name=p540 sig_type=std_logic lab=ref_32}
N 260 3680 260 3680 {lab=s32_15}
C {devices/lab_pin.sym} 260 3680 0 0 {name=p541 sig_type=std_logic lab=s32_15}
C {sg13g2_inv_16.sym} 400 3680 0 0 {name=xi32_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3680 360 3680 {lab=s32_15}
C {devices/lab_pin.sym} 360 3680 0 0 {name=p542 sig_type=std_logic lab=s32_15}
N 440 3680 440 3680 {lab=s32_15n}
C {devices/lab_pin.sym} 440 3680 0 0 {name=p543 sig_type=std_logic lab=s32_15n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 3680 0 0 {name=ms32_15
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 3650 640 3650 {lab=n32_15}
C {devices/lab_pin.sym} 640 3650 0 0 {name=p544 sig_type=std_logic lab=n32_15}
N 600 3680 600 3680 {lab=vg32}
C {devices/lab_pin.sym} 600 3680 1 0 {name=p545 sig_type=std_logic lab=vg32}
N 640 3710 640 3710 {lab=vss}
C {devices/lab_pin.sym} 640 3710 0 0 {name=p546 sig_type=std_logic lab=vss}
N 640 3680 640 3680 {lab=vss}
C {devices/lab_pin.sym} 640 3680 0 0 {name=p547 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 3680 0 0 {name=mc32_15
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 3650 800 3650 {lab=w32_15}
C {devices/lab_pin.sym} 800 3650 0 0 {name=p548 sig_type=std_logic lab=w32_15}
N 760 3680 760 3680 {lab=vcas}
C {devices/lab_pin.sym} 760 3680 1 0 {name=p549 sig_type=std_logic lab=vcas}
N 800 3710 800 3710 {lab=n32_15}
C {devices/lab_pin.sym} 800 3710 0 0 {name=p550 sig_type=std_logic lab=n32_15}
N 800 3680 800 3680 {lab=vss}
C {devices/lab_pin.sym} 800 3680 0 0 {name=p551 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3640 0 0 {name=mo32_15
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3610 960 3610 {lab=out}
C {devices/lab_pin.sym} 960 3610 0 0 {name=p552 sig_type=std_logic lab=out}
N 920 3640 920 3640 {lab=s32_15}
C {devices/lab_pin.sym} 920 3640 1 0 {name=p553 sig_type=std_logic lab=s32_15}
N 960 3670 960 3670 {lab=w32_15}
C {devices/lab_pin.sym} 960 3670 0 0 {name=p554 sig_type=std_logic lab=w32_15}
N 960 3640 960 3640 {lab=vss}
C {devices/lab_pin.sym} 960 3640 0 0 {name=p555 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3720 0 0 {name=md32_15
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3690 960 3690 {lab=dump}
C {devices/lab_pin.sym} 960 3690 0 0 {name=p556 sig_type=std_logic lab=dump}
N 920 3720 920 3720 {lab=s32_15n}
C {devices/lab_pin.sym} 920 3720 1 0 {name=p557 sig_type=std_logic lab=s32_15n}
N 960 3750 960 3750 {lab=w32_15}
C {devices/lab_pin.sym} 960 3750 0 0 {name=p558 sig_type=std_logic lab=w32_15}
N 960 3720 960 3720 {lab=vss}
C {devices/lab_pin.sym} 960 3720 0 0 {name=p559 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3920 0 0 {name=xa32_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3900 140 3900 {lab=b16}
C {devices/lab_pin.sym} 140 3900 0 0 {name=p560 sig_type=std_logic lab=b16}
N 140 3940 140 3940 {lab=ref_32}
C {devices/lab_pin.sym} 140 3940 0 0 {name=p561 sig_type=std_logic lab=ref_32}
N 260 3920 260 3920 {lab=s32_16}
C {devices/lab_pin.sym} 260 3920 0 0 {name=p562 sig_type=std_logic lab=s32_16}
C {sg13g2_inv_16.sym} 400 3920 0 0 {name=xi32_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3920 360 3920 {lab=s32_16}
C {devices/lab_pin.sym} 360 3920 0 0 {name=p563 sig_type=std_logic lab=s32_16}
N 440 3920 440 3920 {lab=s32_16n}
C {devices/lab_pin.sym} 440 3920 0 0 {name=p564 sig_type=std_logic lab=s32_16n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 3920 0 0 {name=ms32_16
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 3890 640 3890 {lab=n32_16}
C {devices/lab_pin.sym} 640 3890 0 0 {name=p565 sig_type=std_logic lab=n32_16}
N 600 3920 600 3920 {lab=vg32}
C {devices/lab_pin.sym} 600 3920 1 0 {name=p566 sig_type=std_logic lab=vg32}
N 640 3950 640 3950 {lab=vss}
C {devices/lab_pin.sym} 640 3950 0 0 {name=p567 sig_type=std_logic lab=vss}
N 640 3920 640 3920 {lab=vss}
C {devices/lab_pin.sym} 640 3920 0 0 {name=p568 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 3920 0 0 {name=mc32_16
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 3890 800 3890 {lab=w32_16}
C {devices/lab_pin.sym} 800 3890 0 0 {name=p569 sig_type=std_logic lab=w32_16}
N 760 3920 760 3920 {lab=vcas}
C {devices/lab_pin.sym} 760 3920 1 0 {name=p570 sig_type=std_logic lab=vcas}
N 800 3950 800 3950 {lab=n32_16}
C {devices/lab_pin.sym} 800 3950 0 0 {name=p571 sig_type=std_logic lab=n32_16}
N 800 3920 800 3920 {lab=vss}
C {devices/lab_pin.sym} 800 3920 0 0 {name=p572 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3880 0 0 {name=mo32_16
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3850 960 3850 {lab=out}
C {devices/lab_pin.sym} 960 3850 0 0 {name=p573 sig_type=std_logic lab=out}
N 920 3880 920 3880 {lab=s32_16}
C {devices/lab_pin.sym} 920 3880 1 0 {name=p574 sig_type=std_logic lab=s32_16}
N 960 3910 960 3910 {lab=w32_16}
C {devices/lab_pin.sym} 960 3910 0 0 {name=p575 sig_type=std_logic lab=w32_16}
N 960 3880 960 3880 {lab=vss}
C {devices/lab_pin.sym} 960 3880 0 0 {name=p576 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 3960 0 0 {name=md32_16
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 3930 960 3930 {lab=dump}
C {devices/lab_pin.sym} 960 3930 0 0 {name=p577 sig_type=std_logic lab=dump}
N 920 3960 920 3960 {lab=s32_16n}
C {devices/lab_pin.sym} 920 3960 1 0 {name=p578 sig_type=std_logic lab=s32_16n}
N 960 3990 960 3990 {lab=w32_16}
C {devices/lab_pin.sym} 960 3990 0 0 {name=p579 sig_type=std_logic lab=w32_16}
N 960 3960 960 3960 {lab=vss}
C {devices/lab_pin.sym} 960 3960 0 0 {name=p580 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4160 0 0 {name=xa32_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4140 140 4140 {lab=b17}
C {devices/lab_pin.sym} 140 4140 0 0 {name=p581 sig_type=std_logic lab=b17}
N 140 4180 140 4180 {lab=ref_32}
C {devices/lab_pin.sym} 140 4180 0 0 {name=p582 sig_type=std_logic lab=ref_32}
N 260 4160 260 4160 {lab=s32_17}
C {devices/lab_pin.sym} 260 4160 0 0 {name=p583 sig_type=std_logic lab=s32_17}
C {sg13g2_inv_16.sym} 400 4160 0 0 {name=xi32_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4160 360 4160 {lab=s32_17}
C {devices/lab_pin.sym} 360 4160 0 0 {name=p584 sig_type=std_logic lab=s32_17}
N 440 4160 440 4160 {lab=s32_17n}
C {devices/lab_pin.sym} 440 4160 0 0 {name=p585 sig_type=std_logic lab=s32_17n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 4160 0 0 {name=ms32_17
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 4130 640 4130 {lab=n32_17}
C {devices/lab_pin.sym} 640 4130 0 0 {name=p586 sig_type=std_logic lab=n32_17}
N 600 4160 600 4160 {lab=vg32}
C {devices/lab_pin.sym} 600 4160 1 0 {name=p587 sig_type=std_logic lab=vg32}
N 640 4190 640 4190 {lab=vss}
C {devices/lab_pin.sym} 640 4190 0 0 {name=p588 sig_type=std_logic lab=vss}
N 640 4160 640 4160 {lab=vss}
C {devices/lab_pin.sym} 640 4160 0 0 {name=p589 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 4160 0 0 {name=mc32_17
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 4130 800 4130 {lab=w32_17}
C {devices/lab_pin.sym} 800 4130 0 0 {name=p590 sig_type=std_logic lab=w32_17}
N 760 4160 760 4160 {lab=vcas}
C {devices/lab_pin.sym} 760 4160 1 0 {name=p591 sig_type=std_logic lab=vcas}
N 800 4190 800 4190 {lab=n32_17}
C {devices/lab_pin.sym} 800 4190 0 0 {name=p592 sig_type=std_logic lab=n32_17}
N 800 4160 800 4160 {lab=vss}
C {devices/lab_pin.sym} 800 4160 0 0 {name=p593 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4120 0 0 {name=mo32_17
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4090 960 4090 {lab=out}
C {devices/lab_pin.sym} 960 4090 0 0 {name=p594 sig_type=std_logic lab=out}
N 920 4120 920 4120 {lab=s32_17}
C {devices/lab_pin.sym} 920 4120 1 0 {name=p595 sig_type=std_logic lab=s32_17}
N 960 4150 960 4150 {lab=w32_17}
C {devices/lab_pin.sym} 960 4150 0 0 {name=p596 sig_type=std_logic lab=w32_17}
N 960 4120 960 4120 {lab=vss}
C {devices/lab_pin.sym} 960 4120 0 0 {name=p597 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4200 0 0 {name=md32_17
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4170 960 4170 {lab=dump}
C {devices/lab_pin.sym} 960 4170 0 0 {name=p598 sig_type=std_logic lab=dump}
N 920 4200 920 4200 {lab=s32_17n}
C {devices/lab_pin.sym} 920 4200 1 0 {name=p599 sig_type=std_logic lab=s32_17n}
N 960 4230 960 4230 {lab=w32_17}
C {devices/lab_pin.sym} 960 4230 0 0 {name=p600 sig_type=std_logic lab=w32_17}
N 960 4200 960 4200 {lab=vss}
C {devices/lab_pin.sym} 960 4200 0 0 {name=p601 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4400 0 0 {name=xa32_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4380 140 4380 {lab=b18}
C {devices/lab_pin.sym} 140 4380 0 0 {name=p602 sig_type=std_logic lab=b18}
N 140 4420 140 4420 {lab=ref_32}
C {devices/lab_pin.sym} 140 4420 0 0 {name=p603 sig_type=std_logic lab=ref_32}
N 260 4400 260 4400 {lab=s32_18}
C {devices/lab_pin.sym} 260 4400 0 0 {name=p604 sig_type=std_logic lab=s32_18}
C {sg13g2_inv_16.sym} 400 4400 0 0 {name=xi32_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4400 360 4400 {lab=s32_18}
C {devices/lab_pin.sym} 360 4400 0 0 {name=p605 sig_type=std_logic lab=s32_18}
N 440 4400 440 4400 {lab=s32_18n}
C {devices/lab_pin.sym} 440 4400 0 0 {name=p606 sig_type=std_logic lab=s32_18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 4400 0 0 {name=ms32_18
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 4370 640 4370 {lab=n32_18}
C {devices/lab_pin.sym} 640 4370 0 0 {name=p607 sig_type=std_logic lab=n32_18}
N 600 4400 600 4400 {lab=vg32}
C {devices/lab_pin.sym} 600 4400 1 0 {name=p608 sig_type=std_logic lab=vg32}
N 640 4430 640 4430 {lab=vss}
C {devices/lab_pin.sym} 640 4430 0 0 {name=p609 sig_type=std_logic lab=vss}
N 640 4400 640 4400 {lab=vss}
C {devices/lab_pin.sym} 640 4400 0 0 {name=p610 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 4400 0 0 {name=mc32_18
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 4370 800 4370 {lab=w32_18}
C {devices/lab_pin.sym} 800 4370 0 0 {name=p611 sig_type=std_logic lab=w32_18}
N 760 4400 760 4400 {lab=vcas}
C {devices/lab_pin.sym} 760 4400 1 0 {name=p612 sig_type=std_logic lab=vcas}
N 800 4430 800 4430 {lab=n32_18}
C {devices/lab_pin.sym} 800 4430 0 0 {name=p613 sig_type=std_logic lab=n32_18}
N 800 4400 800 4400 {lab=vss}
C {devices/lab_pin.sym} 800 4400 0 0 {name=p614 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4360 0 0 {name=mo32_18
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4330 960 4330 {lab=out}
C {devices/lab_pin.sym} 960 4330 0 0 {name=p615 sig_type=std_logic lab=out}
N 920 4360 920 4360 {lab=s32_18}
C {devices/lab_pin.sym} 920 4360 1 0 {name=p616 sig_type=std_logic lab=s32_18}
N 960 4390 960 4390 {lab=w32_18}
C {devices/lab_pin.sym} 960 4390 0 0 {name=p617 sig_type=std_logic lab=w32_18}
N 960 4360 960 4360 {lab=vss}
C {devices/lab_pin.sym} 960 4360 0 0 {name=p618 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4440 0 0 {name=md32_18
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4410 960 4410 {lab=dump}
C {devices/lab_pin.sym} 960 4410 0 0 {name=p619 sig_type=std_logic lab=dump}
N 920 4440 920 4440 {lab=s32_18n}
C {devices/lab_pin.sym} 920 4440 1 0 {name=p620 sig_type=std_logic lab=s32_18n}
N 960 4470 960 4470 {lab=w32_18}
C {devices/lab_pin.sym} 960 4470 0 0 {name=p621 sig_type=std_logic lab=w32_18}
N 960 4440 960 4440 {lab=vss}
C {devices/lab_pin.sym} 960 4440 0 0 {name=p622 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4640 0 0 {name=xa32_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4620 140 4620 {lab=b19}
C {devices/lab_pin.sym} 140 4620 0 0 {name=p623 sig_type=std_logic lab=b19}
N 140 4660 140 4660 {lab=ref_32}
C {devices/lab_pin.sym} 140 4660 0 0 {name=p624 sig_type=std_logic lab=ref_32}
N 260 4640 260 4640 {lab=s32_19}
C {devices/lab_pin.sym} 260 4640 0 0 {name=p625 sig_type=std_logic lab=s32_19}
C {sg13g2_inv_8.sym} 400 4640 0 0 {name=xi32_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4640 360 4640 {lab=s32_19}
C {devices/lab_pin.sym} 360 4640 0 0 {name=p626 sig_type=std_logic lab=s32_19}
N 440 4640 440 4640 {lab=s32_19n}
C {devices/lab_pin.sym} 440 4640 0 0 {name=p627 sig_type=std_logic lab=s32_19n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 4640 0 0 {name=ms32_19
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 4610 640 4610 {lab=n32_19}
C {devices/lab_pin.sym} 640 4610 0 0 {name=p628 sig_type=std_logic lab=n32_19}
N 600 4640 600 4640 {lab=vg32}
C {devices/lab_pin.sym} 600 4640 1 0 {name=p629 sig_type=std_logic lab=vg32}
N 640 4670 640 4670 {lab=vss}
C {devices/lab_pin.sym} 640 4670 0 0 {name=p630 sig_type=std_logic lab=vss}
N 640 4640 640 4640 {lab=vss}
C {devices/lab_pin.sym} 640 4640 0 0 {name=p631 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 4640 0 0 {name=mc32_19
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 4610 800 4610 {lab=w32_19}
C {devices/lab_pin.sym} 800 4610 0 0 {name=p632 sig_type=std_logic lab=w32_19}
N 760 4640 760 4640 {lab=vcas}
C {devices/lab_pin.sym} 760 4640 1 0 {name=p633 sig_type=std_logic lab=vcas}
N 800 4670 800 4670 {lab=n32_19}
C {devices/lab_pin.sym} 800 4670 0 0 {name=p634 sig_type=std_logic lab=n32_19}
N 800 4640 800 4640 {lab=vss}
C {devices/lab_pin.sym} 800 4640 0 0 {name=p635 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4600 0 0 {name=mo32_19
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4570 960 4570 {lab=out}
C {devices/lab_pin.sym} 960 4570 0 0 {name=p636 sig_type=std_logic lab=out}
N 920 4600 920 4600 {lab=s32_19}
C {devices/lab_pin.sym} 920 4600 1 0 {name=p637 sig_type=std_logic lab=s32_19}
N 960 4630 960 4630 {lab=w32_19}
C {devices/lab_pin.sym} 960 4630 0 0 {name=p638 sig_type=std_logic lab=w32_19}
N 960 4600 960 4600 {lab=vss}
C {devices/lab_pin.sym} 960 4600 0 0 {name=p639 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4680 0 0 {name=md32_19
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4650 960 4650 {lab=dump}
C {devices/lab_pin.sym} 960 4650 0 0 {name=p640 sig_type=std_logic lab=dump}
N 920 4680 920 4680 {lab=s32_19n}
C {devices/lab_pin.sym} 920 4680 1 0 {name=p641 sig_type=std_logic lab=s32_19n}
N 960 4710 960 4710 {lab=w32_19}
C {devices/lab_pin.sym} 960 4710 0 0 {name=p642 sig_type=std_logic lab=w32_19}
N 960 4680 960 4680 {lab=vss}
C {devices/lab_pin.sym} 960 4680 0 0 {name=p643 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4880 0 0 {name=xa32_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4860 140 4860 {lab=b20}
C {devices/lab_pin.sym} 140 4860 0 0 {name=p644 sig_type=std_logic lab=b20}
N 140 4900 140 4900 {lab=ref_32}
C {devices/lab_pin.sym} 140 4900 0 0 {name=p645 sig_type=std_logic lab=ref_32}
N 260 4880 260 4880 {lab=s32_20}
C {devices/lab_pin.sym} 260 4880 0 0 {name=p646 sig_type=std_logic lab=s32_20}
C {sg13g2_inv_8.sym} 400 4880 0 0 {name=xi32_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4880 360 4880 {lab=s32_20}
C {devices/lab_pin.sym} 360 4880 0 0 {name=p647 sig_type=std_logic lab=s32_20}
N 440 4880 440 4880 {lab=s32_20n}
C {devices/lab_pin.sym} 440 4880 0 0 {name=p648 sig_type=std_logic lab=s32_20n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 4880 0 0 {name=ms32_20
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 4850 640 4850 {lab=n32_20}
C {devices/lab_pin.sym} 640 4850 0 0 {name=p649 sig_type=std_logic lab=n32_20}
N 600 4880 600 4880 {lab=vg32}
C {devices/lab_pin.sym} 600 4880 1 0 {name=p650 sig_type=std_logic lab=vg32}
N 640 4910 640 4910 {lab=vss}
C {devices/lab_pin.sym} 640 4910 0 0 {name=p651 sig_type=std_logic lab=vss}
N 640 4880 640 4880 {lab=vss}
C {devices/lab_pin.sym} 640 4880 0 0 {name=p652 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 4880 0 0 {name=mc32_20
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 4850 800 4850 {lab=w32_20}
C {devices/lab_pin.sym} 800 4850 0 0 {name=p653 sig_type=std_logic lab=w32_20}
N 760 4880 760 4880 {lab=vcas}
C {devices/lab_pin.sym} 760 4880 1 0 {name=p654 sig_type=std_logic lab=vcas}
N 800 4910 800 4910 {lab=n32_20}
C {devices/lab_pin.sym} 800 4910 0 0 {name=p655 sig_type=std_logic lab=n32_20}
N 800 4880 800 4880 {lab=vss}
C {devices/lab_pin.sym} 800 4880 0 0 {name=p656 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4840 0 0 {name=mo32_20
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4810 960 4810 {lab=out}
C {devices/lab_pin.sym} 960 4810 0 0 {name=p657 sig_type=std_logic lab=out}
N 920 4840 920 4840 {lab=s32_20}
C {devices/lab_pin.sym} 920 4840 1 0 {name=p658 sig_type=std_logic lab=s32_20}
N 960 4870 960 4870 {lab=w32_20}
C {devices/lab_pin.sym} 960 4870 0 0 {name=p659 sig_type=std_logic lab=w32_20}
N 960 4840 960 4840 {lab=vss}
C {devices/lab_pin.sym} 960 4840 0 0 {name=p660 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 4920 0 0 {name=md32_20
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 4890 960 4890 {lab=dump}
C {devices/lab_pin.sym} 960 4890 0 0 {name=p661 sig_type=std_logic lab=dump}
N 920 4920 920 4920 {lab=s32_20n}
C {devices/lab_pin.sym} 920 4920 1 0 {name=p662 sig_type=std_logic lab=s32_20n}
N 960 4950 960 4950 {lab=w32_20}
C {devices/lab_pin.sym} 960 4950 0 0 {name=p663 sig_type=std_logic lab=w32_20}
N 960 4920 960 4920 {lab=vss}
C {devices/lab_pin.sym} 960 4920 0 0 {name=p664 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5120 0 0 {name=xa32_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5100 140 5100 {lab=b21}
C {devices/lab_pin.sym} 140 5100 0 0 {name=p665 sig_type=std_logic lab=b21}
N 140 5140 140 5140 {lab=ref_32}
C {devices/lab_pin.sym} 140 5140 0 0 {name=p666 sig_type=std_logic lab=ref_32}
N 260 5120 260 5120 {lab=s32_21}
C {devices/lab_pin.sym} 260 5120 0 0 {name=p667 sig_type=std_logic lab=s32_21}
C {sg13g2_inv_8.sym} 400 5120 0 0 {name=xi32_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5120 360 5120 {lab=s32_21}
C {devices/lab_pin.sym} 360 5120 0 0 {name=p668 sig_type=std_logic lab=s32_21}
N 440 5120 440 5120 {lab=s32_21n}
C {devices/lab_pin.sym} 440 5120 0 0 {name=p669 sig_type=std_logic lab=s32_21n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 5120 0 0 {name=ms32_21
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 5090 640 5090 {lab=n32_21}
C {devices/lab_pin.sym} 640 5090 0 0 {name=p670 sig_type=std_logic lab=n32_21}
N 600 5120 600 5120 {lab=vg32}
C {devices/lab_pin.sym} 600 5120 1 0 {name=p671 sig_type=std_logic lab=vg32}
N 640 5150 640 5150 {lab=vss}
C {devices/lab_pin.sym} 640 5150 0 0 {name=p672 sig_type=std_logic lab=vss}
N 640 5120 640 5120 {lab=vss}
C {devices/lab_pin.sym} 640 5120 0 0 {name=p673 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 5120 0 0 {name=mc32_21
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 5090 800 5090 {lab=w32_21}
C {devices/lab_pin.sym} 800 5090 0 0 {name=p674 sig_type=std_logic lab=w32_21}
N 760 5120 760 5120 {lab=vcas}
C {devices/lab_pin.sym} 760 5120 1 0 {name=p675 sig_type=std_logic lab=vcas}
N 800 5150 800 5150 {lab=n32_21}
C {devices/lab_pin.sym} 800 5150 0 0 {name=p676 sig_type=std_logic lab=n32_21}
N 800 5120 800 5120 {lab=vss}
C {devices/lab_pin.sym} 800 5120 0 0 {name=p677 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5080 0 0 {name=mo32_21
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5050 960 5050 {lab=out}
C {devices/lab_pin.sym} 960 5050 0 0 {name=p678 sig_type=std_logic lab=out}
N 920 5080 920 5080 {lab=s32_21}
C {devices/lab_pin.sym} 920 5080 1 0 {name=p679 sig_type=std_logic lab=s32_21}
N 960 5110 960 5110 {lab=w32_21}
C {devices/lab_pin.sym} 960 5110 0 0 {name=p680 sig_type=std_logic lab=w32_21}
N 960 5080 960 5080 {lab=vss}
C {devices/lab_pin.sym} 960 5080 0 0 {name=p681 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5160 0 0 {name=md32_21
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5130 960 5130 {lab=dump}
C {devices/lab_pin.sym} 960 5130 0 0 {name=p682 sig_type=std_logic lab=dump}
N 920 5160 920 5160 {lab=s32_21n}
C {devices/lab_pin.sym} 920 5160 1 0 {name=p683 sig_type=std_logic lab=s32_21n}
N 960 5190 960 5190 {lab=w32_21}
C {devices/lab_pin.sym} 960 5190 0 0 {name=p684 sig_type=std_logic lab=w32_21}
N 960 5160 960 5160 {lab=vss}
C {devices/lab_pin.sym} 960 5160 0 0 {name=p685 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5360 0 0 {name=xa32_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5340 140 5340 {lab=b22}
C {devices/lab_pin.sym} 140 5340 0 0 {name=p686 sig_type=std_logic lab=b22}
N 140 5380 140 5380 {lab=ref_32}
C {devices/lab_pin.sym} 140 5380 0 0 {name=p687 sig_type=std_logic lab=ref_32}
N 260 5360 260 5360 {lab=s32_22}
C {devices/lab_pin.sym} 260 5360 0 0 {name=p688 sig_type=std_logic lab=s32_22}
C {sg13g2_inv_8.sym} 400 5360 0 0 {name=xi32_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5360 360 5360 {lab=s32_22}
C {devices/lab_pin.sym} 360 5360 0 0 {name=p689 sig_type=std_logic lab=s32_22}
N 440 5360 440 5360 {lab=s32_22n}
C {devices/lab_pin.sym} 440 5360 0 0 {name=p690 sig_type=std_logic lab=s32_22n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 5360 0 0 {name=ms32_22
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 5330 640 5330 {lab=n32_22}
C {devices/lab_pin.sym} 640 5330 0 0 {name=p691 sig_type=std_logic lab=n32_22}
N 600 5360 600 5360 {lab=vg32}
C {devices/lab_pin.sym} 600 5360 1 0 {name=p692 sig_type=std_logic lab=vg32}
N 640 5390 640 5390 {lab=vss}
C {devices/lab_pin.sym} 640 5390 0 0 {name=p693 sig_type=std_logic lab=vss}
N 640 5360 640 5360 {lab=vss}
C {devices/lab_pin.sym} 640 5360 0 0 {name=p694 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 5360 0 0 {name=mc32_22
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 5330 800 5330 {lab=w32_22}
C {devices/lab_pin.sym} 800 5330 0 0 {name=p695 sig_type=std_logic lab=w32_22}
N 760 5360 760 5360 {lab=vcas}
C {devices/lab_pin.sym} 760 5360 1 0 {name=p696 sig_type=std_logic lab=vcas}
N 800 5390 800 5390 {lab=n32_22}
C {devices/lab_pin.sym} 800 5390 0 0 {name=p697 sig_type=std_logic lab=n32_22}
N 800 5360 800 5360 {lab=vss}
C {devices/lab_pin.sym} 800 5360 0 0 {name=p698 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5320 0 0 {name=mo32_22
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5290 960 5290 {lab=out}
C {devices/lab_pin.sym} 960 5290 0 0 {name=p699 sig_type=std_logic lab=out}
N 920 5320 920 5320 {lab=s32_22}
C {devices/lab_pin.sym} 920 5320 1 0 {name=p700 sig_type=std_logic lab=s32_22}
N 960 5350 960 5350 {lab=w32_22}
C {devices/lab_pin.sym} 960 5350 0 0 {name=p701 sig_type=std_logic lab=w32_22}
N 960 5320 960 5320 {lab=vss}
C {devices/lab_pin.sym} 960 5320 0 0 {name=p702 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5400 0 0 {name=md32_22
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5370 960 5370 {lab=dump}
C {devices/lab_pin.sym} 960 5370 0 0 {name=p703 sig_type=std_logic lab=dump}
N 920 5400 920 5400 {lab=s32_22n}
C {devices/lab_pin.sym} 920 5400 1 0 {name=p704 sig_type=std_logic lab=s32_22n}
N 960 5430 960 5430 {lab=w32_22}
C {devices/lab_pin.sym} 960 5430 0 0 {name=p705 sig_type=std_logic lab=w32_22}
N 960 5400 960 5400 {lab=vss}
C {devices/lab_pin.sym} 960 5400 0 0 {name=p706 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5600 0 0 {name=xa32_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5580 140 5580 {lab=b23}
C {devices/lab_pin.sym} 140 5580 0 0 {name=p707 sig_type=std_logic lab=b23}
N 140 5620 140 5620 {lab=ref_32}
C {devices/lab_pin.sym} 140 5620 0 0 {name=p708 sig_type=std_logic lab=ref_32}
N 260 5600 260 5600 {lab=s32_23}
C {devices/lab_pin.sym} 260 5600 0 0 {name=p709 sig_type=std_logic lab=s32_23}
C {sg13g2_inv_8.sym} 400 5600 0 0 {name=xi32_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5600 360 5600 {lab=s32_23}
C {devices/lab_pin.sym} 360 5600 0 0 {name=p710 sig_type=std_logic lab=s32_23}
N 440 5600 440 5600 {lab=s32_23n}
C {devices/lab_pin.sym} 440 5600 0 0 {name=p711 sig_type=std_logic lab=s32_23n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 5600 0 0 {name=ms32_23
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 5570 640 5570 {lab=n32_23}
C {devices/lab_pin.sym} 640 5570 0 0 {name=p712 sig_type=std_logic lab=n32_23}
N 600 5600 600 5600 {lab=vg32}
C {devices/lab_pin.sym} 600 5600 1 0 {name=p713 sig_type=std_logic lab=vg32}
N 640 5630 640 5630 {lab=vss}
C {devices/lab_pin.sym} 640 5630 0 0 {name=p714 sig_type=std_logic lab=vss}
N 640 5600 640 5600 {lab=vss}
C {devices/lab_pin.sym} 640 5600 0 0 {name=p715 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 5600 0 0 {name=mc32_23
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 5570 800 5570 {lab=w32_23}
C {devices/lab_pin.sym} 800 5570 0 0 {name=p716 sig_type=std_logic lab=w32_23}
N 760 5600 760 5600 {lab=vcas}
C {devices/lab_pin.sym} 760 5600 1 0 {name=p717 sig_type=std_logic lab=vcas}
N 800 5630 800 5630 {lab=n32_23}
C {devices/lab_pin.sym} 800 5630 0 0 {name=p718 sig_type=std_logic lab=n32_23}
N 800 5600 800 5600 {lab=vss}
C {devices/lab_pin.sym} 800 5600 0 0 {name=p719 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5560 0 0 {name=mo32_23
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5530 960 5530 {lab=out}
C {devices/lab_pin.sym} 960 5530 0 0 {name=p720 sig_type=std_logic lab=out}
N 920 5560 920 5560 {lab=s32_23}
C {devices/lab_pin.sym} 920 5560 1 0 {name=p721 sig_type=std_logic lab=s32_23}
N 960 5590 960 5590 {lab=w32_23}
C {devices/lab_pin.sym} 960 5590 0 0 {name=p722 sig_type=std_logic lab=w32_23}
N 960 5560 960 5560 {lab=vss}
C {devices/lab_pin.sym} 960 5560 0 0 {name=p723 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5640 0 0 {name=md32_23
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5610 960 5610 {lab=dump}
C {devices/lab_pin.sym} 960 5610 0 0 {name=p724 sig_type=std_logic lab=dump}
N 920 5640 920 5640 {lab=s32_23n}
C {devices/lab_pin.sym} 920 5640 1 0 {name=p725 sig_type=std_logic lab=s32_23n}
N 960 5670 960 5670 {lab=w32_23}
C {devices/lab_pin.sym} 960 5670 0 0 {name=p726 sig_type=std_logic lab=w32_23}
N 960 5640 960 5640 {lab=vss}
C {devices/lab_pin.sym} 960 5640 0 0 {name=p727 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5840 0 0 {name=xa32_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5820 140 5820 {lab=b24}
C {devices/lab_pin.sym} 140 5820 0 0 {name=p728 sig_type=std_logic lab=b24}
N 140 5860 140 5860 {lab=ref_32}
C {devices/lab_pin.sym} 140 5860 0 0 {name=p729 sig_type=std_logic lab=ref_32}
N 260 5840 260 5840 {lab=s32_24}
C {devices/lab_pin.sym} 260 5840 0 0 {name=p730 sig_type=std_logic lab=s32_24}
C {sg13g2_inv_8.sym} 400 5840 0 0 {name=xi32_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5840 360 5840 {lab=s32_24}
C {devices/lab_pin.sym} 360 5840 0 0 {name=p731 sig_type=std_logic lab=s32_24}
N 440 5840 440 5840 {lab=s32_24n}
C {devices/lab_pin.sym} 440 5840 0 0 {name=p732 sig_type=std_logic lab=s32_24n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 5840 0 0 {name=ms32_24
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 5810 640 5810 {lab=n32_24}
C {devices/lab_pin.sym} 640 5810 0 0 {name=p733 sig_type=std_logic lab=n32_24}
N 600 5840 600 5840 {lab=vg32}
C {devices/lab_pin.sym} 600 5840 1 0 {name=p734 sig_type=std_logic lab=vg32}
N 640 5870 640 5870 {lab=vss}
C {devices/lab_pin.sym} 640 5870 0 0 {name=p735 sig_type=std_logic lab=vss}
N 640 5840 640 5840 {lab=vss}
C {devices/lab_pin.sym} 640 5840 0 0 {name=p736 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 5840 0 0 {name=mc32_24
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 5810 800 5810 {lab=w32_24}
C {devices/lab_pin.sym} 800 5810 0 0 {name=p737 sig_type=std_logic lab=w32_24}
N 760 5840 760 5840 {lab=vcas}
C {devices/lab_pin.sym} 760 5840 1 0 {name=p738 sig_type=std_logic lab=vcas}
N 800 5870 800 5870 {lab=n32_24}
C {devices/lab_pin.sym} 800 5870 0 0 {name=p739 sig_type=std_logic lab=n32_24}
N 800 5840 800 5840 {lab=vss}
C {devices/lab_pin.sym} 800 5840 0 0 {name=p740 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5800 0 0 {name=mo32_24
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5770 960 5770 {lab=out}
C {devices/lab_pin.sym} 960 5770 0 0 {name=p741 sig_type=std_logic lab=out}
N 920 5800 920 5800 {lab=s32_24}
C {devices/lab_pin.sym} 920 5800 1 0 {name=p742 sig_type=std_logic lab=s32_24}
N 960 5830 960 5830 {lab=w32_24}
C {devices/lab_pin.sym} 960 5830 0 0 {name=p743 sig_type=std_logic lab=w32_24}
N 960 5800 960 5800 {lab=vss}
C {devices/lab_pin.sym} 960 5800 0 0 {name=p744 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 5880 0 0 {name=md32_24
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 5850 960 5850 {lab=dump}
C {devices/lab_pin.sym} 960 5850 0 0 {name=p745 sig_type=std_logic lab=dump}
N 920 5880 920 5880 {lab=s32_24n}
C {devices/lab_pin.sym} 920 5880 1 0 {name=p746 sig_type=std_logic lab=s32_24n}
N 960 5910 960 5910 {lab=w32_24}
C {devices/lab_pin.sym} 960 5910 0 0 {name=p747 sig_type=std_logic lab=w32_24}
N 960 5880 960 5880 {lab=vss}
C {devices/lab_pin.sym} 960 5880 0 0 {name=p748 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6080 0 0 {name=xa32_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6060 140 6060 {lab=b25}
C {devices/lab_pin.sym} 140 6060 0 0 {name=p749 sig_type=std_logic lab=b25}
N 140 6100 140 6100 {lab=ref_32}
C {devices/lab_pin.sym} 140 6100 0 0 {name=p750 sig_type=std_logic lab=ref_32}
N 260 6080 260 6080 {lab=s32_25}
C {devices/lab_pin.sym} 260 6080 0 0 {name=p751 sig_type=std_logic lab=s32_25}
C {sg13g2_inv_4.sym} 400 6080 0 0 {name=xi32_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6080 360 6080 {lab=s32_25}
C {devices/lab_pin.sym} 360 6080 0 0 {name=p752 sig_type=std_logic lab=s32_25}
N 440 6080 440 6080 {lab=s32_25n}
C {devices/lab_pin.sym} 440 6080 0 0 {name=p753 sig_type=std_logic lab=s32_25n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 6080 0 0 {name=ms32_25
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 6050 640 6050 {lab=n32_25}
C {devices/lab_pin.sym} 640 6050 0 0 {name=p754 sig_type=std_logic lab=n32_25}
N 600 6080 600 6080 {lab=vg32}
C {devices/lab_pin.sym} 600 6080 1 0 {name=p755 sig_type=std_logic lab=vg32}
N 640 6110 640 6110 {lab=vss}
C {devices/lab_pin.sym} 640 6110 0 0 {name=p756 sig_type=std_logic lab=vss}
N 640 6080 640 6080 {lab=vss}
C {devices/lab_pin.sym} 640 6080 0 0 {name=p757 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 6080 0 0 {name=mc32_25
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 6050 800 6050 {lab=w32_25}
C {devices/lab_pin.sym} 800 6050 0 0 {name=p758 sig_type=std_logic lab=w32_25}
N 760 6080 760 6080 {lab=vcas}
C {devices/lab_pin.sym} 760 6080 1 0 {name=p759 sig_type=std_logic lab=vcas}
N 800 6110 800 6110 {lab=n32_25}
C {devices/lab_pin.sym} 800 6110 0 0 {name=p760 sig_type=std_logic lab=n32_25}
N 800 6080 800 6080 {lab=vss}
C {devices/lab_pin.sym} 800 6080 0 0 {name=p761 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6040 0 0 {name=mo32_25
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6010 960 6010 {lab=out}
C {devices/lab_pin.sym} 960 6010 0 0 {name=p762 sig_type=std_logic lab=out}
N 920 6040 920 6040 {lab=s32_25}
C {devices/lab_pin.sym} 920 6040 1 0 {name=p763 sig_type=std_logic lab=s32_25}
N 960 6070 960 6070 {lab=w32_25}
C {devices/lab_pin.sym} 960 6070 0 0 {name=p764 sig_type=std_logic lab=w32_25}
N 960 6040 960 6040 {lab=vss}
C {devices/lab_pin.sym} 960 6040 0 0 {name=p765 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6120 0 0 {name=md32_25
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6090 960 6090 {lab=dump}
C {devices/lab_pin.sym} 960 6090 0 0 {name=p766 sig_type=std_logic lab=dump}
N 920 6120 920 6120 {lab=s32_25n}
C {devices/lab_pin.sym} 920 6120 1 0 {name=p767 sig_type=std_logic lab=s32_25n}
N 960 6150 960 6150 {lab=w32_25}
C {devices/lab_pin.sym} 960 6150 0 0 {name=p768 sig_type=std_logic lab=w32_25}
N 960 6120 960 6120 {lab=vss}
C {devices/lab_pin.sym} 960 6120 0 0 {name=p769 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6320 0 0 {name=xa32_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6300 140 6300 {lab=b26}
C {devices/lab_pin.sym} 140 6300 0 0 {name=p770 sig_type=std_logic lab=b26}
N 140 6340 140 6340 {lab=ref_32}
C {devices/lab_pin.sym} 140 6340 0 0 {name=p771 sig_type=std_logic lab=ref_32}
N 260 6320 260 6320 {lab=s32_26}
C {devices/lab_pin.sym} 260 6320 0 0 {name=p772 sig_type=std_logic lab=s32_26}
C {sg13g2_inv_4.sym} 400 6320 0 0 {name=xi32_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6320 360 6320 {lab=s32_26}
C {devices/lab_pin.sym} 360 6320 0 0 {name=p773 sig_type=std_logic lab=s32_26}
N 440 6320 440 6320 {lab=s32_26n}
C {devices/lab_pin.sym} 440 6320 0 0 {name=p774 sig_type=std_logic lab=s32_26n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 6320 0 0 {name=ms32_26
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 6290 640 6290 {lab=n32_26}
C {devices/lab_pin.sym} 640 6290 0 0 {name=p775 sig_type=std_logic lab=n32_26}
N 600 6320 600 6320 {lab=vg32}
C {devices/lab_pin.sym} 600 6320 1 0 {name=p776 sig_type=std_logic lab=vg32}
N 640 6350 640 6350 {lab=vss}
C {devices/lab_pin.sym} 640 6350 0 0 {name=p777 sig_type=std_logic lab=vss}
N 640 6320 640 6320 {lab=vss}
C {devices/lab_pin.sym} 640 6320 0 0 {name=p778 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 6320 0 0 {name=mc32_26
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 6290 800 6290 {lab=w32_26}
C {devices/lab_pin.sym} 800 6290 0 0 {name=p779 sig_type=std_logic lab=w32_26}
N 760 6320 760 6320 {lab=vcas}
C {devices/lab_pin.sym} 760 6320 1 0 {name=p780 sig_type=std_logic lab=vcas}
N 800 6350 800 6350 {lab=n32_26}
C {devices/lab_pin.sym} 800 6350 0 0 {name=p781 sig_type=std_logic lab=n32_26}
N 800 6320 800 6320 {lab=vss}
C {devices/lab_pin.sym} 800 6320 0 0 {name=p782 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6280 0 0 {name=mo32_26
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6250 960 6250 {lab=out}
C {devices/lab_pin.sym} 960 6250 0 0 {name=p783 sig_type=std_logic lab=out}
N 920 6280 920 6280 {lab=s32_26}
C {devices/lab_pin.sym} 920 6280 1 0 {name=p784 sig_type=std_logic lab=s32_26}
N 960 6310 960 6310 {lab=w32_26}
C {devices/lab_pin.sym} 960 6310 0 0 {name=p785 sig_type=std_logic lab=w32_26}
N 960 6280 960 6280 {lab=vss}
C {devices/lab_pin.sym} 960 6280 0 0 {name=p786 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6360 0 0 {name=md32_26
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6330 960 6330 {lab=dump}
C {devices/lab_pin.sym} 960 6330 0 0 {name=p787 sig_type=std_logic lab=dump}
N 920 6360 920 6360 {lab=s32_26n}
C {devices/lab_pin.sym} 920 6360 1 0 {name=p788 sig_type=std_logic lab=s32_26n}
N 960 6390 960 6390 {lab=w32_26}
C {devices/lab_pin.sym} 960 6390 0 0 {name=p789 sig_type=std_logic lab=w32_26}
N 960 6360 960 6360 {lab=vss}
C {devices/lab_pin.sym} 960 6360 0 0 {name=p790 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6560 0 0 {name=xa32_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6540 140 6540 {lab=b27}
C {devices/lab_pin.sym} 140 6540 0 0 {name=p791 sig_type=std_logic lab=b27}
N 140 6580 140 6580 {lab=ref_32}
C {devices/lab_pin.sym} 140 6580 0 0 {name=p792 sig_type=std_logic lab=ref_32}
N 260 6560 260 6560 {lab=s32_27}
C {devices/lab_pin.sym} 260 6560 0 0 {name=p793 sig_type=std_logic lab=s32_27}
C {sg13g2_inv_4.sym} 400 6560 0 0 {name=xi32_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6560 360 6560 {lab=s32_27}
C {devices/lab_pin.sym} 360 6560 0 0 {name=p794 sig_type=std_logic lab=s32_27}
N 440 6560 440 6560 {lab=s32_27n}
C {devices/lab_pin.sym} 440 6560 0 0 {name=p795 sig_type=std_logic lab=s32_27n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 6560 0 0 {name=ms32_27
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 6530 640 6530 {lab=n32_27}
C {devices/lab_pin.sym} 640 6530 0 0 {name=p796 sig_type=std_logic lab=n32_27}
N 600 6560 600 6560 {lab=vg32}
C {devices/lab_pin.sym} 600 6560 1 0 {name=p797 sig_type=std_logic lab=vg32}
N 640 6590 640 6590 {lab=vss}
C {devices/lab_pin.sym} 640 6590 0 0 {name=p798 sig_type=std_logic lab=vss}
N 640 6560 640 6560 {lab=vss}
C {devices/lab_pin.sym} 640 6560 0 0 {name=p799 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 6560 0 0 {name=mc32_27
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 6530 800 6530 {lab=w32_27}
C {devices/lab_pin.sym} 800 6530 0 0 {name=p800 sig_type=std_logic lab=w32_27}
N 760 6560 760 6560 {lab=vcas}
C {devices/lab_pin.sym} 760 6560 1 0 {name=p801 sig_type=std_logic lab=vcas}
N 800 6590 800 6590 {lab=n32_27}
C {devices/lab_pin.sym} 800 6590 0 0 {name=p802 sig_type=std_logic lab=n32_27}
N 800 6560 800 6560 {lab=vss}
C {devices/lab_pin.sym} 800 6560 0 0 {name=p803 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6520 0 0 {name=mo32_27
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6490 960 6490 {lab=out}
C {devices/lab_pin.sym} 960 6490 0 0 {name=p804 sig_type=std_logic lab=out}
N 920 6520 920 6520 {lab=s32_27}
C {devices/lab_pin.sym} 920 6520 1 0 {name=p805 sig_type=std_logic lab=s32_27}
N 960 6550 960 6550 {lab=w32_27}
C {devices/lab_pin.sym} 960 6550 0 0 {name=p806 sig_type=std_logic lab=w32_27}
N 960 6520 960 6520 {lab=vss}
C {devices/lab_pin.sym} 960 6520 0 0 {name=p807 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6600 0 0 {name=md32_27
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6570 960 6570 {lab=dump}
C {devices/lab_pin.sym} 960 6570 0 0 {name=p808 sig_type=std_logic lab=dump}
N 920 6600 920 6600 {lab=s32_27n}
C {devices/lab_pin.sym} 920 6600 1 0 {name=p809 sig_type=std_logic lab=s32_27n}
N 960 6630 960 6630 {lab=w32_27}
C {devices/lab_pin.sym} 960 6630 0 0 {name=p810 sig_type=std_logic lab=w32_27}
N 960 6600 960 6600 {lab=vss}
C {devices/lab_pin.sym} 960 6600 0 0 {name=p811 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6800 0 0 {name=xa32_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6780 140 6780 {lab=b28}
C {devices/lab_pin.sym} 140 6780 0 0 {name=p812 sig_type=std_logic lab=b28}
N 140 6820 140 6820 {lab=ref_32}
C {devices/lab_pin.sym} 140 6820 0 0 {name=p813 sig_type=std_logic lab=ref_32}
N 260 6800 260 6800 {lab=s32_28}
C {devices/lab_pin.sym} 260 6800 0 0 {name=p814 sig_type=std_logic lab=s32_28}
C {sg13g2_inv_4.sym} 400 6800 0 0 {name=xi32_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6800 360 6800 {lab=s32_28}
C {devices/lab_pin.sym} 360 6800 0 0 {name=p815 sig_type=std_logic lab=s32_28}
N 440 6800 440 6800 {lab=s32_28n}
C {devices/lab_pin.sym} 440 6800 0 0 {name=p816 sig_type=std_logic lab=s32_28n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 6800 0 0 {name=ms32_28
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 6770 640 6770 {lab=n32_28}
C {devices/lab_pin.sym} 640 6770 0 0 {name=p817 sig_type=std_logic lab=n32_28}
N 600 6800 600 6800 {lab=vg32}
C {devices/lab_pin.sym} 600 6800 1 0 {name=p818 sig_type=std_logic lab=vg32}
N 640 6830 640 6830 {lab=vss}
C {devices/lab_pin.sym} 640 6830 0 0 {name=p819 sig_type=std_logic lab=vss}
N 640 6800 640 6800 {lab=vss}
C {devices/lab_pin.sym} 640 6800 0 0 {name=p820 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 6800 0 0 {name=mc32_28
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 6770 800 6770 {lab=w32_28}
C {devices/lab_pin.sym} 800 6770 0 0 {name=p821 sig_type=std_logic lab=w32_28}
N 760 6800 760 6800 {lab=vcas}
C {devices/lab_pin.sym} 760 6800 1 0 {name=p822 sig_type=std_logic lab=vcas}
N 800 6830 800 6830 {lab=n32_28}
C {devices/lab_pin.sym} 800 6830 0 0 {name=p823 sig_type=std_logic lab=n32_28}
N 800 6800 800 6800 {lab=vss}
C {devices/lab_pin.sym} 800 6800 0 0 {name=p824 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6760 0 0 {name=mo32_28
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6730 960 6730 {lab=out}
C {devices/lab_pin.sym} 960 6730 0 0 {name=p825 sig_type=std_logic lab=out}
N 920 6760 920 6760 {lab=s32_28}
C {devices/lab_pin.sym} 920 6760 1 0 {name=p826 sig_type=std_logic lab=s32_28}
N 960 6790 960 6790 {lab=w32_28}
C {devices/lab_pin.sym} 960 6790 0 0 {name=p827 sig_type=std_logic lab=w32_28}
N 960 6760 960 6760 {lab=vss}
C {devices/lab_pin.sym} 960 6760 0 0 {name=p828 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 6840 0 0 {name=md32_28
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6810 960 6810 {lab=dump}
C {devices/lab_pin.sym} 960 6810 0 0 {name=p829 sig_type=std_logic lab=dump}
N 920 6840 920 6840 {lab=s32_28n}
C {devices/lab_pin.sym} 920 6840 1 0 {name=p830 sig_type=std_logic lab=s32_28n}
N 960 6870 960 6870 {lab=w32_28}
C {devices/lab_pin.sym} 960 6870 0 0 {name=p831 sig_type=std_logic lab=w32_28}
N 960 6840 960 6840 {lab=vss}
C {devices/lab_pin.sym} 960 6840 0 0 {name=p832 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7040 0 0 {name=xa32_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7020 140 7020 {lab=b29}
C {devices/lab_pin.sym} 140 7020 0 0 {name=p833 sig_type=std_logic lab=b29}
N 140 7060 140 7060 {lab=ref_32}
C {devices/lab_pin.sym} 140 7060 0 0 {name=p834 sig_type=std_logic lab=ref_32}
N 260 7040 260 7040 {lab=s32_29}
C {devices/lab_pin.sym} 260 7040 0 0 {name=p835 sig_type=std_logic lab=s32_29}
C {sg13g2_inv_2.sym} 400 7040 0 0 {name=xi32_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7040 360 7040 {lab=s32_29}
C {devices/lab_pin.sym} 360 7040 0 0 {name=p836 sig_type=std_logic lab=s32_29}
N 440 7040 440 7040 {lab=s32_29n}
C {devices/lab_pin.sym} 440 7040 0 0 {name=p837 sig_type=std_logic lab=s32_29n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 7040 0 0 {name=ms32_29
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 7010 640 7010 {lab=n32_29}
C {devices/lab_pin.sym} 640 7010 0 0 {name=p838 sig_type=std_logic lab=n32_29}
N 600 7040 600 7040 {lab=vg32}
C {devices/lab_pin.sym} 600 7040 1 0 {name=p839 sig_type=std_logic lab=vg32}
N 640 7070 640 7070 {lab=vss}
C {devices/lab_pin.sym} 640 7070 0 0 {name=p840 sig_type=std_logic lab=vss}
N 640 7040 640 7040 {lab=vss}
C {devices/lab_pin.sym} 640 7040 0 0 {name=p841 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 7040 0 0 {name=mc32_29
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 7010 800 7010 {lab=w32_29}
C {devices/lab_pin.sym} 800 7010 0 0 {name=p842 sig_type=std_logic lab=w32_29}
N 760 7040 760 7040 {lab=vcas}
C {devices/lab_pin.sym} 760 7040 1 0 {name=p843 sig_type=std_logic lab=vcas}
N 800 7070 800 7070 {lab=n32_29}
C {devices/lab_pin.sym} 800 7070 0 0 {name=p844 sig_type=std_logic lab=n32_29}
N 800 7040 800 7040 {lab=vss}
C {devices/lab_pin.sym} 800 7040 0 0 {name=p845 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 7000 0 0 {name=mo32_29
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 6970 960 6970 {lab=out}
C {devices/lab_pin.sym} 960 6970 0 0 {name=p846 sig_type=std_logic lab=out}
N 920 7000 920 7000 {lab=s32_29}
C {devices/lab_pin.sym} 920 7000 1 0 {name=p847 sig_type=std_logic lab=s32_29}
N 960 7030 960 7030 {lab=w32_29}
C {devices/lab_pin.sym} 960 7030 0 0 {name=p848 sig_type=std_logic lab=w32_29}
N 960 7000 960 7000 {lab=vss}
C {devices/lab_pin.sym} 960 7000 0 0 {name=p849 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 7080 0 0 {name=md32_29
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 7050 960 7050 {lab=dump}
C {devices/lab_pin.sym} 960 7050 0 0 {name=p850 sig_type=std_logic lab=dump}
N 920 7080 920 7080 {lab=s32_29n}
C {devices/lab_pin.sym} 920 7080 1 0 {name=p851 sig_type=std_logic lab=s32_29n}
N 960 7110 960 7110 {lab=w32_29}
C {devices/lab_pin.sym} 960 7110 0 0 {name=p852 sig_type=std_logic lab=w32_29}
N 960 7080 960 7080 {lab=vss}
C {devices/lab_pin.sym} 960 7080 0 0 {name=p853 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7280 0 0 {name=xa32_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7260 140 7260 {lab=b30}
C {devices/lab_pin.sym} 140 7260 0 0 {name=p854 sig_type=std_logic lab=b30}
N 140 7300 140 7300 {lab=ref_32}
C {devices/lab_pin.sym} 140 7300 0 0 {name=p855 sig_type=std_logic lab=ref_32}
N 260 7280 260 7280 {lab=s32_30}
C {devices/lab_pin.sym} 260 7280 0 0 {name=p856 sig_type=std_logic lab=s32_30}
C {sg13g2_inv_2.sym} 400 7280 0 0 {name=xi32_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7280 360 7280 {lab=s32_30}
C {devices/lab_pin.sym} 360 7280 0 0 {name=p857 sig_type=std_logic lab=s32_30}
N 440 7280 440 7280 {lab=s32_30n}
C {devices/lab_pin.sym} 440 7280 0 0 {name=p858 sig_type=std_logic lab=s32_30n}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 7280 0 0 {name=ms32_30
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 7250 640 7250 {lab=n32_30}
C {devices/lab_pin.sym} 640 7250 0 0 {name=p859 sig_type=std_logic lab=n32_30}
N 600 7280 600 7280 {lab=vg32}
C {devices/lab_pin.sym} 600 7280 1 0 {name=p860 sig_type=std_logic lab=vg32}
N 640 7310 640 7310 {lab=vss}
C {devices/lab_pin.sym} 640 7310 0 0 {name=p861 sig_type=std_logic lab=vss}
N 640 7280 640 7280 {lab=vss}
C {devices/lab_pin.sym} 640 7280 0 0 {name=p862 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 780 7280 0 0 {name=mc32_30
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 800 7250 800 7250 {lab=w32_30}
C {devices/lab_pin.sym} 800 7250 0 0 {name=p863 sig_type=std_logic lab=w32_30}
N 760 7280 760 7280 {lab=vcas}
C {devices/lab_pin.sym} 760 7280 1 0 {name=p864 sig_type=std_logic lab=vcas}
N 800 7310 800 7310 {lab=n32_30}
C {devices/lab_pin.sym} 800 7310 0 0 {name=p865 sig_type=std_logic lab=n32_30}
N 800 7280 800 7280 {lab=vss}
C {devices/lab_pin.sym} 800 7280 0 0 {name=p866 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 7240 0 0 {name=mo32_30
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 7210 960 7210 {lab=out}
C {devices/lab_pin.sym} 960 7210 0 0 {name=p867 sig_type=std_logic lab=out}
N 920 7240 920 7240 {lab=s32_30}
C {devices/lab_pin.sym} 920 7240 1 0 {name=p868 sig_type=std_logic lab=s32_30}
N 960 7270 960 7270 {lab=w32_30}
C {devices/lab_pin.sym} 960 7270 0 0 {name=p869 sig_type=std_logic lab=w32_30}
N 960 7240 960 7240 {lab=vss}
C {devices/lab_pin.sym} 960 7240 0 0 {name=p870 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 940 7320 0 0 {name=md32_30
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 960 7290 960 7290 {lab=dump}
C {devices/lab_pin.sym} 960 7290 0 0 {name=p871 sig_type=std_logic lab=dump}
N 920 7320 920 7320 {lab=s32_30n}
C {devices/lab_pin.sym} 920 7320 1 0 {name=p872 sig_type=std_logic lab=s32_30n}
N 960 7350 960 7350 {lab=w32_30}
C {devices/lab_pin.sym} 960 7350 0 0 {name=p873 sig_type=std_logic lab=w32_30}
N 960 7320 960 7320 {lab=vss}
C {devices/lab_pin.sym} 960 7320 0 0 {name=p874 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 80 0 0 {name=xa36_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 60 1120 60 {lab=b0}
C {devices/lab_pin.sym} 1120 60 0 0 {name=p875 sig_type=std_logic lab=b0}
N 1120 100 1120 100 {lab=ref_36}
C {devices/lab_pin.sym} 1120 100 0 0 {name=p876 sig_type=std_logic lab=ref_36}
N 1240 80 1240 80 {lab=s36_0}
C {devices/lab_pin.sym} 1240 80 0 0 {name=p877 sig_type=std_logic lab=s36_0}
C {sg13g2_inv_2.sym} 1380 80 0 0 {name=xi36_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 80 1340 80 {lab=s36_0}
C {devices/lab_pin.sym} 1340 80 0 0 {name=p878 sig_type=std_logic lab=s36_0}
N 1420 80 1420 80 {lab=s36_0n}
C {devices/lab_pin.sym} 1420 80 0 0 {name=p879 sig_type=std_logic lab=s36_0n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 80 0 0 {name=ms36_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 50 1620 50 {lab=n36_0}
C {devices/lab_pin.sym} 1620 50 0 0 {name=p880 sig_type=std_logic lab=n36_0}
N 1580 80 1580 80 {lab=vg36}
C {devices/lab_pin.sym} 1580 80 1 0 {name=p881 sig_type=std_logic lab=vg36}
N 1620 110 1620 110 {lab=vss}
C {devices/lab_pin.sym} 1620 110 0 0 {name=p882 sig_type=std_logic lab=vss}
N 1620 80 1620 80 {lab=vss}
C {devices/lab_pin.sym} 1620 80 0 0 {name=p883 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 80 0 0 {name=mc36_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 50 1780 50 {lab=w36_0}
C {devices/lab_pin.sym} 1780 50 0 0 {name=p884 sig_type=std_logic lab=w36_0}
N 1740 80 1740 80 {lab=vcas}
C {devices/lab_pin.sym} 1740 80 1 0 {name=p885 sig_type=std_logic lab=vcas}
N 1780 110 1780 110 {lab=n36_0}
C {devices/lab_pin.sym} 1780 110 0 0 {name=p886 sig_type=std_logic lab=n36_0}
N 1780 80 1780 80 {lab=vss}
C {devices/lab_pin.sym} 1780 80 0 0 {name=p887 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 40 0 0 {name=mo36_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 10 1940 10 {lab=out}
C {devices/lab_pin.sym} 1940 10 0 0 {name=p888 sig_type=std_logic lab=out}
N 1900 40 1900 40 {lab=s36_0}
C {devices/lab_pin.sym} 1900 40 1 0 {name=p889 sig_type=std_logic lab=s36_0}
N 1940 70 1940 70 {lab=w36_0}
C {devices/lab_pin.sym} 1940 70 0 0 {name=p890 sig_type=std_logic lab=w36_0}
N 1940 40 1940 40 {lab=vss}
C {devices/lab_pin.sym} 1940 40 0 0 {name=p891 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 120 0 0 {name=md36_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 90 1940 90 {lab=dump}
C {devices/lab_pin.sym} 1940 90 0 0 {name=p892 sig_type=std_logic lab=dump}
N 1900 120 1900 120 {lab=s36_0n}
C {devices/lab_pin.sym} 1900 120 1 0 {name=p893 sig_type=std_logic lab=s36_0n}
N 1940 150 1940 150 {lab=w36_0}
C {devices/lab_pin.sym} 1940 150 0 0 {name=p894 sig_type=std_logic lab=w36_0}
N 1940 120 1940 120 {lab=vss}
C {devices/lab_pin.sym} 1940 120 0 0 {name=p895 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 320 0 0 {name=xa36_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 300 1120 300 {lab=b1}
C {devices/lab_pin.sym} 1120 300 0 0 {name=p896 sig_type=std_logic lab=b1}
N 1120 340 1120 340 {lab=ref_36}
C {devices/lab_pin.sym} 1120 340 0 0 {name=p897 sig_type=std_logic lab=ref_36}
N 1240 320 1240 320 {lab=s36_1}
C {devices/lab_pin.sym} 1240 320 0 0 {name=p898 sig_type=std_logic lab=s36_1}
C {sg13g2_inv_2.sym} 1380 320 0 0 {name=xi36_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 320 1340 320 {lab=s36_1}
C {devices/lab_pin.sym} 1340 320 0 0 {name=p899 sig_type=std_logic lab=s36_1}
N 1420 320 1420 320 {lab=s36_1n}
C {devices/lab_pin.sym} 1420 320 0 0 {name=p900 sig_type=std_logic lab=s36_1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 320 0 0 {name=ms36_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 290 1620 290 {lab=n36_1}
C {devices/lab_pin.sym} 1620 290 0 0 {name=p901 sig_type=std_logic lab=n36_1}
N 1580 320 1580 320 {lab=vg36}
C {devices/lab_pin.sym} 1580 320 1 0 {name=p902 sig_type=std_logic lab=vg36}
N 1620 350 1620 350 {lab=vss}
C {devices/lab_pin.sym} 1620 350 0 0 {name=p903 sig_type=std_logic lab=vss}
N 1620 320 1620 320 {lab=vss}
C {devices/lab_pin.sym} 1620 320 0 0 {name=p904 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 320 0 0 {name=mc36_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 290 1780 290 {lab=w36_1}
C {devices/lab_pin.sym} 1780 290 0 0 {name=p905 sig_type=std_logic lab=w36_1}
N 1740 320 1740 320 {lab=vcas}
C {devices/lab_pin.sym} 1740 320 1 0 {name=p906 sig_type=std_logic lab=vcas}
N 1780 350 1780 350 {lab=n36_1}
C {devices/lab_pin.sym} 1780 350 0 0 {name=p907 sig_type=std_logic lab=n36_1}
N 1780 320 1780 320 {lab=vss}
C {devices/lab_pin.sym} 1780 320 0 0 {name=p908 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 280 0 0 {name=mo36_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 250 1940 250 {lab=out}
C {devices/lab_pin.sym} 1940 250 0 0 {name=p909 sig_type=std_logic lab=out}
N 1900 280 1900 280 {lab=s36_1}
C {devices/lab_pin.sym} 1900 280 1 0 {name=p910 sig_type=std_logic lab=s36_1}
N 1940 310 1940 310 {lab=w36_1}
C {devices/lab_pin.sym} 1940 310 0 0 {name=p911 sig_type=std_logic lab=w36_1}
N 1940 280 1940 280 {lab=vss}
C {devices/lab_pin.sym} 1940 280 0 0 {name=p912 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 360 0 0 {name=md36_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 330 1940 330 {lab=dump}
C {devices/lab_pin.sym} 1940 330 0 0 {name=p913 sig_type=std_logic lab=dump}
N 1900 360 1900 360 {lab=s36_1n}
C {devices/lab_pin.sym} 1900 360 1 0 {name=p914 sig_type=std_logic lab=s36_1n}
N 1940 390 1940 390 {lab=w36_1}
C {devices/lab_pin.sym} 1940 390 0 0 {name=p915 sig_type=std_logic lab=w36_1}
N 1940 360 1940 360 {lab=vss}
C {devices/lab_pin.sym} 1940 360 0 0 {name=p916 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 560 0 0 {name=xa36_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 540 1120 540 {lab=b2}
C {devices/lab_pin.sym} 1120 540 0 0 {name=p917 sig_type=std_logic lab=b2}
N 1120 580 1120 580 {lab=ref_36}
C {devices/lab_pin.sym} 1120 580 0 0 {name=p918 sig_type=std_logic lab=ref_36}
N 1240 560 1240 560 {lab=s36_2}
C {devices/lab_pin.sym} 1240 560 0 0 {name=p919 sig_type=std_logic lab=s36_2}
C {sg13g2_inv_4.sym} 1380 560 0 0 {name=xi36_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 560 1340 560 {lab=s36_2}
C {devices/lab_pin.sym} 1340 560 0 0 {name=p920 sig_type=std_logic lab=s36_2}
N 1420 560 1420 560 {lab=s36_2n}
C {devices/lab_pin.sym} 1420 560 0 0 {name=p921 sig_type=std_logic lab=s36_2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 560 0 0 {name=ms36_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 530 1620 530 {lab=n36_2}
C {devices/lab_pin.sym} 1620 530 0 0 {name=p922 sig_type=std_logic lab=n36_2}
N 1580 560 1580 560 {lab=vg36}
C {devices/lab_pin.sym} 1580 560 1 0 {name=p923 sig_type=std_logic lab=vg36}
N 1620 590 1620 590 {lab=vss}
C {devices/lab_pin.sym} 1620 590 0 0 {name=p924 sig_type=std_logic lab=vss}
N 1620 560 1620 560 {lab=vss}
C {devices/lab_pin.sym} 1620 560 0 0 {name=p925 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 560 0 0 {name=mc36_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 530 1780 530 {lab=w36_2}
C {devices/lab_pin.sym} 1780 530 0 0 {name=p926 sig_type=std_logic lab=w36_2}
N 1740 560 1740 560 {lab=vcas}
C {devices/lab_pin.sym} 1740 560 1 0 {name=p927 sig_type=std_logic lab=vcas}
N 1780 590 1780 590 {lab=n36_2}
C {devices/lab_pin.sym} 1780 590 0 0 {name=p928 sig_type=std_logic lab=n36_2}
N 1780 560 1780 560 {lab=vss}
C {devices/lab_pin.sym} 1780 560 0 0 {name=p929 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 520 0 0 {name=mo36_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 490 1940 490 {lab=out}
C {devices/lab_pin.sym} 1940 490 0 0 {name=p930 sig_type=std_logic lab=out}
N 1900 520 1900 520 {lab=s36_2}
C {devices/lab_pin.sym} 1900 520 1 0 {name=p931 sig_type=std_logic lab=s36_2}
N 1940 550 1940 550 {lab=w36_2}
C {devices/lab_pin.sym} 1940 550 0 0 {name=p932 sig_type=std_logic lab=w36_2}
N 1940 520 1940 520 {lab=vss}
C {devices/lab_pin.sym} 1940 520 0 0 {name=p933 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 600 0 0 {name=md36_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 570 1940 570 {lab=dump}
C {devices/lab_pin.sym} 1940 570 0 0 {name=p934 sig_type=std_logic lab=dump}
N 1900 600 1900 600 {lab=s36_2n}
C {devices/lab_pin.sym} 1900 600 1 0 {name=p935 sig_type=std_logic lab=s36_2n}
N 1940 630 1940 630 {lab=w36_2}
C {devices/lab_pin.sym} 1940 630 0 0 {name=p936 sig_type=std_logic lab=w36_2}
N 1940 600 1940 600 {lab=vss}
C {devices/lab_pin.sym} 1940 600 0 0 {name=p937 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 800 0 0 {name=xa36_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 780 1120 780 {lab=b3}
C {devices/lab_pin.sym} 1120 780 0 0 {name=p938 sig_type=std_logic lab=b3}
N 1120 820 1120 820 {lab=ref_36}
C {devices/lab_pin.sym} 1120 820 0 0 {name=p939 sig_type=std_logic lab=ref_36}
N 1240 800 1240 800 {lab=s36_3}
C {devices/lab_pin.sym} 1240 800 0 0 {name=p940 sig_type=std_logic lab=s36_3}
C {sg13g2_inv_4.sym} 1380 800 0 0 {name=xi36_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 800 1340 800 {lab=s36_3}
C {devices/lab_pin.sym} 1340 800 0 0 {name=p941 sig_type=std_logic lab=s36_3}
N 1420 800 1420 800 {lab=s36_3n}
C {devices/lab_pin.sym} 1420 800 0 0 {name=p942 sig_type=std_logic lab=s36_3n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 800 0 0 {name=ms36_3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 770 1620 770 {lab=n36_3}
C {devices/lab_pin.sym} 1620 770 0 0 {name=p943 sig_type=std_logic lab=n36_3}
N 1580 800 1580 800 {lab=vg36}
C {devices/lab_pin.sym} 1580 800 1 0 {name=p944 sig_type=std_logic lab=vg36}
N 1620 830 1620 830 {lab=vss}
C {devices/lab_pin.sym} 1620 830 0 0 {name=p945 sig_type=std_logic lab=vss}
N 1620 800 1620 800 {lab=vss}
C {devices/lab_pin.sym} 1620 800 0 0 {name=p946 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 800 0 0 {name=mc36_3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 770 1780 770 {lab=w36_3}
C {devices/lab_pin.sym} 1780 770 0 0 {name=p947 sig_type=std_logic lab=w36_3}
N 1740 800 1740 800 {lab=vcas}
C {devices/lab_pin.sym} 1740 800 1 0 {name=p948 sig_type=std_logic lab=vcas}
N 1780 830 1780 830 {lab=n36_3}
C {devices/lab_pin.sym} 1780 830 0 0 {name=p949 sig_type=std_logic lab=n36_3}
N 1780 800 1780 800 {lab=vss}
C {devices/lab_pin.sym} 1780 800 0 0 {name=p950 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 760 0 0 {name=mo36_3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 730 1940 730 {lab=out}
C {devices/lab_pin.sym} 1940 730 0 0 {name=p951 sig_type=std_logic lab=out}
N 1900 760 1900 760 {lab=s36_3}
C {devices/lab_pin.sym} 1900 760 1 0 {name=p952 sig_type=std_logic lab=s36_3}
N 1940 790 1940 790 {lab=w36_3}
C {devices/lab_pin.sym} 1940 790 0 0 {name=p953 sig_type=std_logic lab=w36_3}
N 1940 760 1940 760 {lab=vss}
C {devices/lab_pin.sym} 1940 760 0 0 {name=p954 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 840 0 0 {name=md36_3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 810 1940 810 {lab=dump}
C {devices/lab_pin.sym} 1940 810 0 0 {name=p955 sig_type=std_logic lab=dump}
N 1900 840 1900 840 {lab=s36_3n}
C {devices/lab_pin.sym} 1900 840 1 0 {name=p956 sig_type=std_logic lab=s36_3n}
N 1940 870 1940 870 {lab=w36_3}
C {devices/lab_pin.sym} 1940 870 0 0 {name=p957 sig_type=std_logic lab=w36_3}
N 1940 840 1940 840 {lab=vss}
C {devices/lab_pin.sym} 1940 840 0 0 {name=p958 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 1040 0 0 {name=xa36_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 1020 1120 1020 {lab=b4}
C {devices/lab_pin.sym} 1120 1020 0 0 {name=p959 sig_type=std_logic lab=b4}
N 1120 1060 1120 1060 {lab=ref_36}
C {devices/lab_pin.sym} 1120 1060 0 0 {name=p960 sig_type=std_logic lab=ref_36}
N 1240 1040 1240 1040 {lab=s36_4}
C {devices/lab_pin.sym} 1240 1040 0 0 {name=p961 sig_type=std_logic lab=s36_4}
C {sg13g2_inv_4.sym} 1380 1040 0 0 {name=xi36_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1040 1340 1040 {lab=s36_4}
C {devices/lab_pin.sym} 1340 1040 0 0 {name=p962 sig_type=std_logic lab=s36_4}
N 1420 1040 1420 1040 {lab=s36_4n}
C {devices/lab_pin.sym} 1420 1040 0 0 {name=p963 sig_type=std_logic lab=s36_4n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 1040 0 0 {name=ms36_4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 1010 1620 1010 {lab=n36_4}
C {devices/lab_pin.sym} 1620 1010 0 0 {name=p964 sig_type=std_logic lab=n36_4}
N 1580 1040 1580 1040 {lab=vg36}
C {devices/lab_pin.sym} 1580 1040 1 0 {name=p965 sig_type=std_logic lab=vg36}
N 1620 1070 1620 1070 {lab=vss}
C {devices/lab_pin.sym} 1620 1070 0 0 {name=p966 sig_type=std_logic lab=vss}
N 1620 1040 1620 1040 {lab=vss}
C {devices/lab_pin.sym} 1620 1040 0 0 {name=p967 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 1040 0 0 {name=mc36_4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 1010 1780 1010 {lab=w36_4}
C {devices/lab_pin.sym} 1780 1010 0 0 {name=p968 sig_type=std_logic lab=w36_4}
N 1740 1040 1740 1040 {lab=vcas}
C {devices/lab_pin.sym} 1740 1040 1 0 {name=p969 sig_type=std_logic lab=vcas}
N 1780 1070 1780 1070 {lab=n36_4}
C {devices/lab_pin.sym} 1780 1070 0 0 {name=p970 sig_type=std_logic lab=n36_4}
N 1780 1040 1780 1040 {lab=vss}
C {devices/lab_pin.sym} 1780 1040 0 0 {name=p971 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1000 0 0 {name=mo36_4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 970 1940 970 {lab=out}
C {devices/lab_pin.sym} 1940 970 0 0 {name=p972 sig_type=std_logic lab=out}
N 1900 1000 1900 1000 {lab=s36_4}
C {devices/lab_pin.sym} 1900 1000 1 0 {name=p973 sig_type=std_logic lab=s36_4}
N 1940 1030 1940 1030 {lab=w36_4}
C {devices/lab_pin.sym} 1940 1030 0 0 {name=p974 sig_type=std_logic lab=w36_4}
N 1940 1000 1940 1000 {lab=vss}
C {devices/lab_pin.sym} 1940 1000 0 0 {name=p975 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1080 0 0 {name=md36_4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1050 1940 1050 {lab=dump}
C {devices/lab_pin.sym} 1940 1050 0 0 {name=p976 sig_type=std_logic lab=dump}
N 1900 1080 1900 1080 {lab=s36_4n}
C {devices/lab_pin.sym} 1900 1080 1 0 {name=p977 sig_type=std_logic lab=s36_4n}
N 1940 1110 1940 1110 {lab=w36_4}
C {devices/lab_pin.sym} 1940 1110 0 0 {name=p978 sig_type=std_logic lab=w36_4}
N 1940 1080 1940 1080 {lab=vss}
C {devices/lab_pin.sym} 1940 1080 0 0 {name=p979 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 1280 0 0 {name=xa36_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 1260 1120 1260 {lab=b5}
C {devices/lab_pin.sym} 1120 1260 0 0 {name=p980 sig_type=std_logic lab=b5}
N 1120 1300 1120 1300 {lab=ref_36}
C {devices/lab_pin.sym} 1120 1300 0 0 {name=p981 sig_type=std_logic lab=ref_36}
N 1240 1280 1240 1280 {lab=s36_5}
C {devices/lab_pin.sym} 1240 1280 0 0 {name=p982 sig_type=std_logic lab=s36_5}
C {sg13g2_inv_4.sym} 1380 1280 0 0 {name=xi36_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1280 1340 1280 {lab=s36_5}
C {devices/lab_pin.sym} 1340 1280 0 0 {name=p983 sig_type=std_logic lab=s36_5}
N 1420 1280 1420 1280 {lab=s36_5n}
C {devices/lab_pin.sym} 1420 1280 0 0 {name=p984 sig_type=std_logic lab=s36_5n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 1280 0 0 {name=ms36_5
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 1250 1620 1250 {lab=n36_5}
C {devices/lab_pin.sym} 1620 1250 0 0 {name=p985 sig_type=std_logic lab=n36_5}
N 1580 1280 1580 1280 {lab=vg36}
C {devices/lab_pin.sym} 1580 1280 1 0 {name=p986 sig_type=std_logic lab=vg36}
N 1620 1310 1620 1310 {lab=vss}
C {devices/lab_pin.sym} 1620 1310 0 0 {name=p987 sig_type=std_logic lab=vss}
N 1620 1280 1620 1280 {lab=vss}
C {devices/lab_pin.sym} 1620 1280 0 0 {name=p988 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 1280 0 0 {name=mc36_5
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 1250 1780 1250 {lab=w36_5}
C {devices/lab_pin.sym} 1780 1250 0 0 {name=p989 sig_type=std_logic lab=w36_5}
N 1740 1280 1740 1280 {lab=vcas}
C {devices/lab_pin.sym} 1740 1280 1 0 {name=p990 sig_type=std_logic lab=vcas}
N 1780 1310 1780 1310 {lab=n36_5}
C {devices/lab_pin.sym} 1780 1310 0 0 {name=p991 sig_type=std_logic lab=n36_5}
N 1780 1280 1780 1280 {lab=vss}
C {devices/lab_pin.sym} 1780 1280 0 0 {name=p992 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1240 0 0 {name=mo36_5
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1210 1940 1210 {lab=out}
C {devices/lab_pin.sym} 1940 1210 0 0 {name=p993 sig_type=std_logic lab=out}
N 1900 1240 1900 1240 {lab=s36_5}
C {devices/lab_pin.sym} 1900 1240 1 0 {name=p994 sig_type=std_logic lab=s36_5}
N 1940 1270 1940 1270 {lab=w36_5}
C {devices/lab_pin.sym} 1940 1270 0 0 {name=p995 sig_type=std_logic lab=w36_5}
N 1940 1240 1940 1240 {lab=vss}
C {devices/lab_pin.sym} 1940 1240 0 0 {name=p996 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1320 0 0 {name=md36_5
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1290 1940 1290 {lab=dump}
C {devices/lab_pin.sym} 1940 1290 0 0 {name=p997 sig_type=std_logic lab=dump}
N 1900 1320 1900 1320 {lab=s36_5n}
C {devices/lab_pin.sym} 1900 1320 1 0 {name=p998 sig_type=std_logic lab=s36_5n}
N 1940 1350 1940 1350 {lab=w36_5}
C {devices/lab_pin.sym} 1940 1350 0 0 {name=p999 sig_type=std_logic lab=w36_5}
N 1940 1320 1940 1320 {lab=vss}
C {devices/lab_pin.sym} 1940 1320 0 0 {name=p1000 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 1520 0 0 {name=xa36_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 1500 1120 1500 {lab=b6}
C {devices/lab_pin.sym} 1120 1500 0 0 {name=p1001 sig_type=std_logic lab=b6}
N 1120 1540 1120 1540 {lab=ref_36}
C {devices/lab_pin.sym} 1120 1540 0 0 {name=p1002 sig_type=std_logic lab=ref_36}
N 1240 1520 1240 1520 {lab=s36_6}
C {devices/lab_pin.sym} 1240 1520 0 0 {name=p1003 sig_type=std_logic lab=s36_6}
C {sg13g2_inv_8.sym} 1380 1520 0 0 {name=xi36_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1520 1340 1520 {lab=s36_6}
C {devices/lab_pin.sym} 1340 1520 0 0 {name=p1004 sig_type=std_logic lab=s36_6}
N 1420 1520 1420 1520 {lab=s36_6n}
C {devices/lab_pin.sym} 1420 1520 0 0 {name=p1005 sig_type=std_logic lab=s36_6n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 1520 0 0 {name=ms36_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 1490 1620 1490 {lab=n36_6}
C {devices/lab_pin.sym} 1620 1490 0 0 {name=p1006 sig_type=std_logic lab=n36_6}
N 1580 1520 1580 1520 {lab=vg36}
C {devices/lab_pin.sym} 1580 1520 1 0 {name=p1007 sig_type=std_logic lab=vg36}
N 1620 1550 1620 1550 {lab=vss}
C {devices/lab_pin.sym} 1620 1550 0 0 {name=p1008 sig_type=std_logic lab=vss}
N 1620 1520 1620 1520 {lab=vss}
C {devices/lab_pin.sym} 1620 1520 0 0 {name=p1009 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 1520 0 0 {name=mc36_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 1490 1780 1490 {lab=w36_6}
C {devices/lab_pin.sym} 1780 1490 0 0 {name=p1010 sig_type=std_logic lab=w36_6}
N 1740 1520 1740 1520 {lab=vcas}
C {devices/lab_pin.sym} 1740 1520 1 0 {name=p1011 sig_type=std_logic lab=vcas}
N 1780 1550 1780 1550 {lab=n36_6}
C {devices/lab_pin.sym} 1780 1550 0 0 {name=p1012 sig_type=std_logic lab=n36_6}
N 1780 1520 1780 1520 {lab=vss}
C {devices/lab_pin.sym} 1780 1520 0 0 {name=p1013 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1480 0 0 {name=mo36_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1450 1940 1450 {lab=out}
C {devices/lab_pin.sym} 1940 1450 0 0 {name=p1014 sig_type=std_logic lab=out}
N 1900 1480 1900 1480 {lab=s36_6}
C {devices/lab_pin.sym} 1900 1480 1 0 {name=p1015 sig_type=std_logic lab=s36_6}
N 1940 1510 1940 1510 {lab=w36_6}
C {devices/lab_pin.sym} 1940 1510 0 0 {name=p1016 sig_type=std_logic lab=w36_6}
N 1940 1480 1940 1480 {lab=vss}
C {devices/lab_pin.sym} 1940 1480 0 0 {name=p1017 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1560 0 0 {name=md36_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1530 1940 1530 {lab=dump}
C {devices/lab_pin.sym} 1940 1530 0 0 {name=p1018 sig_type=std_logic lab=dump}
N 1900 1560 1900 1560 {lab=s36_6n}
C {devices/lab_pin.sym} 1900 1560 1 0 {name=p1019 sig_type=std_logic lab=s36_6n}
N 1940 1590 1940 1590 {lab=w36_6}
C {devices/lab_pin.sym} 1940 1590 0 0 {name=p1020 sig_type=std_logic lab=w36_6}
N 1940 1560 1940 1560 {lab=vss}
C {devices/lab_pin.sym} 1940 1560 0 0 {name=p1021 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 1760 0 0 {name=xa36_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 1740 1120 1740 {lab=b7}
C {devices/lab_pin.sym} 1120 1740 0 0 {name=p1022 sig_type=std_logic lab=b7}
N 1120 1780 1120 1780 {lab=ref_36}
C {devices/lab_pin.sym} 1120 1780 0 0 {name=p1023 sig_type=std_logic lab=ref_36}
N 1240 1760 1240 1760 {lab=s36_7}
C {devices/lab_pin.sym} 1240 1760 0 0 {name=p1024 sig_type=std_logic lab=s36_7}
C {sg13g2_inv_8.sym} 1380 1760 0 0 {name=xi36_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1760 1340 1760 {lab=s36_7}
C {devices/lab_pin.sym} 1340 1760 0 0 {name=p1025 sig_type=std_logic lab=s36_7}
N 1420 1760 1420 1760 {lab=s36_7n}
C {devices/lab_pin.sym} 1420 1760 0 0 {name=p1026 sig_type=std_logic lab=s36_7n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 1760 0 0 {name=ms36_7
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 1730 1620 1730 {lab=n36_7}
C {devices/lab_pin.sym} 1620 1730 0 0 {name=p1027 sig_type=std_logic lab=n36_7}
N 1580 1760 1580 1760 {lab=vg36}
C {devices/lab_pin.sym} 1580 1760 1 0 {name=p1028 sig_type=std_logic lab=vg36}
N 1620 1790 1620 1790 {lab=vss}
C {devices/lab_pin.sym} 1620 1790 0 0 {name=p1029 sig_type=std_logic lab=vss}
N 1620 1760 1620 1760 {lab=vss}
C {devices/lab_pin.sym} 1620 1760 0 0 {name=p1030 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 1760 0 0 {name=mc36_7
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 1730 1780 1730 {lab=w36_7}
C {devices/lab_pin.sym} 1780 1730 0 0 {name=p1031 sig_type=std_logic lab=w36_7}
N 1740 1760 1740 1760 {lab=vcas}
C {devices/lab_pin.sym} 1740 1760 1 0 {name=p1032 sig_type=std_logic lab=vcas}
N 1780 1790 1780 1790 {lab=n36_7}
C {devices/lab_pin.sym} 1780 1790 0 0 {name=p1033 sig_type=std_logic lab=n36_7}
N 1780 1760 1780 1760 {lab=vss}
C {devices/lab_pin.sym} 1780 1760 0 0 {name=p1034 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1720 0 0 {name=mo36_7
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1690 1940 1690 {lab=out}
C {devices/lab_pin.sym} 1940 1690 0 0 {name=p1035 sig_type=std_logic lab=out}
N 1900 1720 1900 1720 {lab=s36_7}
C {devices/lab_pin.sym} 1900 1720 1 0 {name=p1036 sig_type=std_logic lab=s36_7}
N 1940 1750 1940 1750 {lab=w36_7}
C {devices/lab_pin.sym} 1940 1750 0 0 {name=p1037 sig_type=std_logic lab=w36_7}
N 1940 1720 1940 1720 {lab=vss}
C {devices/lab_pin.sym} 1940 1720 0 0 {name=p1038 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1800 0 0 {name=md36_7
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1770 1940 1770 {lab=dump}
C {devices/lab_pin.sym} 1940 1770 0 0 {name=p1039 sig_type=std_logic lab=dump}
N 1900 1800 1900 1800 {lab=s36_7n}
C {devices/lab_pin.sym} 1900 1800 1 0 {name=p1040 sig_type=std_logic lab=s36_7n}
N 1940 1830 1940 1830 {lab=w36_7}
C {devices/lab_pin.sym} 1940 1830 0 0 {name=p1041 sig_type=std_logic lab=w36_7}
N 1940 1800 1940 1800 {lab=vss}
C {devices/lab_pin.sym} 1940 1800 0 0 {name=p1042 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 2000 0 0 {name=xa36_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 1980 1120 1980 {lab=b8}
C {devices/lab_pin.sym} 1120 1980 0 0 {name=p1043 sig_type=std_logic lab=b8}
N 1120 2020 1120 2020 {lab=ref_36}
C {devices/lab_pin.sym} 1120 2020 0 0 {name=p1044 sig_type=std_logic lab=ref_36}
N 1240 2000 1240 2000 {lab=s36_8}
C {devices/lab_pin.sym} 1240 2000 0 0 {name=p1045 sig_type=std_logic lab=s36_8}
C {sg13g2_inv_8.sym} 1380 2000 0 0 {name=xi36_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2000 1340 2000 {lab=s36_8}
C {devices/lab_pin.sym} 1340 2000 0 0 {name=p1046 sig_type=std_logic lab=s36_8}
N 1420 2000 1420 2000 {lab=s36_8n}
C {devices/lab_pin.sym} 1420 2000 0 0 {name=p1047 sig_type=std_logic lab=s36_8n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 2000 0 0 {name=ms36_8
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 1970 1620 1970 {lab=n36_8}
C {devices/lab_pin.sym} 1620 1970 0 0 {name=p1048 sig_type=std_logic lab=n36_8}
N 1580 2000 1580 2000 {lab=vg36}
C {devices/lab_pin.sym} 1580 2000 1 0 {name=p1049 sig_type=std_logic lab=vg36}
N 1620 2030 1620 2030 {lab=vss}
C {devices/lab_pin.sym} 1620 2030 0 0 {name=p1050 sig_type=std_logic lab=vss}
N 1620 2000 1620 2000 {lab=vss}
C {devices/lab_pin.sym} 1620 2000 0 0 {name=p1051 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 2000 0 0 {name=mc36_8
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 1970 1780 1970 {lab=w36_8}
C {devices/lab_pin.sym} 1780 1970 0 0 {name=p1052 sig_type=std_logic lab=w36_8}
N 1740 2000 1740 2000 {lab=vcas}
C {devices/lab_pin.sym} 1740 2000 1 0 {name=p1053 sig_type=std_logic lab=vcas}
N 1780 2030 1780 2030 {lab=n36_8}
C {devices/lab_pin.sym} 1780 2030 0 0 {name=p1054 sig_type=std_logic lab=n36_8}
N 1780 2000 1780 2000 {lab=vss}
C {devices/lab_pin.sym} 1780 2000 0 0 {name=p1055 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 1960 0 0 {name=mo36_8
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 1930 1940 1930 {lab=out}
C {devices/lab_pin.sym} 1940 1930 0 0 {name=p1056 sig_type=std_logic lab=out}
N 1900 1960 1900 1960 {lab=s36_8}
C {devices/lab_pin.sym} 1900 1960 1 0 {name=p1057 sig_type=std_logic lab=s36_8}
N 1940 1990 1940 1990 {lab=w36_8}
C {devices/lab_pin.sym} 1940 1990 0 0 {name=p1058 sig_type=std_logic lab=w36_8}
N 1940 1960 1940 1960 {lab=vss}
C {devices/lab_pin.sym} 1940 1960 0 0 {name=p1059 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2040 0 0 {name=md36_8
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2010 1940 2010 {lab=dump}
C {devices/lab_pin.sym} 1940 2010 0 0 {name=p1060 sig_type=std_logic lab=dump}
N 1900 2040 1900 2040 {lab=s36_8n}
C {devices/lab_pin.sym} 1900 2040 1 0 {name=p1061 sig_type=std_logic lab=s36_8n}
N 1940 2070 1940 2070 {lab=w36_8}
C {devices/lab_pin.sym} 1940 2070 0 0 {name=p1062 sig_type=std_logic lab=w36_8}
N 1940 2040 1940 2040 {lab=vss}
C {devices/lab_pin.sym} 1940 2040 0 0 {name=p1063 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 2240 0 0 {name=xa36_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 2220 1120 2220 {lab=b9}
C {devices/lab_pin.sym} 1120 2220 0 0 {name=p1064 sig_type=std_logic lab=b9}
N 1120 2260 1120 2260 {lab=ref_36}
C {devices/lab_pin.sym} 1120 2260 0 0 {name=p1065 sig_type=std_logic lab=ref_36}
N 1240 2240 1240 2240 {lab=s36_9}
C {devices/lab_pin.sym} 1240 2240 0 0 {name=p1066 sig_type=std_logic lab=s36_9}
C {sg13g2_inv_8.sym} 1380 2240 0 0 {name=xi36_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2240 1340 2240 {lab=s36_9}
C {devices/lab_pin.sym} 1340 2240 0 0 {name=p1067 sig_type=std_logic lab=s36_9}
N 1420 2240 1420 2240 {lab=s36_9n}
C {devices/lab_pin.sym} 1420 2240 0 0 {name=p1068 sig_type=std_logic lab=s36_9n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 2240 0 0 {name=ms36_9
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 2210 1620 2210 {lab=n36_9}
C {devices/lab_pin.sym} 1620 2210 0 0 {name=p1069 sig_type=std_logic lab=n36_9}
N 1580 2240 1580 2240 {lab=vg36}
C {devices/lab_pin.sym} 1580 2240 1 0 {name=p1070 sig_type=std_logic lab=vg36}
N 1620 2270 1620 2270 {lab=vss}
C {devices/lab_pin.sym} 1620 2270 0 0 {name=p1071 sig_type=std_logic lab=vss}
N 1620 2240 1620 2240 {lab=vss}
C {devices/lab_pin.sym} 1620 2240 0 0 {name=p1072 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 2240 0 0 {name=mc36_9
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 2210 1780 2210 {lab=w36_9}
C {devices/lab_pin.sym} 1780 2210 0 0 {name=p1073 sig_type=std_logic lab=w36_9}
N 1740 2240 1740 2240 {lab=vcas}
C {devices/lab_pin.sym} 1740 2240 1 0 {name=p1074 sig_type=std_logic lab=vcas}
N 1780 2270 1780 2270 {lab=n36_9}
C {devices/lab_pin.sym} 1780 2270 0 0 {name=p1075 sig_type=std_logic lab=n36_9}
N 1780 2240 1780 2240 {lab=vss}
C {devices/lab_pin.sym} 1780 2240 0 0 {name=p1076 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2200 0 0 {name=mo36_9
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2170 1940 2170 {lab=out}
C {devices/lab_pin.sym} 1940 2170 0 0 {name=p1077 sig_type=std_logic lab=out}
N 1900 2200 1900 2200 {lab=s36_9}
C {devices/lab_pin.sym} 1900 2200 1 0 {name=p1078 sig_type=std_logic lab=s36_9}
N 1940 2230 1940 2230 {lab=w36_9}
C {devices/lab_pin.sym} 1940 2230 0 0 {name=p1079 sig_type=std_logic lab=w36_9}
N 1940 2200 1940 2200 {lab=vss}
C {devices/lab_pin.sym} 1940 2200 0 0 {name=p1080 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2280 0 0 {name=md36_9
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2250 1940 2250 {lab=dump}
C {devices/lab_pin.sym} 1940 2250 0 0 {name=p1081 sig_type=std_logic lab=dump}
N 1900 2280 1900 2280 {lab=s36_9n}
C {devices/lab_pin.sym} 1900 2280 1 0 {name=p1082 sig_type=std_logic lab=s36_9n}
N 1940 2310 1940 2310 {lab=w36_9}
C {devices/lab_pin.sym} 1940 2310 0 0 {name=p1083 sig_type=std_logic lab=w36_9}
N 1940 2280 1940 2280 {lab=vss}
C {devices/lab_pin.sym} 1940 2280 0 0 {name=p1084 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 2480 0 0 {name=xa36_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 2460 1120 2460 {lab=b10}
C {devices/lab_pin.sym} 1120 2460 0 0 {name=p1085 sig_type=std_logic lab=b10}
N 1120 2500 1120 2500 {lab=ref_36}
C {devices/lab_pin.sym} 1120 2500 0 0 {name=p1086 sig_type=std_logic lab=ref_36}
N 1240 2480 1240 2480 {lab=s36_10}
C {devices/lab_pin.sym} 1240 2480 0 0 {name=p1087 sig_type=std_logic lab=s36_10}
C {sg13g2_inv_8.sym} 1380 2480 0 0 {name=xi36_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2480 1340 2480 {lab=s36_10}
C {devices/lab_pin.sym} 1340 2480 0 0 {name=p1088 sig_type=std_logic lab=s36_10}
N 1420 2480 1420 2480 {lab=s36_10n}
C {devices/lab_pin.sym} 1420 2480 0 0 {name=p1089 sig_type=std_logic lab=s36_10n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 2480 0 0 {name=ms36_10
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 2450 1620 2450 {lab=n36_10}
C {devices/lab_pin.sym} 1620 2450 0 0 {name=p1090 sig_type=std_logic lab=n36_10}
N 1580 2480 1580 2480 {lab=vg36}
C {devices/lab_pin.sym} 1580 2480 1 0 {name=p1091 sig_type=std_logic lab=vg36}
N 1620 2510 1620 2510 {lab=vss}
C {devices/lab_pin.sym} 1620 2510 0 0 {name=p1092 sig_type=std_logic lab=vss}
N 1620 2480 1620 2480 {lab=vss}
C {devices/lab_pin.sym} 1620 2480 0 0 {name=p1093 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 2480 0 0 {name=mc36_10
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 2450 1780 2450 {lab=w36_10}
C {devices/lab_pin.sym} 1780 2450 0 0 {name=p1094 sig_type=std_logic lab=w36_10}
N 1740 2480 1740 2480 {lab=vcas}
C {devices/lab_pin.sym} 1740 2480 1 0 {name=p1095 sig_type=std_logic lab=vcas}
N 1780 2510 1780 2510 {lab=n36_10}
C {devices/lab_pin.sym} 1780 2510 0 0 {name=p1096 sig_type=std_logic lab=n36_10}
N 1780 2480 1780 2480 {lab=vss}
C {devices/lab_pin.sym} 1780 2480 0 0 {name=p1097 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2440 0 0 {name=mo36_10
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2410 1940 2410 {lab=out}
C {devices/lab_pin.sym} 1940 2410 0 0 {name=p1098 sig_type=std_logic lab=out}
N 1900 2440 1900 2440 {lab=s36_10}
C {devices/lab_pin.sym} 1900 2440 1 0 {name=p1099 sig_type=std_logic lab=s36_10}
N 1940 2470 1940 2470 {lab=w36_10}
C {devices/lab_pin.sym} 1940 2470 0 0 {name=p1100 sig_type=std_logic lab=w36_10}
N 1940 2440 1940 2440 {lab=vss}
C {devices/lab_pin.sym} 1940 2440 0 0 {name=p1101 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2520 0 0 {name=md36_10
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2490 1940 2490 {lab=dump}
C {devices/lab_pin.sym} 1940 2490 0 0 {name=p1102 sig_type=std_logic lab=dump}
N 1900 2520 1900 2520 {lab=s36_10n}
C {devices/lab_pin.sym} 1900 2520 1 0 {name=p1103 sig_type=std_logic lab=s36_10n}
N 1940 2550 1940 2550 {lab=w36_10}
C {devices/lab_pin.sym} 1940 2550 0 0 {name=p1104 sig_type=std_logic lab=w36_10}
N 1940 2520 1940 2520 {lab=vss}
C {devices/lab_pin.sym} 1940 2520 0 0 {name=p1105 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 2720 0 0 {name=xa36_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 2700 1120 2700 {lab=b11}
C {devices/lab_pin.sym} 1120 2700 0 0 {name=p1106 sig_type=std_logic lab=b11}
N 1120 2740 1120 2740 {lab=ref_36}
C {devices/lab_pin.sym} 1120 2740 0 0 {name=p1107 sig_type=std_logic lab=ref_36}
N 1240 2720 1240 2720 {lab=s36_11}
C {devices/lab_pin.sym} 1240 2720 0 0 {name=p1108 sig_type=std_logic lab=s36_11}
C {sg13g2_inv_8.sym} 1380 2720 0 0 {name=xi36_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2720 1340 2720 {lab=s36_11}
C {devices/lab_pin.sym} 1340 2720 0 0 {name=p1109 sig_type=std_logic lab=s36_11}
N 1420 2720 1420 2720 {lab=s36_11n}
C {devices/lab_pin.sym} 1420 2720 0 0 {name=p1110 sig_type=std_logic lab=s36_11n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 2720 0 0 {name=ms36_11
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 2690 1620 2690 {lab=n36_11}
C {devices/lab_pin.sym} 1620 2690 0 0 {name=p1111 sig_type=std_logic lab=n36_11}
N 1580 2720 1580 2720 {lab=vg36}
C {devices/lab_pin.sym} 1580 2720 1 0 {name=p1112 sig_type=std_logic lab=vg36}
N 1620 2750 1620 2750 {lab=vss}
C {devices/lab_pin.sym} 1620 2750 0 0 {name=p1113 sig_type=std_logic lab=vss}
N 1620 2720 1620 2720 {lab=vss}
C {devices/lab_pin.sym} 1620 2720 0 0 {name=p1114 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 2720 0 0 {name=mc36_11
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 2690 1780 2690 {lab=w36_11}
C {devices/lab_pin.sym} 1780 2690 0 0 {name=p1115 sig_type=std_logic lab=w36_11}
N 1740 2720 1740 2720 {lab=vcas}
C {devices/lab_pin.sym} 1740 2720 1 0 {name=p1116 sig_type=std_logic lab=vcas}
N 1780 2750 1780 2750 {lab=n36_11}
C {devices/lab_pin.sym} 1780 2750 0 0 {name=p1117 sig_type=std_logic lab=n36_11}
N 1780 2720 1780 2720 {lab=vss}
C {devices/lab_pin.sym} 1780 2720 0 0 {name=p1118 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2680 0 0 {name=mo36_11
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2650 1940 2650 {lab=out}
C {devices/lab_pin.sym} 1940 2650 0 0 {name=p1119 sig_type=std_logic lab=out}
N 1900 2680 1900 2680 {lab=s36_11}
C {devices/lab_pin.sym} 1900 2680 1 0 {name=p1120 sig_type=std_logic lab=s36_11}
N 1940 2710 1940 2710 {lab=w36_11}
C {devices/lab_pin.sym} 1940 2710 0 0 {name=p1121 sig_type=std_logic lab=w36_11}
N 1940 2680 1940 2680 {lab=vss}
C {devices/lab_pin.sym} 1940 2680 0 0 {name=p1122 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2760 0 0 {name=md36_11
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2730 1940 2730 {lab=dump}
C {devices/lab_pin.sym} 1940 2730 0 0 {name=p1123 sig_type=std_logic lab=dump}
N 1900 2760 1900 2760 {lab=s36_11n}
C {devices/lab_pin.sym} 1900 2760 1 0 {name=p1124 sig_type=std_logic lab=s36_11n}
N 1940 2790 1940 2790 {lab=w36_11}
C {devices/lab_pin.sym} 1940 2790 0 0 {name=p1125 sig_type=std_logic lab=w36_11}
N 1940 2760 1940 2760 {lab=vss}
C {devices/lab_pin.sym} 1940 2760 0 0 {name=p1126 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 2960 0 0 {name=xa36_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 2940 1120 2940 {lab=b12}
C {devices/lab_pin.sym} 1120 2940 0 0 {name=p1127 sig_type=std_logic lab=b12}
N 1120 2980 1120 2980 {lab=ref_36}
C {devices/lab_pin.sym} 1120 2980 0 0 {name=p1128 sig_type=std_logic lab=ref_36}
N 1240 2960 1240 2960 {lab=s36_12}
C {devices/lab_pin.sym} 1240 2960 0 0 {name=p1129 sig_type=std_logic lab=s36_12}
C {sg13g2_inv_16.sym} 1380 2960 0 0 {name=xi36_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2960 1340 2960 {lab=s36_12}
C {devices/lab_pin.sym} 1340 2960 0 0 {name=p1130 sig_type=std_logic lab=s36_12}
N 1420 2960 1420 2960 {lab=s36_12n}
C {devices/lab_pin.sym} 1420 2960 0 0 {name=p1131 sig_type=std_logic lab=s36_12n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 2960 0 0 {name=ms36_12
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 2930 1620 2930 {lab=n36_12}
C {devices/lab_pin.sym} 1620 2930 0 0 {name=p1132 sig_type=std_logic lab=n36_12}
N 1580 2960 1580 2960 {lab=vg36}
C {devices/lab_pin.sym} 1580 2960 1 0 {name=p1133 sig_type=std_logic lab=vg36}
N 1620 2990 1620 2990 {lab=vss}
C {devices/lab_pin.sym} 1620 2990 0 0 {name=p1134 sig_type=std_logic lab=vss}
N 1620 2960 1620 2960 {lab=vss}
C {devices/lab_pin.sym} 1620 2960 0 0 {name=p1135 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 2960 0 0 {name=mc36_12
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 2930 1780 2930 {lab=w36_12}
C {devices/lab_pin.sym} 1780 2930 0 0 {name=p1136 sig_type=std_logic lab=w36_12}
N 1740 2960 1740 2960 {lab=vcas}
C {devices/lab_pin.sym} 1740 2960 1 0 {name=p1137 sig_type=std_logic lab=vcas}
N 1780 2990 1780 2990 {lab=n36_12}
C {devices/lab_pin.sym} 1780 2990 0 0 {name=p1138 sig_type=std_logic lab=n36_12}
N 1780 2960 1780 2960 {lab=vss}
C {devices/lab_pin.sym} 1780 2960 0 0 {name=p1139 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 2920 0 0 {name=mo36_12
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2890 1940 2890 {lab=out}
C {devices/lab_pin.sym} 1940 2890 0 0 {name=p1140 sig_type=std_logic lab=out}
N 1900 2920 1900 2920 {lab=s36_12}
C {devices/lab_pin.sym} 1900 2920 1 0 {name=p1141 sig_type=std_logic lab=s36_12}
N 1940 2950 1940 2950 {lab=w36_12}
C {devices/lab_pin.sym} 1940 2950 0 0 {name=p1142 sig_type=std_logic lab=w36_12}
N 1940 2920 1940 2920 {lab=vss}
C {devices/lab_pin.sym} 1940 2920 0 0 {name=p1143 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3000 0 0 {name=md36_12
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 2970 1940 2970 {lab=dump}
C {devices/lab_pin.sym} 1940 2970 0 0 {name=p1144 sig_type=std_logic lab=dump}
N 1900 3000 1900 3000 {lab=s36_12n}
C {devices/lab_pin.sym} 1900 3000 1 0 {name=p1145 sig_type=std_logic lab=s36_12n}
N 1940 3030 1940 3030 {lab=w36_12}
C {devices/lab_pin.sym} 1940 3030 0 0 {name=p1146 sig_type=std_logic lab=w36_12}
N 1940 3000 1940 3000 {lab=vss}
C {devices/lab_pin.sym} 1940 3000 0 0 {name=p1147 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 3200 0 0 {name=xa36_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 3180 1120 3180 {lab=b13}
C {devices/lab_pin.sym} 1120 3180 0 0 {name=p1148 sig_type=std_logic lab=b13}
N 1120 3220 1120 3220 {lab=ref_36}
C {devices/lab_pin.sym} 1120 3220 0 0 {name=p1149 sig_type=std_logic lab=ref_36}
N 1240 3200 1240 3200 {lab=s36_13}
C {devices/lab_pin.sym} 1240 3200 0 0 {name=p1150 sig_type=std_logic lab=s36_13}
C {sg13g2_inv_16.sym} 1380 3200 0 0 {name=xi36_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3200 1340 3200 {lab=s36_13}
C {devices/lab_pin.sym} 1340 3200 0 0 {name=p1151 sig_type=std_logic lab=s36_13}
N 1420 3200 1420 3200 {lab=s36_13n}
C {devices/lab_pin.sym} 1420 3200 0 0 {name=p1152 sig_type=std_logic lab=s36_13n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 3200 0 0 {name=ms36_13
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 3170 1620 3170 {lab=n36_13}
C {devices/lab_pin.sym} 1620 3170 0 0 {name=p1153 sig_type=std_logic lab=n36_13}
N 1580 3200 1580 3200 {lab=vg36}
C {devices/lab_pin.sym} 1580 3200 1 0 {name=p1154 sig_type=std_logic lab=vg36}
N 1620 3230 1620 3230 {lab=vss}
C {devices/lab_pin.sym} 1620 3230 0 0 {name=p1155 sig_type=std_logic lab=vss}
N 1620 3200 1620 3200 {lab=vss}
C {devices/lab_pin.sym} 1620 3200 0 0 {name=p1156 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 3200 0 0 {name=mc36_13
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 3170 1780 3170 {lab=w36_13}
C {devices/lab_pin.sym} 1780 3170 0 0 {name=p1157 sig_type=std_logic lab=w36_13}
N 1740 3200 1740 3200 {lab=vcas}
C {devices/lab_pin.sym} 1740 3200 1 0 {name=p1158 sig_type=std_logic lab=vcas}
N 1780 3230 1780 3230 {lab=n36_13}
C {devices/lab_pin.sym} 1780 3230 0 0 {name=p1159 sig_type=std_logic lab=n36_13}
N 1780 3200 1780 3200 {lab=vss}
C {devices/lab_pin.sym} 1780 3200 0 0 {name=p1160 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3160 0 0 {name=mo36_13
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3130 1940 3130 {lab=out}
C {devices/lab_pin.sym} 1940 3130 0 0 {name=p1161 sig_type=std_logic lab=out}
N 1900 3160 1900 3160 {lab=s36_13}
C {devices/lab_pin.sym} 1900 3160 1 0 {name=p1162 sig_type=std_logic lab=s36_13}
N 1940 3190 1940 3190 {lab=w36_13}
C {devices/lab_pin.sym} 1940 3190 0 0 {name=p1163 sig_type=std_logic lab=w36_13}
N 1940 3160 1940 3160 {lab=vss}
C {devices/lab_pin.sym} 1940 3160 0 0 {name=p1164 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3240 0 0 {name=md36_13
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3210 1940 3210 {lab=dump}
C {devices/lab_pin.sym} 1940 3210 0 0 {name=p1165 sig_type=std_logic lab=dump}
N 1900 3240 1900 3240 {lab=s36_13n}
C {devices/lab_pin.sym} 1900 3240 1 0 {name=p1166 sig_type=std_logic lab=s36_13n}
N 1940 3270 1940 3270 {lab=w36_13}
C {devices/lab_pin.sym} 1940 3270 0 0 {name=p1167 sig_type=std_logic lab=w36_13}
N 1940 3240 1940 3240 {lab=vss}
C {devices/lab_pin.sym} 1940 3240 0 0 {name=p1168 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 3440 0 0 {name=xa36_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 3420 1120 3420 {lab=b14}
C {devices/lab_pin.sym} 1120 3420 0 0 {name=p1169 sig_type=std_logic lab=b14}
N 1120 3460 1120 3460 {lab=ref_36}
C {devices/lab_pin.sym} 1120 3460 0 0 {name=p1170 sig_type=std_logic lab=ref_36}
N 1240 3440 1240 3440 {lab=s36_14}
C {devices/lab_pin.sym} 1240 3440 0 0 {name=p1171 sig_type=std_logic lab=s36_14}
C {sg13g2_inv_16.sym} 1380 3440 0 0 {name=xi36_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3440 1340 3440 {lab=s36_14}
C {devices/lab_pin.sym} 1340 3440 0 0 {name=p1172 sig_type=std_logic lab=s36_14}
N 1420 3440 1420 3440 {lab=s36_14n}
C {devices/lab_pin.sym} 1420 3440 0 0 {name=p1173 sig_type=std_logic lab=s36_14n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 3440 0 0 {name=ms36_14
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 3410 1620 3410 {lab=n36_14}
C {devices/lab_pin.sym} 1620 3410 0 0 {name=p1174 sig_type=std_logic lab=n36_14}
N 1580 3440 1580 3440 {lab=vg36}
C {devices/lab_pin.sym} 1580 3440 1 0 {name=p1175 sig_type=std_logic lab=vg36}
N 1620 3470 1620 3470 {lab=vss}
C {devices/lab_pin.sym} 1620 3470 0 0 {name=p1176 sig_type=std_logic lab=vss}
N 1620 3440 1620 3440 {lab=vss}
C {devices/lab_pin.sym} 1620 3440 0 0 {name=p1177 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 3440 0 0 {name=mc36_14
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 3410 1780 3410 {lab=w36_14}
C {devices/lab_pin.sym} 1780 3410 0 0 {name=p1178 sig_type=std_logic lab=w36_14}
N 1740 3440 1740 3440 {lab=vcas}
C {devices/lab_pin.sym} 1740 3440 1 0 {name=p1179 sig_type=std_logic lab=vcas}
N 1780 3470 1780 3470 {lab=n36_14}
C {devices/lab_pin.sym} 1780 3470 0 0 {name=p1180 sig_type=std_logic lab=n36_14}
N 1780 3440 1780 3440 {lab=vss}
C {devices/lab_pin.sym} 1780 3440 0 0 {name=p1181 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3400 0 0 {name=mo36_14
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3370 1940 3370 {lab=out}
C {devices/lab_pin.sym} 1940 3370 0 0 {name=p1182 sig_type=std_logic lab=out}
N 1900 3400 1900 3400 {lab=s36_14}
C {devices/lab_pin.sym} 1900 3400 1 0 {name=p1183 sig_type=std_logic lab=s36_14}
N 1940 3430 1940 3430 {lab=w36_14}
C {devices/lab_pin.sym} 1940 3430 0 0 {name=p1184 sig_type=std_logic lab=w36_14}
N 1940 3400 1940 3400 {lab=vss}
C {devices/lab_pin.sym} 1940 3400 0 0 {name=p1185 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3480 0 0 {name=md36_14
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3450 1940 3450 {lab=dump}
C {devices/lab_pin.sym} 1940 3450 0 0 {name=p1186 sig_type=std_logic lab=dump}
N 1900 3480 1900 3480 {lab=s36_14n}
C {devices/lab_pin.sym} 1900 3480 1 0 {name=p1187 sig_type=std_logic lab=s36_14n}
N 1940 3510 1940 3510 {lab=w36_14}
C {devices/lab_pin.sym} 1940 3510 0 0 {name=p1188 sig_type=std_logic lab=w36_14}
N 1940 3480 1940 3480 {lab=vss}
C {devices/lab_pin.sym} 1940 3480 0 0 {name=p1189 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 3680 0 0 {name=xa36_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 3660 1120 3660 {lab=b15}
C {devices/lab_pin.sym} 1120 3660 0 0 {name=p1190 sig_type=std_logic lab=b15}
N 1120 3700 1120 3700 {lab=ref_36}
C {devices/lab_pin.sym} 1120 3700 0 0 {name=p1191 sig_type=std_logic lab=ref_36}
N 1240 3680 1240 3680 {lab=s36_15}
C {devices/lab_pin.sym} 1240 3680 0 0 {name=p1192 sig_type=std_logic lab=s36_15}
C {sg13g2_inv_16.sym} 1380 3680 0 0 {name=xi36_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3680 1340 3680 {lab=s36_15}
C {devices/lab_pin.sym} 1340 3680 0 0 {name=p1193 sig_type=std_logic lab=s36_15}
N 1420 3680 1420 3680 {lab=s36_15n}
C {devices/lab_pin.sym} 1420 3680 0 0 {name=p1194 sig_type=std_logic lab=s36_15n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 3680 0 0 {name=ms36_15
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 3650 1620 3650 {lab=n36_15}
C {devices/lab_pin.sym} 1620 3650 0 0 {name=p1195 sig_type=std_logic lab=n36_15}
N 1580 3680 1580 3680 {lab=vg36}
C {devices/lab_pin.sym} 1580 3680 1 0 {name=p1196 sig_type=std_logic lab=vg36}
N 1620 3710 1620 3710 {lab=vss}
C {devices/lab_pin.sym} 1620 3710 0 0 {name=p1197 sig_type=std_logic lab=vss}
N 1620 3680 1620 3680 {lab=vss}
C {devices/lab_pin.sym} 1620 3680 0 0 {name=p1198 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 3680 0 0 {name=mc36_15
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 3650 1780 3650 {lab=w36_15}
C {devices/lab_pin.sym} 1780 3650 0 0 {name=p1199 sig_type=std_logic lab=w36_15}
N 1740 3680 1740 3680 {lab=vcas}
C {devices/lab_pin.sym} 1740 3680 1 0 {name=p1200 sig_type=std_logic lab=vcas}
N 1780 3710 1780 3710 {lab=n36_15}
C {devices/lab_pin.sym} 1780 3710 0 0 {name=p1201 sig_type=std_logic lab=n36_15}
N 1780 3680 1780 3680 {lab=vss}
C {devices/lab_pin.sym} 1780 3680 0 0 {name=p1202 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3640 0 0 {name=mo36_15
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3610 1940 3610 {lab=out}
C {devices/lab_pin.sym} 1940 3610 0 0 {name=p1203 sig_type=std_logic lab=out}
N 1900 3640 1900 3640 {lab=s36_15}
C {devices/lab_pin.sym} 1900 3640 1 0 {name=p1204 sig_type=std_logic lab=s36_15}
N 1940 3670 1940 3670 {lab=w36_15}
C {devices/lab_pin.sym} 1940 3670 0 0 {name=p1205 sig_type=std_logic lab=w36_15}
N 1940 3640 1940 3640 {lab=vss}
C {devices/lab_pin.sym} 1940 3640 0 0 {name=p1206 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3720 0 0 {name=md36_15
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3690 1940 3690 {lab=dump}
C {devices/lab_pin.sym} 1940 3690 0 0 {name=p1207 sig_type=std_logic lab=dump}
N 1900 3720 1900 3720 {lab=s36_15n}
C {devices/lab_pin.sym} 1900 3720 1 0 {name=p1208 sig_type=std_logic lab=s36_15n}
N 1940 3750 1940 3750 {lab=w36_15}
C {devices/lab_pin.sym} 1940 3750 0 0 {name=p1209 sig_type=std_logic lab=w36_15}
N 1940 3720 1940 3720 {lab=vss}
C {devices/lab_pin.sym} 1940 3720 0 0 {name=p1210 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 3920 0 0 {name=xa36_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 3900 1120 3900 {lab=b16}
C {devices/lab_pin.sym} 1120 3900 0 0 {name=p1211 sig_type=std_logic lab=b16}
N 1120 3940 1120 3940 {lab=ref_36}
C {devices/lab_pin.sym} 1120 3940 0 0 {name=p1212 sig_type=std_logic lab=ref_36}
N 1240 3920 1240 3920 {lab=s36_16}
C {devices/lab_pin.sym} 1240 3920 0 0 {name=p1213 sig_type=std_logic lab=s36_16}
C {sg13g2_inv_16.sym} 1380 3920 0 0 {name=xi36_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3920 1340 3920 {lab=s36_16}
C {devices/lab_pin.sym} 1340 3920 0 0 {name=p1214 sig_type=std_logic lab=s36_16}
N 1420 3920 1420 3920 {lab=s36_16n}
C {devices/lab_pin.sym} 1420 3920 0 0 {name=p1215 sig_type=std_logic lab=s36_16n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 3920 0 0 {name=ms36_16
w=8u
l=8u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 3890 1620 3890 {lab=n36_16}
C {devices/lab_pin.sym} 1620 3890 0 0 {name=p1216 sig_type=std_logic lab=n36_16}
N 1580 3920 1580 3920 {lab=vg36}
C {devices/lab_pin.sym} 1580 3920 1 0 {name=p1217 sig_type=std_logic lab=vg36}
N 1620 3950 1620 3950 {lab=vss}
C {devices/lab_pin.sym} 1620 3950 0 0 {name=p1218 sig_type=std_logic lab=vss}
N 1620 3920 1620 3920 {lab=vss}
C {devices/lab_pin.sym} 1620 3920 0 0 {name=p1219 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 3920 0 0 {name=mc36_16
w=8u
l=8u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 3890 1780 3890 {lab=w36_16}
C {devices/lab_pin.sym} 1780 3890 0 0 {name=p1220 sig_type=std_logic lab=w36_16}
N 1740 3920 1740 3920 {lab=vcas}
C {devices/lab_pin.sym} 1740 3920 1 0 {name=p1221 sig_type=std_logic lab=vcas}
N 1780 3950 1780 3950 {lab=n36_16}
C {devices/lab_pin.sym} 1780 3950 0 0 {name=p1222 sig_type=std_logic lab=n36_16}
N 1780 3920 1780 3920 {lab=vss}
C {devices/lab_pin.sym} 1780 3920 0 0 {name=p1223 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3880 0 0 {name=mo36_16
w=8u
l=0.5u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3850 1940 3850 {lab=out}
C {devices/lab_pin.sym} 1940 3850 0 0 {name=p1224 sig_type=std_logic lab=out}
N 1900 3880 1900 3880 {lab=s36_16}
C {devices/lab_pin.sym} 1900 3880 1 0 {name=p1225 sig_type=std_logic lab=s36_16}
N 1940 3910 1940 3910 {lab=w36_16}
C {devices/lab_pin.sym} 1940 3910 0 0 {name=p1226 sig_type=std_logic lab=w36_16}
N 1940 3880 1940 3880 {lab=vss}
C {devices/lab_pin.sym} 1940 3880 0 0 {name=p1227 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 3960 0 0 {name=md36_16
w=8u
l=0.5u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 3930 1940 3930 {lab=dump}
C {devices/lab_pin.sym} 1940 3930 0 0 {name=p1228 sig_type=std_logic lab=dump}
N 1900 3960 1900 3960 {lab=s36_16n}
C {devices/lab_pin.sym} 1900 3960 1 0 {name=p1229 sig_type=std_logic lab=s36_16n}
N 1940 3990 1940 3990 {lab=w36_16}
C {devices/lab_pin.sym} 1940 3990 0 0 {name=p1230 sig_type=std_logic lab=w36_16}
N 1940 3960 1940 3960 {lab=vss}
C {devices/lab_pin.sym} 1940 3960 0 0 {name=p1231 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 4160 0 0 {name=xa36_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 4140 1120 4140 {lab=b17}
C {devices/lab_pin.sym} 1120 4140 0 0 {name=p1232 sig_type=std_logic lab=b17}
N 1120 4180 1120 4180 {lab=ref_36}
C {devices/lab_pin.sym} 1120 4180 0 0 {name=p1233 sig_type=std_logic lab=ref_36}
N 1240 4160 1240 4160 {lab=s36_17}
C {devices/lab_pin.sym} 1240 4160 0 0 {name=p1234 sig_type=std_logic lab=s36_17}
C {sg13g2_inv_16.sym} 1380 4160 0 0 {name=xi36_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4160 1340 4160 {lab=s36_17}
C {devices/lab_pin.sym} 1340 4160 0 0 {name=p1235 sig_type=std_logic lab=s36_17}
N 1420 4160 1420 4160 {lab=s36_17n}
C {devices/lab_pin.sym} 1420 4160 0 0 {name=p1236 sig_type=std_logic lab=s36_17n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 4160 0 0 {name=ms36_17
w=8u
l=8u
ng=1
m=18
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 4130 1620 4130 {lab=n36_17}
C {devices/lab_pin.sym} 1620 4130 0 0 {name=p1237 sig_type=std_logic lab=n36_17}
N 1580 4160 1580 4160 {lab=vg36}
C {devices/lab_pin.sym} 1580 4160 1 0 {name=p1238 sig_type=std_logic lab=vg36}
N 1620 4190 1620 4190 {lab=vss}
C {devices/lab_pin.sym} 1620 4190 0 0 {name=p1239 sig_type=std_logic lab=vss}
N 1620 4160 1620 4160 {lab=vss}
C {devices/lab_pin.sym} 1620 4160 0 0 {name=p1240 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 4160 0 0 {name=mc36_17
w=8u
l=8u
ng=1
m=18
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 4130 1780 4130 {lab=w36_17}
C {devices/lab_pin.sym} 1780 4130 0 0 {name=p1241 sig_type=std_logic lab=w36_17}
N 1740 4160 1740 4160 {lab=vcas}
C {devices/lab_pin.sym} 1740 4160 1 0 {name=p1242 sig_type=std_logic lab=vcas}
N 1780 4190 1780 4190 {lab=n36_17}
C {devices/lab_pin.sym} 1780 4190 0 0 {name=p1243 sig_type=std_logic lab=n36_17}
N 1780 4160 1780 4160 {lab=vss}
C {devices/lab_pin.sym} 1780 4160 0 0 {name=p1244 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4120 0 0 {name=mo36_17
w=8u
l=0.5u
ng=1
m=18
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4090 1940 4090 {lab=out}
C {devices/lab_pin.sym} 1940 4090 0 0 {name=p1245 sig_type=std_logic lab=out}
N 1900 4120 1900 4120 {lab=s36_17}
C {devices/lab_pin.sym} 1900 4120 1 0 {name=p1246 sig_type=std_logic lab=s36_17}
N 1940 4150 1940 4150 {lab=w36_17}
C {devices/lab_pin.sym} 1940 4150 0 0 {name=p1247 sig_type=std_logic lab=w36_17}
N 1940 4120 1940 4120 {lab=vss}
C {devices/lab_pin.sym} 1940 4120 0 0 {name=p1248 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4200 0 0 {name=md36_17
w=8u
l=0.5u
ng=1
m=18
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4170 1940 4170 {lab=dump}
C {devices/lab_pin.sym} 1940 4170 0 0 {name=p1249 sig_type=std_logic lab=dump}
N 1900 4200 1900 4200 {lab=s36_17n}
C {devices/lab_pin.sym} 1900 4200 1 0 {name=p1250 sig_type=std_logic lab=s36_17n}
N 1940 4230 1940 4230 {lab=w36_17}
C {devices/lab_pin.sym} 1940 4230 0 0 {name=p1251 sig_type=std_logic lab=w36_17}
N 1940 4200 1940 4200 {lab=vss}
C {devices/lab_pin.sym} 1940 4200 0 0 {name=p1252 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 4400 0 0 {name=xa36_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 4380 1120 4380 {lab=b18}
C {devices/lab_pin.sym} 1120 4380 0 0 {name=p1253 sig_type=std_logic lab=b18}
N 1120 4420 1120 4420 {lab=ref_36}
C {devices/lab_pin.sym} 1120 4420 0 0 {name=p1254 sig_type=std_logic lab=ref_36}
N 1240 4400 1240 4400 {lab=s36_18}
C {devices/lab_pin.sym} 1240 4400 0 0 {name=p1255 sig_type=std_logic lab=s36_18}
C {sg13g2_inv_16.sym} 1380 4400 0 0 {name=xi36_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4400 1340 4400 {lab=s36_18}
C {devices/lab_pin.sym} 1340 4400 0 0 {name=p1256 sig_type=std_logic lab=s36_18}
N 1420 4400 1420 4400 {lab=s36_18n}
C {devices/lab_pin.sym} 1420 4400 0 0 {name=p1257 sig_type=std_logic lab=s36_18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 4400 0 0 {name=ms36_18
w=8u
l=8u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 4370 1620 4370 {lab=n36_18}
C {devices/lab_pin.sym} 1620 4370 0 0 {name=p1258 sig_type=std_logic lab=n36_18}
N 1580 4400 1580 4400 {lab=vg36}
C {devices/lab_pin.sym} 1580 4400 1 0 {name=p1259 sig_type=std_logic lab=vg36}
N 1620 4430 1620 4430 {lab=vss}
C {devices/lab_pin.sym} 1620 4430 0 0 {name=p1260 sig_type=std_logic lab=vss}
N 1620 4400 1620 4400 {lab=vss}
C {devices/lab_pin.sym} 1620 4400 0 0 {name=p1261 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 4400 0 0 {name=mc36_18
w=8u
l=8u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 4370 1780 4370 {lab=w36_18}
C {devices/lab_pin.sym} 1780 4370 0 0 {name=p1262 sig_type=std_logic lab=w36_18}
N 1740 4400 1740 4400 {lab=vcas}
C {devices/lab_pin.sym} 1740 4400 1 0 {name=p1263 sig_type=std_logic lab=vcas}
N 1780 4430 1780 4430 {lab=n36_18}
C {devices/lab_pin.sym} 1780 4430 0 0 {name=p1264 sig_type=std_logic lab=n36_18}
N 1780 4400 1780 4400 {lab=vss}
C {devices/lab_pin.sym} 1780 4400 0 0 {name=p1265 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4360 0 0 {name=mo36_18
w=8u
l=0.5u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4330 1940 4330 {lab=out}
C {devices/lab_pin.sym} 1940 4330 0 0 {name=p1266 sig_type=std_logic lab=out}
N 1900 4360 1900 4360 {lab=s36_18}
C {devices/lab_pin.sym} 1900 4360 1 0 {name=p1267 sig_type=std_logic lab=s36_18}
N 1940 4390 1940 4390 {lab=w36_18}
C {devices/lab_pin.sym} 1940 4390 0 0 {name=p1268 sig_type=std_logic lab=w36_18}
N 1940 4360 1940 4360 {lab=vss}
C {devices/lab_pin.sym} 1940 4360 0 0 {name=p1269 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4440 0 0 {name=md36_18
w=8u
l=0.5u
ng=1
m=17
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4410 1940 4410 {lab=dump}
C {devices/lab_pin.sym} 1940 4410 0 0 {name=p1270 sig_type=std_logic lab=dump}
N 1900 4440 1900 4440 {lab=s36_18n}
C {devices/lab_pin.sym} 1900 4440 1 0 {name=p1271 sig_type=std_logic lab=s36_18n}
N 1940 4470 1940 4470 {lab=w36_18}
C {devices/lab_pin.sym} 1940 4470 0 0 {name=p1272 sig_type=std_logic lab=w36_18}
N 1940 4440 1940 4440 {lab=vss}
C {devices/lab_pin.sym} 1940 4440 0 0 {name=p1273 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 4640 0 0 {name=xa36_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 4620 1120 4620 {lab=b19}
C {devices/lab_pin.sym} 1120 4620 0 0 {name=p1274 sig_type=std_logic lab=b19}
N 1120 4660 1120 4660 {lab=ref_36}
C {devices/lab_pin.sym} 1120 4660 0 0 {name=p1275 sig_type=std_logic lab=ref_36}
N 1240 4640 1240 4640 {lab=s36_19}
C {devices/lab_pin.sym} 1240 4640 0 0 {name=p1276 sig_type=std_logic lab=s36_19}
C {sg13g2_inv_16.sym} 1380 4640 0 0 {name=xi36_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4640 1340 4640 {lab=s36_19}
C {devices/lab_pin.sym} 1340 4640 0 0 {name=p1277 sig_type=std_logic lab=s36_19}
N 1420 4640 1420 4640 {lab=s36_19n}
C {devices/lab_pin.sym} 1420 4640 0 0 {name=p1278 sig_type=std_logic lab=s36_19n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 4640 0 0 {name=ms36_19
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 4610 1620 4610 {lab=n36_19}
C {devices/lab_pin.sym} 1620 4610 0 0 {name=p1279 sig_type=std_logic lab=n36_19}
N 1580 4640 1580 4640 {lab=vg36}
C {devices/lab_pin.sym} 1580 4640 1 0 {name=p1280 sig_type=std_logic lab=vg36}
N 1620 4670 1620 4670 {lab=vss}
C {devices/lab_pin.sym} 1620 4670 0 0 {name=p1281 sig_type=std_logic lab=vss}
N 1620 4640 1620 4640 {lab=vss}
C {devices/lab_pin.sym} 1620 4640 0 0 {name=p1282 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 4640 0 0 {name=mc36_19
w=8u
l=8u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 4610 1780 4610 {lab=w36_19}
C {devices/lab_pin.sym} 1780 4610 0 0 {name=p1283 sig_type=std_logic lab=w36_19}
N 1740 4640 1740 4640 {lab=vcas}
C {devices/lab_pin.sym} 1740 4640 1 0 {name=p1284 sig_type=std_logic lab=vcas}
N 1780 4670 1780 4670 {lab=n36_19}
C {devices/lab_pin.sym} 1780 4670 0 0 {name=p1285 sig_type=std_logic lab=n36_19}
N 1780 4640 1780 4640 {lab=vss}
C {devices/lab_pin.sym} 1780 4640 0 0 {name=p1286 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4600 0 0 {name=mo36_19
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4570 1940 4570 {lab=out}
C {devices/lab_pin.sym} 1940 4570 0 0 {name=p1287 sig_type=std_logic lab=out}
N 1900 4600 1900 4600 {lab=s36_19}
C {devices/lab_pin.sym} 1900 4600 1 0 {name=p1288 sig_type=std_logic lab=s36_19}
N 1940 4630 1940 4630 {lab=w36_19}
C {devices/lab_pin.sym} 1940 4630 0 0 {name=p1289 sig_type=std_logic lab=w36_19}
N 1940 4600 1940 4600 {lab=vss}
C {devices/lab_pin.sym} 1940 4600 0 0 {name=p1290 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4680 0 0 {name=md36_19
w=8u
l=0.5u
ng=1
m=16
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4650 1940 4650 {lab=dump}
C {devices/lab_pin.sym} 1940 4650 0 0 {name=p1291 sig_type=std_logic lab=dump}
N 1900 4680 1900 4680 {lab=s36_19n}
C {devices/lab_pin.sym} 1900 4680 1 0 {name=p1292 sig_type=std_logic lab=s36_19n}
N 1940 4710 1940 4710 {lab=w36_19}
C {devices/lab_pin.sym} 1940 4710 0 0 {name=p1293 sig_type=std_logic lab=w36_19}
N 1940 4680 1940 4680 {lab=vss}
C {devices/lab_pin.sym} 1940 4680 0 0 {name=p1294 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 4880 0 0 {name=xa36_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 4860 1120 4860 {lab=b20}
C {devices/lab_pin.sym} 1120 4860 0 0 {name=p1295 sig_type=std_logic lab=b20}
N 1120 4900 1120 4900 {lab=ref_36}
C {devices/lab_pin.sym} 1120 4900 0 0 {name=p1296 sig_type=std_logic lab=ref_36}
N 1240 4880 1240 4880 {lab=s36_20}
C {devices/lab_pin.sym} 1240 4880 0 0 {name=p1297 sig_type=std_logic lab=s36_20}
C {sg13g2_inv_16.sym} 1380 4880 0 0 {name=xi36_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4880 1340 4880 {lab=s36_20}
C {devices/lab_pin.sym} 1340 4880 0 0 {name=p1298 sig_type=std_logic lab=s36_20}
N 1420 4880 1420 4880 {lab=s36_20n}
C {devices/lab_pin.sym} 1420 4880 0 0 {name=p1299 sig_type=std_logic lab=s36_20n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 4880 0 0 {name=ms36_20
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 4850 1620 4850 {lab=n36_20}
C {devices/lab_pin.sym} 1620 4850 0 0 {name=p1300 sig_type=std_logic lab=n36_20}
N 1580 4880 1580 4880 {lab=vg36}
C {devices/lab_pin.sym} 1580 4880 1 0 {name=p1301 sig_type=std_logic lab=vg36}
N 1620 4910 1620 4910 {lab=vss}
C {devices/lab_pin.sym} 1620 4910 0 0 {name=p1302 sig_type=std_logic lab=vss}
N 1620 4880 1620 4880 {lab=vss}
C {devices/lab_pin.sym} 1620 4880 0 0 {name=p1303 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 4880 0 0 {name=mc36_20
w=8u
l=8u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 4850 1780 4850 {lab=w36_20}
C {devices/lab_pin.sym} 1780 4850 0 0 {name=p1304 sig_type=std_logic lab=w36_20}
N 1740 4880 1740 4880 {lab=vcas}
C {devices/lab_pin.sym} 1740 4880 1 0 {name=p1305 sig_type=std_logic lab=vcas}
N 1780 4910 1780 4910 {lab=n36_20}
C {devices/lab_pin.sym} 1780 4910 0 0 {name=p1306 sig_type=std_logic lab=n36_20}
N 1780 4880 1780 4880 {lab=vss}
C {devices/lab_pin.sym} 1780 4880 0 0 {name=p1307 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4840 0 0 {name=mo36_20
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4810 1940 4810 {lab=out}
C {devices/lab_pin.sym} 1940 4810 0 0 {name=p1308 sig_type=std_logic lab=out}
N 1900 4840 1900 4840 {lab=s36_20}
C {devices/lab_pin.sym} 1900 4840 1 0 {name=p1309 sig_type=std_logic lab=s36_20}
N 1940 4870 1940 4870 {lab=w36_20}
C {devices/lab_pin.sym} 1940 4870 0 0 {name=p1310 sig_type=std_logic lab=w36_20}
N 1940 4840 1940 4840 {lab=vss}
C {devices/lab_pin.sym} 1940 4840 0 0 {name=p1311 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 4920 0 0 {name=md36_20
w=8u
l=0.5u
ng=1
m=15
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 4890 1940 4890 {lab=dump}
C {devices/lab_pin.sym} 1940 4890 0 0 {name=p1312 sig_type=std_logic lab=dump}
N 1900 4920 1900 4920 {lab=s36_20n}
C {devices/lab_pin.sym} 1900 4920 1 0 {name=p1313 sig_type=std_logic lab=s36_20n}
N 1940 4950 1940 4950 {lab=w36_20}
C {devices/lab_pin.sym} 1940 4950 0 0 {name=p1314 sig_type=std_logic lab=w36_20}
N 1940 4920 1940 4920 {lab=vss}
C {devices/lab_pin.sym} 1940 4920 0 0 {name=p1315 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 5120 0 0 {name=xa36_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 5100 1120 5100 {lab=b21}
C {devices/lab_pin.sym} 1120 5100 0 0 {name=p1316 sig_type=std_logic lab=b21}
N 1120 5140 1120 5140 {lab=ref_36}
C {devices/lab_pin.sym} 1120 5140 0 0 {name=p1317 sig_type=std_logic lab=ref_36}
N 1240 5120 1240 5120 {lab=s36_21}
C {devices/lab_pin.sym} 1240 5120 0 0 {name=p1318 sig_type=std_logic lab=s36_21}
C {sg13g2_inv_16.sym} 1380 5120 0 0 {name=xi36_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5120 1340 5120 {lab=s36_21}
C {devices/lab_pin.sym} 1340 5120 0 0 {name=p1319 sig_type=std_logic lab=s36_21}
N 1420 5120 1420 5120 {lab=s36_21n}
C {devices/lab_pin.sym} 1420 5120 0 0 {name=p1320 sig_type=std_logic lab=s36_21n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 5120 0 0 {name=ms36_21
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 5090 1620 5090 {lab=n36_21}
C {devices/lab_pin.sym} 1620 5090 0 0 {name=p1321 sig_type=std_logic lab=n36_21}
N 1580 5120 1580 5120 {lab=vg36}
C {devices/lab_pin.sym} 1580 5120 1 0 {name=p1322 sig_type=std_logic lab=vg36}
N 1620 5150 1620 5150 {lab=vss}
C {devices/lab_pin.sym} 1620 5150 0 0 {name=p1323 sig_type=std_logic lab=vss}
N 1620 5120 1620 5120 {lab=vss}
C {devices/lab_pin.sym} 1620 5120 0 0 {name=p1324 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 5120 0 0 {name=mc36_21
w=8u
l=8u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 5090 1780 5090 {lab=w36_21}
C {devices/lab_pin.sym} 1780 5090 0 0 {name=p1325 sig_type=std_logic lab=w36_21}
N 1740 5120 1740 5120 {lab=vcas}
C {devices/lab_pin.sym} 1740 5120 1 0 {name=p1326 sig_type=std_logic lab=vcas}
N 1780 5150 1780 5150 {lab=n36_21}
C {devices/lab_pin.sym} 1780 5150 0 0 {name=p1327 sig_type=std_logic lab=n36_21}
N 1780 5120 1780 5120 {lab=vss}
C {devices/lab_pin.sym} 1780 5120 0 0 {name=p1328 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5080 0 0 {name=mo36_21
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5050 1940 5050 {lab=out}
C {devices/lab_pin.sym} 1940 5050 0 0 {name=p1329 sig_type=std_logic lab=out}
N 1900 5080 1900 5080 {lab=s36_21}
C {devices/lab_pin.sym} 1900 5080 1 0 {name=p1330 sig_type=std_logic lab=s36_21}
N 1940 5110 1940 5110 {lab=w36_21}
C {devices/lab_pin.sym} 1940 5110 0 0 {name=p1331 sig_type=std_logic lab=w36_21}
N 1940 5080 1940 5080 {lab=vss}
C {devices/lab_pin.sym} 1940 5080 0 0 {name=p1332 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5160 0 0 {name=md36_21
w=8u
l=0.5u
ng=1
m=14
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5130 1940 5130 {lab=dump}
C {devices/lab_pin.sym} 1940 5130 0 0 {name=p1333 sig_type=std_logic lab=dump}
N 1900 5160 1900 5160 {lab=s36_21n}
C {devices/lab_pin.sym} 1900 5160 1 0 {name=p1334 sig_type=std_logic lab=s36_21n}
N 1940 5190 1940 5190 {lab=w36_21}
C {devices/lab_pin.sym} 1940 5190 0 0 {name=p1335 sig_type=std_logic lab=w36_21}
N 1940 5160 1940 5160 {lab=vss}
C {devices/lab_pin.sym} 1940 5160 0 0 {name=p1336 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 5360 0 0 {name=xa36_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 5340 1120 5340 {lab=b22}
C {devices/lab_pin.sym} 1120 5340 0 0 {name=p1337 sig_type=std_logic lab=b22}
N 1120 5380 1120 5380 {lab=ref_36}
C {devices/lab_pin.sym} 1120 5380 0 0 {name=p1338 sig_type=std_logic lab=ref_36}
N 1240 5360 1240 5360 {lab=s36_22}
C {devices/lab_pin.sym} 1240 5360 0 0 {name=p1339 sig_type=std_logic lab=s36_22}
C {sg13g2_inv_16.sym} 1380 5360 0 0 {name=xi36_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5360 1340 5360 {lab=s36_22}
C {devices/lab_pin.sym} 1340 5360 0 0 {name=p1340 sig_type=std_logic lab=s36_22}
N 1420 5360 1420 5360 {lab=s36_22n}
C {devices/lab_pin.sym} 1420 5360 0 0 {name=p1341 sig_type=std_logic lab=s36_22n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 5360 0 0 {name=ms36_22
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 5330 1620 5330 {lab=n36_22}
C {devices/lab_pin.sym} 1620 5330 0 0 {name=p1342 sig_type=std_logic lab=n36_22}
N 1580 5360 1580 5360 {lab=vg36}
C {devices/lab_pin.sym} 1580 5360 1 0 {name=p1343 sig_type=std_logic lab=vg36}
N 1620 5390 1620 5390 {lab=vss}
C {devices/lab_pin.sym} 1620 5390 0 0 {name=p1344 sig_type=std_logic lab=vss}
N 1620 5360 1620 5360 {lab=vss}
C {devices/lab_pin.sym} 1620 5360 0 0 {name=p1345 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 5360 0 0 {name=mc36_22
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 5330 1780 5330 {lab=w36_22}
C {devices/lab_pin.sym} 1780 5330 0 0 {name=p1346 sig_type=std_logic lab=w36_22}
N 1740 5360 1740 5360 {lab=vcas}
C {devices/lab_pin.sym} 1740 5360 1 0 {name=p1347 sig_type=std_logic lab=vcas}
N 1780 5390 1780 5390 {lab=n36_22}
C {devices/lab_pin.sym} 1780 5390 0 0 {name=p1348 sig_type=std_logic lab=n36_22}
N 1780 5360 1780 5360 {lab=vss}
C {devices/lab_pin.sym} 1780 5360 0 0 {name=p1349 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5320 0 0 {name=mo36_22
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5290 1940 5290 {lab=out}
C {devices/lab_pin.sym} 1940 5290 0 0 {name=p1350 sig_type=std_logic lab=out}
N 1900 5320 1900 5320 {lab=s36_22}
C {devices/lab_pin.sym} 1900 5320 1 0 {name=p1351 sig_type=std_logic lab=s36_22}
N 1940 5350 1940 5350 {lab=w36_22}
C {devices/lab_pin.sym} 1940 5350 0 0 {name=p1352 sig_type=std_logic lab=w36_22}
N 1940 5320 1940 5320 {lab=vss}
C {devices/lab_pin.sym} 1940 5320 0 0 {name=p1353 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5400 0 0 {name=md36_22
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5370 1940 5370 {lab=dump}
C {devices/lab_pin.sym} 1940 5370 0 0 {name=p1354 sig_type=std_logic lab=dump}
N 1900 5400 1900 5400 {lab=s36_22n}
C {devices/lab_pin.sym} 1900 5400 1 0 {name=p1355 sig_type=std_logic lab=s36_22n}
N 1940 5430 1940 5430 {lab=w36_22}
C {devices/lab_pin.sym} 1940 5430 0 0 {name=p1356 sig_type=std_logic lab=w36_22}
N 1940 5400 1940 5400 {lab=vss}
C {devices/lab_pin.sym} 1940 5400 0 0 {name=p1357 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 5600 0 0 {name=xa36_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 5580 1120 5580 {lab=b23}
C {devices/lab_pin.sym} 1120 5580 0 0 {name=p1358 sig_type=std_logic lab=b23}
N 1120 5620 1120 5620 {lab=ref_36}
C {devices/lab_pin.sym} 1120 5620 0 0 {name=p1359 sig_type=std_logic lab=ref_36}
N 1240 5600 1240 5600 {lab=s36_23}
C {devices/lab_pin.sym} 1240 5600 0 0 {name=p1360 sig_type=std_logic lab=s36_23}
C {sg13g2_inv_8.sym} 1380 5600 0 0 {name=xi36_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5600 1340 5600 {lab=s36_23}
C {devices/lab_pin.sym} 1340 5600 0 0 {name=p1361 sig_type=std_logic lab=s36_23}
N 1420 5600 1420 5600 {lab=s36_23n}
C {devices/lab_pin.sym} 1420 5600 0 0 {name=p1362 sig_type=std_logic lab=s36_23n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 5600 0 0 {name=ms36_23
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 5570 1620 5570 {lab=n36_23}
C {devices/lab_pin.sym} 1620 5570 0 0 {name=p1363 sig_type=std_logic lab=n36_23}
N 1580 5600 1580 5600 {lab=vg36}
C {devices/lab_pin.sym} 1580 5600 1 0 {name=p1364 sig_type=std_logic lab=vg36}
N 1620 5630 1620 5630 {lab=vss}
C {devices/lab_pin.sym} 1620 5630 0 0 {name=p1365 sig_type=std_logic lab=vss}
N 1620 5600 1620 5600 {lab=vss}
C {devices/lab_pin.sym} 1620 5600 0 0 {name=p1366 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 5600 0 0 {name=mc36_23
w=8u
l=8u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 5570 1780 5570 {lab=w36_23}
C {devices/lab_pin.sym} 1780 5570 0 0 {name=p1367 sig_type=std_logic lab=w36_23}
N 1740 5600 1740 5600 {lab=vcas}
C {devices/lab_pin.sym} 1740 5600 1 0 {name=p1368 sig_type=std_logic lab=vcas}
N 1780 5630 1780 5630 {lab=n36_23}
C {devices/lab_pin.sym} 1780 5630 0 0 {name=p1369 sig_type=std_logic lab=n36_23}
N 1780 5600 1780 5600 {lab=vss}
C {devices/lab_pin.sym} 1780 5600 0 0 {name=p1370 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5560 0 0 {name=mo36_23
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5530 1940 5530 {lab=out}
C {devices/lab_pin.sym} 1940 5530 0 0 {name=p1371 sig_type=std_logic lab=out}
N 1900 5560 1900 5560 {lab=s36_23}
C {devices/lab_pin.sym} 1900 5560 1 0 {name=p1372 sig_type=std_logic lab=s36_23}
N 1940 5590 1940 5590 {lab=w36_23}
C {devices/lab_pin.sym} 1940 5590 0 0 {name=p1373 sig_type=std_logic lab=w36_23}
N 1940 5560 1940 5560 {lab=vss}
C {devices/lab_pin.sym} 1940 5560 0 0 {name=p1374 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5640 0 0 {name=md36_23
w=8u
l=0.5u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5610 1940 5610 {lab=dump}
C {devices/lab_pin.sym} 1940 5610 0 0 {name=p1375 sig_type=std_logic lab=dump}
N 1900 5640 1900 5640 {lab=s36_23n}
C {devices/lab_pin.sym} 1900 5640 1 0 {name=p1376 sig_type=std_logic lab=s36_23n}
N 1940 5670 1940 5670 {lab=w36_23}
C {devices/lab_pin.sym} 1940 5670 0 0 {name=p1377 sig_type=std_logic lab=w36_23}
N 1940 5640 1940 5640 {lab=vss}
C {devices/lab_pin.sym} 1940 5640 0 0 {name=p1378 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 5840 0 0 {name=xa36_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 5820 1120 5820 {lab=b24}
C {devices/lab_pin.sym} 1120 5820 0 0 {name=p1379 sig_type=std_logic lab=b24}
N 1120 5860 1120 5860 {lab=ref_36}
C {devices/lab_pin.sym} 1120 5860 0 0 {name=p1380 sig_type=std_logic lab=ref_36}
N 1240 5840 1240 5840 {lab=s36_24}
C {devices/lab_pin.sym} 1240 5840 0 0 {name=p1381 sig_type=std_logic lab=s36_24}
C {sg13g2_inv_8.sym} 1380 5840 0 0 {name=xi36_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5840 1340 5840 {lab=s36_24}
C {devices/lab_pin.sym} 1340 5840 0 0 {name=p1382 sig_type=std_logic lab=s36_24}
N 1420 5840 1420 5840 {lab=s36_24n}
C {devices/lab_pin.sym} 1420 5840 0 0 {name=p1383 sig_type=std_logic lab=s36_24n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 5840 0 0 {name=ms36_24
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 5810 1620 5810 {lab=n36_24}
C {devices/lab_pin.sym} 1620 5810 0 0 {name=p1384 sig_type=std_logic lab=n36_24}
N 1580 5840 1580 5840 {lab=vg36}
C {devices/lab_pin.sym} 1580 5840 1 0 {name=p1385 sig_type=std_logic lab=vg36}
N 1620 5870 1620 5870 {lab=vss}
C {devices/lab_pin.sym} 1620 5870 0 0 {name=p1386 sig_type=std_logic lab=vss}
N 1620 5840 1620 5840 {lab=vss}
C {devices/lab_pin.sym} 1620 5840 0 0 {name=p1387 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 5840 0 0 {name=mc36_24
w=8u
l=8u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 5810 1780 5810 {lab=w36_24}
C {devices/lab_pin.sym} 1780 5810 0 0 {name=p1388 sig_type=std_logic lab=w36_24}
N 1740 5840 1740 5840 {lab=vcas}
C {devices/lab_pin.sym} 1740 5840 1 0 {name=p1389 sig_type=std_logic lab=vcas}
N 1780 5870 1780 5870 {lab=n36_24}
C {devices/lab_pin.sym} 1780 5870 0 0 {name=p1390 sig_type=std_logic lab=n36_24}
N 1780 5840 1780 5840 {lab=vss}
C {devices/lab_pin.sym} 1780 5840 0 0 {name=p1391 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5800 0 0 {name=mo36_24
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5770 1940 5770 {lab=out}
C {devices/lab_pin.sym} 1940 5770 0 0 {name=p1392 sig_type=std_logic lab=out}
N 1900 5800 1900 5800 {lab=s36_24}
C {devices/lab_pin.sym} 1900 5800 1 0 {name=p1393 sig_type=std_logic lab=s36_24}
N 1940 5830 1940 5830 {lab=w36_24}
C {devices/lab_pin.sym} 1940 5830 0 0 {name=p1394 sig_type=std_logic lab=w36_24}
N 1940 5800 1940 5800 {lab=vss}
C {devices/lab_pin.sym} 1940 5800 0 0 {name=p1395 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 5880 0 0 {name=md36_24
w=8u
l=0.5u
ng=1
m=11
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 5850 1940 5850 {lab=dump}
C {devices/lab_pin.sym} 1940 5850 0 0 {name=p1396 sig_type=std_logic lab=dump}
N 1900 5880 1900 5880 {lab=s36_24n}
C {devices/lab_pin.sym} 1900 5880 1 0 {name=p1397 sig_type=std_logic lab=s36_24n}
N 1940 5910 1940 5910 {lab=w36_24}
C {devices/lab_pin.sym} 1940 5910 0 0 {name=p1398 sig_type=std_logic lab=w36_24}
N 1940 5880 1940 5880 {lab=vss}
C {devices/lab_pin.sym} 1940 5880 0 0 {name=p1399 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 6080 0 0 {name=xa36_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 6060 1120 6060 {lab=b25}
C {devices/lab_pin.sym} 1120 6060 0 0 {name=p1400 sig_type=std_logic lab=b25}
N 1120 6100 1120 6100 {lab=ref_36}
C {devices/lab_pin.sym} 1120 6100 0 0 {name=p1401 sig_type=std_logic lab=ref_36}
N 1240 6080 1240 6080 {lab=s36_25}
C {devices/lab_pin.sym} 1240 6080 0 0 {name=p1402 sig_type=std_logic lab=s36_25}
C {sg13g2_inv_8.sym} 1380 6080 0 0 {name=xi36_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6080 1340 6080 {lab=s36_25}
C {devices/lab_pin.sym} 1340 6080 0 0 {name=p1403 sig_type=std_logic lab=s36_25}
N 1420 6080 1420 6080 {lab=s36_25n}
C {devices/lab_pin.sym} 1420 6080 0 0 {name=p1404 sig_type=std_logic lab=s36_25n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 6080 0 0 {name=ms36_25
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 6050 1620 6050 {lab=n36_25}
C {devices/lab_pin.sym} 1620 6050 0 0 {name=p1405 sig_type=std_logic lab=n36_25}
N 1580 6080 1580 6080 {lab=vg36}
C {devices/lab_pin.sym} 1580 6080 1 0 {name=p1406 sig_type=std_logic lab=vg36}
N 1620 6110 1620 6110 {lab=vss}
C {devices/lab_pin.sym} 1620 6110 0 0 {name=p1407 sig_type=std_logic lab=vss}
N 1620 6080 1620 6080 {lab=vss}
C {devices/lab_pin.sym} 1620 6080 0 0 {name=p1408 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 6080 0 0 {name=mc36_25
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 6050 1780 6050 {lab=w36_25}
C {devices/lab_pin.sym} 1780 6050 0 0 {name=p1409 sig_type=std_logic lab=w36_25}
N 1740 6080 1740 6080 {lab=vcas}
C {devices/lab_pin.sym} 1740 6080 1 0 {name=p1410 sig_type=std_logic lab=vcas}
N 1780 6110 1780 6110 {lab=n36_25}
C {devices/lab_pin.sym} 1780 6110 0 0 {name=p1411 sig_type=std_logic lab=n36_25}
N 1780 6080 1780 6080 {lab=vss}
C {devices/lab_pin.sym} 1780 6080 0 0 {name=p1412 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6040 0 0 {name=mo36_25
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6010 1940 6010 {lab=out}
C {devices/lab_pin.sym} 1940 6010 0 0 {name=p1413 sig_type=std_logic lab=out}
N 1900 6040 1900 6040 {lab=s36_25}
C {devices/lab_pin.sym} 1900 6040 1 0 {name=p1414 sig_type=std_logic lab=s36_25}
N 1940 6070 1940 6070 {lab=w36_25}
C {devices/lab_pin.sym} 1940 6070 0 0 {name=p1415 sig_type=std_logic lab=w36_25}
N 1940 6040 1940 6040 {lab=vss}
C {devices/lab_pin.sym} 1940 6040 0 0 {name=p1416 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6120 0 0 {name=md36_25
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6090 1940 6090 {lab=dump}
C {devices/lab_pin.sym} 1940 6090 0 0 {name=p1417 sig_type=std_logic lab=dump}
N 1900 6120 1900 6120 {lab=s36_25n}
C {devices/lab_pin.sym} 1900 6120 1 0 {name=p1418 sig_type=std_logic lab=s36_25n}
N 1940 6150 1940 6150 {lab=w36_25}
C {devices/lab_pin.sym} 1940 6150 0 0 {name=p1419 sig_type=std_logic lab=w36_25}
N 1940 6120 1940 6120 {lab=vss}
C {devices/lab_pin.sym} 1940 6120 0 0 {name=p1420 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 6320 0 0 {name=xa36_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 6300 1120 6300 {lab=b26}
C {devices/lab_pin.sym} 1120 6300 0 0 {name=p1421 sig_type=std_logic lab=b26}
N 1120 6340 1120 6340 {lab=ref_36}
C {devices/lab_pin.sym} 1120 6340 0 0 {name=p1422 sig_type=std_logic lab=ref_36}
N 1240 6320 1240 6320 {lab=s36_26}
C {devices/lab_pin.sym} 1240 6320 0 0 {name=p1423 sig_type=std_logic lab=s36_26}
C {sg13g2_inv_8.sym} 1380 6320 0 0 {name=xi36_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6320 1340 6320 {lab=s36_26}
C {devices/lab_pin.sym} 1340 6320 0 0 {name=p1424 sig_type=std_logic lab=s36_26}
N 1420 6320 1420 6320 {lab=s36_26n}
C {devices/lab_pin.sym} 1420 6320 0 0 {name=p1425 sig_type=std_logic lab=s36_26n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 6320 0 0 {name=ms36_26
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 6290 1620 6290 {lab=n36_26}
C {devices/lab_pin.sym} 1620 6290 0 0 {name=p1426 sig_type=std_logic lab=n36_26}
N 1580 6320 1580 6320 {lab=vg36}
C {devices/lab_pin.sym} 1580 6320 1 0 {name=p1427 sig_type=std_logic lab=vg36}
N 1620 6350 1620 6350 {lab=vss}
C {devices/lab_pin.sym} 1620 6350 0 0 {name=p1428 sig_type=std_logic lab=vss}
N 1620 6320 1620 6320 {lab=vss}
C {devices/lab_pin.sym} 1620 6320 0 0 {name=p1429 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 6320 0 0 {name=mc36_26
w=8u
l=8u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 6290 1780 6290 {lab=w36_26}
C {devices/lab_pin.sym} 1780 6290 0 0 {name=p1430 sig_type=std_logic lab=w36_26}
N 1740 6320 1740 6320 {lab=vcas}
C {devices/lab_pin.sym} 1740 6320 1 0 {name=p1431 sig_type=std_logic lab=vcas}
N 1780 6350 1780 6350 {lab=n36_26}
C {devices/lab_pin.sym} 1780 6350 0 0 {name=p1432 sig_type=std_logic lab=n36_26}
N 1780 6320 1780 6320 {lab=vss}
C {devices/lab_pin.sym} 1780 6320 0 0 {name=p1433 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6280 0 0 {name=mo36_26
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6250 1940 6250 {lab=out}
C {devices/lab_pin.sym} 1940 6250 0 0 {name=p1434 sig_type=std_logic lab=out}
N 1900 6280 1900 6280 {lab=s36_26}
C {devices/lab_pin.sym} 1900 6280 1 0 {name=p1435 sig_type=std_logic lab=s36_26}
N 1940 6310 1940 6310 {lab=w36_26}
C {devices/lab_pin.sym} 1940 6310 0 0 {name=p1436 sig_type=std_logic lab=w36_26}
N 1940 6280 1940 6280 {lab=vss}
C {devices/lab_pin.sym} 1940 6280 0 0 {name=p1437 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6360 0 0 {name=md36_26
w=8u
l=0.5u
ng=1
m=9
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6330 1940 6330 {lab=dump}
C {devices/lab_pin.sym} 1940 6330 0 0 {name=p1438 sig_type=std_logic lab=dump}
N 1900 6360 1900 6360 {lab=s36_26n}
C {devices/lab_pin.sym} 1900 6360 1 0 {name=p1439 sig_type=std_logic lab=s36_26n}
N 1940 6390 1940 6390 {lab=w36_26}
C {devices/lab_pin.sym} 1940 6390 0 0 {name=p1440 sig_type=std_logic lab=w36_26}
N 1940 6360 1940 6360 {lab=vss}
C {devices/lab_pin.sym} 1940 6360 0 0 {name=p1441 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 6560 0 0 {name=xa36_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 6540 1120 6540 {lab=b27}
C {devices/lab_pin.sym} 1120 6540 0 0 {name=p1442 sig_type=std_logic lab=b27}
N 1120 6580 1120 6580 {lab=ref_36}
C {devices/lab_pin.sym} 1120 6580 0 0 {name=p1443 sig_type=std_logic lab=ref_36}
N 1240 6560 1240 6560 {lab=s36_27}
C {devices/lab_pin.sym} 1240 6560 0 0 {name=p1444 sig_type=std_logic lab=s36_27}
C {sg13g2_inv_8.sym} 1380 6560 0 0 {name=xi36_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6560 1340 6560 {lab=s36_27}
C {devices/lab_pin.sym} 1340 6560 0 0 {name=p1445 sig_type=std_logic lab=s36_27}
N 1420 6560 1420 6560 {lab=s36_27n}
C {devices/lab_pin.sym} 1420 6560 0 0 {name=p1446 sig_type=std_logic lab=s36_27n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 6560 0 0 {name=ms36_27
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 6530 1620 6530 {lab=n36_27}
C {devices/lab_pin.sym} 1620 6530 0 0 {name=p1447 sig_type=std_logic lab=n36_27}
N 1580 6560 1580 6560 {lab=vg36}
C {devices/lab_pin.sym} 1580 6560 1 0 {name=p1448 sig_type=std_logic lab=vg36}
N 1620 6590 1620 6590 {lab=vss}
C {devices/lab_pin.sym} 1620 6590 0 0 {name=p1449 sig_type=std_logic lab=vss}
N 1620 6560 1620 6560 {lab=vss}
C {devices/lab_pin.sym} 1620 6560 0 0 {name=p1450 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 6560 0 0 {name=mc36_27
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 6530 1780 6530 {lab=w36_27}
C {devices/lab_pin.sym} 1780 6530 0 0 {name=p1451 sig_type=std_logic lab=w36_27}
N 1740 6560 1740 6560 {lab=vcas}
C {devices/lab_pin.sym} 1740 6560 1 0 {name=p1452 sig_type=std_logic lab=vcas}
N 1780 6590 1780 6590 {lab=n36_27}
C {devices/lab_pin.sym} 1780 6590 0 0 {name=p1453 sig_type=std_logic lab=n36_27}
N 1780 6560 1780 6560 {lab=vss}
C {devices/lab_pin.sym} 1780 6560 0 0 {name=p1454 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6520 0 0 {name=mo36_27
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6490 1940 6490 {lab=out}
C {devices/lab_pin.sym} 1940 6490 0 0 {name=p1455 sig_type=std_logic lab=out}
N 1900 6520 1900 6520 {lab=s36_27}
C {devices/lab_pin.sym} 1900 6520 1 0 {name=p1456 sig_type=std_logic lab=s36_27}
N 1940 6550 1940 6550 {lab=w36_27}
C {devices/lab_pin.sym} 1940 6550 0 0 {name=p1457 sig_type=std_logic lab=w36_27}
N 1940 6520 1940 6520 {lab=vss}
C {devices/lab_pin.sym} 1940 6520 0 0 {name=p1458 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6600 0 0 {name=md36_27
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6570 1940 6570 {lab=dump}
C {devices/lab_pin.sym} 1940 6570 0 0 {name=p1459 sig_type=std_logic lab=dump}
N 1900 6600 1900 6600 {lab=s36_27n}
C {devices/lab_pin.sym} 1900 6600 1 0 {name=p1460 sig_type=std_logic lab=s36_27n}
N 1940 6630 1940 6630 {lab=w36_27}
C {devices/lab_pin.sym} 1940 6630 0 0 {name=p1461 sig_type=std_logic lab=w36_27}
N 1940 6600 1940 6600 {lab=vss}
C {devices/lab_pin.sym} 1940 6600 0 0 {name=p1462 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 6800 0 0 {name=xa36_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 6780 1120 6780 {lab=b28}
C {devices/lab_pin.sym} 1120 6780 0 0 {name=p1463 sig_type=std_logic lab=b28}
N 1120 6820 1120 6820 {lab=ref_36}
C {devices/lab_pin.sym} 1120 6820 0 0 {name=p1464 sig_type=std_logic lab=ref_36}
N 1240 6800 1240 6800 {lab=s36_28}
C {devices/lab_pin.sym} 1240 6800 0 0 {name=p1465 sig_type=std_logic lab=s36_28}
C {sg13g2_inv_8.sym} 1380 6800 0 0 {name=xi36_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6800 1340 6800 {lab=s36_28}
C {devices/lab_pin.sym} 1340 6800 0 0 {name=p1466 sig_type=std_logic lab=s36_28}
N 1420 6800 1420 6800 {lab=s36_28n}
C {devices/lab_pin.sym} 1420 6800 0 0 {name=p1467 sig_type=std_logic lab=s36_28n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 6800 0 0 {name=ms36_28
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 6770 1620 6770 {lab=n36_28}
C {devices/lab_pin.sym} 1620 6770 0 0 {name=p1468 sig_type=std_logic lab=n36_28}
N 1580 6800 1580 6800 {lab=vg36}
C {devices/lab_pin.sym} 1580 6800 1 0 {name=p1469 sig_type=std_logic lab=vg36}
N 1620 6830 1620 6830 {lab=vss}
C {devices/lab_pin.sym} 1620 6830 0 0 {name=p1470 sig_type=std_logic lab=vss}
N 1620 6800 1620 6800 {lab=vss}
C {devices/lab_pin.sym} 1620 6800 0 0 {name=p1471 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 6800 0 0 {name=mc36_28
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 6770 1780 6770 {lab=w36_28}
C {devices/lab_pin.sym} 1780 6770 0 0 {name=p1472 sig_type=std_logic lab=w36_28}
N 1740 6800 1740 6800 {lab=vcas}
C {devices/lab_pin.sym} 1740 6800 1 0 {name=p1473 sig_type=std_logic lab=vcas}
N 1780 6830 1780 6830 {lab=n36_28}
C {devices/lab_pin.sym} 1780 6830 0 0 {name=p1474 sig_type=std_logic lab=n36_28}
N 1780 6800 1780 6800 {lab=vss}
C {devices/lab_pin.sym} 1780 6800 0 0 {name=p1475 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6760 0 0 {name=mo36_28
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6730 1940 6730 {lab=out}
C {devices/lab_pin.sym} 1940 6730 0 0 {name=p1476 sig_type=std_logic lab=out}
N 1900 6760 1900 6760 {lab=s36_28}
C {devices/lab_pin.sym} 1900 6760 1 0 {name=p1477 sig_type=std_logic lab=s36_28}
N 1940 6790 1940 6790 {lab=w36_28}
C {devices/lab_pin.sym} 1940 6790 0 0 {name=p1478 sig_type=std_logic lab=w36_28}
N 1940 6760 1940 6760 {lab=vss}
C {devices/lab_pin.sym} 1940 6760 0 0 {name=p1479 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 6840 0 0 {name=md36_28
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6810 1940 6810 {lab=dump}
C {devices/lab_pin.sym} 1940 6810 0 0 {name=p1480 sig_type=std_logic lab=dump}
N 1900 6840 1900 6840 {lab=s36_28n}
C {devices/lab_pin.sym} 1900 6840 1 0 {name=p1481 sig_type=std_logic lab=s36_28n}
N 1940 6870 1940 6870 {lab=w36_28}
C {devices/lab_pin.sym} 1940 6870 0 0 {name=p1482 sig_type=std_logic lab=w36_28}
N 1940 6840 1940 6840 {lab=vss}
C {devices/lab_pin.sym} 1940 6840 0 0 {name=p1483 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 7040 0 0 {name=xa36_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 7020 1120 7020 {lab=b29}
C {devices/lab_pin.sym} 1120 7020 0 0 {name=p1484 sig_type=std_logic lab=b29}
N 1120 7060 1120 7060 {lab=ref_36}
C {devices/lab_pin.sym} 1120 7060 0 0 {name=p1485 sig_type=std_logic lab=ref_36}
N 1240 7040 1240 7040 {lab=s36_29}
C {devices/lab_pin.sym} 1240 7040 0 0 {name=p1486 sig_type=std_logic lab=s36_29}
C {sg13g2_inv_4.sym} 1380 7040 0 0 {name=xi36_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7040 1340 7040 {lab=s36_29}
C {devices/lab_pin.sym} 1340 7040 0 0 {name=p1487 sig_type=std_logic lab=s36_29}
N 1420 7040 1420 7040 {lab=s36_29n}
C {devices/lab_pin.sym} 1420 7040 0 0 {name=p1488 sig_type=std_logic lab=s36_29n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 7040 0 0 {name=ms36_29
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 7010 1620 7010 {lab=n36_29}
C {devices/lab_pin.sym} 1620 7010 0 0 {name=p1489 sig_type=std_logic lab=n36_29}
N 1580 7040 1580 7040 {lab=vg36}
C {devices/lab_pin.sym} 1580 7040 1 0 {name=p1490 sig_type=std_logic lab=vg36}
N 1620 7070 1620 7070 {lab=vss}
C {devices/lab_pin.sym} 1620 7070 0 0 {name=p1491 sig_type=std_logic lab=vss}
N 1620 7040 1620 7040 {lab=vss}
C {devices/lab_pin.sym} 1620 7040 0 0 {name=p1492 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 7040 0 0 {name=mc36_29
w=8u
l=8u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 7010 1780 7010 {lab=w36_29}
C {devices/lab_pin.sym} 1780 7010 0 0 {name=p1493 sig_type=std_logic lab=w36_29}
N 1740 7040 1740 7040 {lab=vcas}
C {devices/lab_pin.sym} 1740 7040 1 0 {name=p1494 sig_type=std_logic lab=vcas}
N 1780 7070 1780 7070 {lab=n36_29}
C {devices/lab_pin.sym} 1780 7070 0 0 {name=p1495 sig_type=std_logic lab=n36_29}
N 1780 7040 1780 7040 {lab=vss}
C {devices/lab_pin.sym} 1780 7040 0 0 {name=p1496 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7000 0 0 {name=mo36_29
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 6970 1940 6970 {lab=out}
C {devices/lab_pin.sym} 1940 6970 0 0 {name=p1497 sig_type=std_logic lab=out}
N 1900 7000 1900 7000 {lab=s36_29}
C {devices/lab_pin.sym} 1900 7000 1 0 {name=p1498 sig_type=std_logic lab=s36_29}
N 1940 7030 1940 7030 {lab=w36_29}
C {devices/lab_pin.sym} 1940 7030 0 0 {name=p1499 sig_type=std_logic lab=w36_29}
N 1940 7000 1940 7000 {lab=vss}
C {devices/lab_pin.sym} 1940 7000 0 0 {name=p1500 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7080 0 0 {name=md36_29
w=8u
l=0.5u
ng=1
m=6
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7050 1940 7050 {lab=dump}
C {devices/lab_pin.sym} 1940 7050 0 0 {name=p1501 sig_type=std_logic lab=dump}
N 1900 7080 1900 7080 {lab=s36_29n}
C {devices/lab_pin.sym} 1900 7080 1 0 {name=p1502 sig_type=std_logic lab=s36_29n}
N 1940 7110 1940 7110 {lab=w36_29}
C {devices/lab_pin.sym} 1940 7110 0 0 {name=p1503 sig_type=std_logic lab=w36_29}
N 1940 7080 1940 7080 {lab=vss}
C {devices/lab_pin.sym} 1940 7080 0 0 {name=p1504 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 7280 0 0 {name=xa36_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 7260 1120 7260 {lab=b30}
C {devices/lab_pin.sym} 1120 7260 0 0 {name=p1505 sig_type=std_logic lab=b30}
N 1120 7300 1120 7300 {lab=ref_36}
C {devices/lab_pin.sym} 1120 7300 0 0 {name=p1506 sig_type=std_logic lab=ref_36}
N 1240 7280 1240 7280 {lab=s36_30}
C {devices/lab_pin.sym} 1240 7280 0 0 {name=p1507 sig_type=std_logic lab=s36_30}
C {sg13g2_inv_4.sym} 1380 7280 0 0 {name=xi36_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7280 1340 7280 {lab=s36_30}
C {devices/lab_pin.sym} 1340 7280 0 0 {name=p1508 sig_type=std_logic lab=s36_30}
N 1420 7280 1420 7280 {lab=s36_30n}
C {devices/lab_pin.sym} 1420 7280 0 0 {name=p1509 sig_type=std_logic lab=s36_30n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 7280 0 0 {name=ms36_30
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 7250 1620 7250 {lab=n36_30}
C {devices/lab_pin.sym} 1620 7250 0 0 {name=p1510 sig_type=std_logic lab=n36_30}
N 1580 7280 1580 7280 {lab=vg36}
C {devices/lab_pin.sym} 1580 7280 1 0 {name=p1511 sig_type=std_logic lab=vg36}
N 1620 7310 1620 7310 {lab=vss}
C {devices/lab_pin.sym} 1620 7310 0 0 {name=p1512 sig_type=std_logic lab=vss}
N 1620 7280 1620 7280 {lab=vss}
C {devices/lab_pin.sym} 1620 7280 0 0 {name=p1513 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 7280 0 0 {name=mc36_30
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 7250 1780 7250 {lab=w36_30}
C {devices/lab_pin.sym} 1780 7250 0 0 {name=p1514 sig_type=std_logic lab=w36_30}
N 1740 7280 1740 7280 {lab=vcas}
C {devices/lab_pin.sym} 1740 7280 1 0 {name=p1515 sig_type=std_logic lab=vcas}
N 1780 7310 1780 7310 {lab=n36_30}
C {devices/lab_pin.sym} 1780 7310 0 0 {name=p1516 sig_type=std_logic lab=n36_30}
N 1780 7280 1780 7280 {lab=vss}
C {devices/lab_pin.sym} 1780 7280 0 0 {name=p1517 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7240 0 0 {name=mo36_30
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7210 1940 7210 {lab=out}
C {devices/lab_pin.sym} 1940 7210 0 0 {name=p1518 sig_type=std_logic lab=out}
N 1900 7240 1900 7240 {lab=s36_30}
C {devices/lab_pin.sym} 1900 7240 1 0 {name=p1519 sig_type=std_logic lab=s36_30}
N 1940 7270 1940 7270 {lab=w36_30}
C {devices/lab_pin.sym} 1940 7270 0 0 {name=p1520 sig_type=std_logic lab=w36_30}
N 1940 7240 1940 7240 {lab=vss}
C {devices/lab_pin.sym} 1940 7240 0 0 {name=p1521 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7320 0 0 {name=md36_30
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7290 1940 7290 {lab=dump}
C {devices/lab_pin.sym} 1940 7290 0 0 {name=p1522 sig_type=std_logic lab=dump}
N 1900 7320 1900 7320 {lab=s36_30n}
C {devices/lab_pin.sym} 1900 7320 1 0 {name=p1523 sig_type=std_logic lab=s36_30n}
N 1940 7350 1940 7350 {lab=w36_30}
C {devices/lab_pin.sym} 1940 7350 0 0 {name=p1524 sig_type=std_logic lab=w36_30}
N 1940 7320 1940 7320 {lab=vss}
C {devices/lab_pin.sym} 1940 7320 0 0 {name=p1525 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 7520 0 0 {name=xa36_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 7500 1120 7500 {lab=b31}
C {devices/lab_pin.sym} 1120 7500 0 0 {name=p1526 sig_type=std_logic lab=b31}
N 1120 7540 1120 7540 {lab=ref_36}
C {devices/lab_pin.sym} 1120 7540 0 0 {name=p1527 sig_type=std_logic lab=ref_36}
N 1240 7520 1240 7520 {lab=s36_31}
C {devices/lab_pin.sym} 1240 7520 0 0 {name=p1528 sig_type=std_logic lab=s36_31}
C {sg13g2_inv_4.sym} 1380 7520 0 0 {name=xi36_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7520 1340 7520 {lab=s36_31}
C {devices/lab_pin.sym} 1340 7520 0 0 {name=p1529 sig_type=std_logic lab=s36_31}
N 1420 7520 1420 7520 {lab=s36_31n}
C {devices/lab_pin.sym} 1420 7520 0 0 {name=p1530 sig_type=std_logic lab=s36_31n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 7520 0 0 {name=ms36_31
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 7490 1620 7490 {lab=n36_31}
C {devices/lab_pin.sym} 1620 7490 0 0 {name=p1531 sig_type=std_logic lab=n36_31}
N 1580 7520 1580 7520 {lab=vg36}
C {devices/lab_pin.sym} 1580 7520 1 0 {name=p1532 sig_type=std_logic lab=vg36}
N 1620 7550 1620 7550 {lab=vss}
C {devices/lab_pin.sym} 1620 7550 0 0 {name=p1533 sig_type=std_logic lab=vss}
N 1620 7520 1620 7520 {lab=vss}
C {devices/lab_pin.sym} 1620 7520 0 0 {name=p1534 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 7520 0 0 {name=mc36_31
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 7490 1780 7490 {lab=w36_31}
C {devices/lab_pin.sym} 1780 7490 0 0 {name=p1535 sig_type=std_logic lab=w36_31}
N 1740 7520 1740 7520 {lab=vcas}
C {devices/lab_pin.sym} 1740 7520 1 0 {name=p1536 sig_type=std_logic lab=vcas}
N 1780 7550 1780 7550 {lab=n36_31}
C {devices/lab_pin.sym} 1780 7550 0 0 {name=p1537 sig_type=std_logic lab=n36_31}
N 1780 7520 1780 7520 {lab=vss}
C {devices/lab_pin.sym} 1780 7520 0 0 {name=p1538 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7480 0 0 {name=mo36_31
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7450 1940 7450 {lab=out}
C {devices/lab_pin.sym} 1940 7450 0 0 {name=p1539 sig_type=std_logic lab=out}
N 1900 7480 1900 7480 {lab=s36_31}
C {devices/lab_pin.sym} 1900 7480 1 0 {name=p1540 sig_type=std_logic lab=s36_31}
N 1940 7510 1940 7510 {lab=w36_31}
C {devices/lab_pin.sym} 1940 7510 0 0 {name=p1541 sig_type=std_logic lab=w36_31}
N 1940 7480 1940 7480 {lab=vss}
C {devices/lab_pin.sym} 1940 7480 0 0 {name=p1542 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7560 0 0 {name=md36_31
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7530 1940 7530 {lab=dump}
C {devices/lab_pin.sym} 1940 7530 0 0 {name=p1543 sig_type=std_logic lab=dump}
N 1900 7560 1900 7560 {lab=s36_31n}
C {devices/lab_pin.sym} 1900 7560 1 0 {name=p1544 sig_type=std_logic lab=s36_31n}
N 1940 7590 1940 7590 {lab=w36_31}
C {devices/lab_pin.sym} 1940 7590 0 0 {name=p1545 sig_type=std_logic lab=w36_31}
N 1940 7560 1940 7560 {lab=vss}
C {devices/lab_pin.sym} 1940 7560 0 0 {name=p1546 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 7760 0 0 {name=xa36_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 7740 1120 7740 {lab=b32}
C {devices/lab_pin.sym} 1120 7740 0 0 {name=p1547 sig_type=std_logic lab=b32}
N 1120 7780 1120 7780 {lab=ref_36}
C {devices/lab_pin.sym} 1120 7780 0 0 {name=p1548 sig_type=std_logic lab=ref_36}
N 1240 7760 1240 7760 {lab=s36_32}
C {devices/lab_pin.sym} 1240 7760 0 0 {name=p1549 sig_type=std_logic lab=s36_32}
C {sg13g2_inv_4.sym} 1380 7760 0 0 {name=xi36_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7760 1340 7760 {lab=s36_32}
C {devices/lab_pin.sym} 1340 7760 0 0 {name=p1550 sig_type=std_logic lab=s36_32}
N 1420 7760 1420 7760 {lab=s36_32n}
C {devices/lab_pin.sym} 1420 7760 0 0 {name=p1551 sig_type=std_logic lab=s36_32n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 7760 0 0 {name=ms36_32
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 7730 1620 7730 {lab=n36_32}
C {devices/lab_pin.sym} 1620 7730 0 0 {name=p1552 sig_type=std_logic lab=n36_32}
N 1580 7760 1580 7760 {lab=vg36}
C {devices/lab_pin.sym} 1580 7760 1 0 {name=p1553 sig_type=std_logic lab=vg36}
N 1620 7790 1620 7790 {lab=vss}
C {devices/lab_pin.sym} 1620 7790 0 0 {name=p1554 sig_type=std_logic lab=vss}
N 1620 7760 1620 7760 {lab=vss}
C {devices/lab_pin.sym} 1620 7760 0 0 {name=p1555 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 7760 0 0 {name=mc36_32
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 7730 1780 7730 {lab=w36_32}
C {devices/lab_pin.sym} 1780 7730 0 0 {name=p1556 sig_type=std_logic lab=w36_32}
N 1740 7760 1740 7760 {lab=vcas}
C {devices/lab_pin.sym} 1740 7760 1 0 {name=p1557 sig_type=std_logic lab=vcas}
N 1780 7790 1780 7790 {lab=n36_32}
C {devices/lab_pin.sym} 1780 7790 0 0 {name=p1558 sig_type=std_logic lab=n36_32}
N 1780 7760 1780 7760 {lab=vss}
C {devices/lab_pin.sym} 1780 7760 0 0 {name=p1559 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7720 0 0 {name=mo36_32
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7690 1940 7690 {lab=out}
C {devices/lab_pin.sym} 1940 7690 0 0 {name=p1560 sig_type=std_logic lab=out}
N 1900 7720 1900 7720 {lab=s36_32}
C {devices/lab_pin.sym} 1900 7720 1 0 {name=p1561 sig_type=std_logic lab=s36_32}
N 1940 7750 1940 7750 {lab=w36_32}
C {devices/lab_pin.sym} 1940 7750 0 0 {name=p1562 sig_type=std_logic lab=w36_32}
N 1940 7720 1940 7720 {lab=vss}
C {devices/lab_pin.sym} 1940 7720 0 0 {name=p1563 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7800 0 0 {name=md36_32
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7770 1940 7770 {lab=dump}
C {devices/lab_pin.sym} 1940 7770 0 0 {name=p1564 sig_type=std_logic lab=dump}
N 1900 7800 1900 7800 {lab=s36_32n}
C {devices/lab_pin.sym} 1900 7800 1 0 {name=p1565 sig_type=std_logic lab=s36_32n}
N 1940 7830 1940 7830 {lab=w36_32}
C {devices/lab_pin.sym} 1940 7830 0 0 {name=p1566 sig_type=std_logic lab=w36_32}
N 1940 7800 1940 7800 {lab=vss}
C {devices/lab_pin.sym} 1940 7800 0 0 {name=p1567 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 8000 0 0 {name=xa36_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 7980 1120 7980 {lab=b33}
C {devices/lab_pin.sym} 1120 7980 0 0 {name=p1568 sig_type=std_logic lab=b33}
N 1120 8020 1120 8020 {lab=ref_36}
C {devices/lab_pin.sym} 1120 8020 0 0 {name=p1569 sig_type=std_logic lab=ref_36}
N 1240 8000 1240 8000 {lab=s36_33}
C {devices/lab_pin.sym} 1240 8000 0 0 {name=p1570 sig_type=std_logic lab=s36_33}
C {sg13g2_inv_2.sym} 1380 8000 0 0 {name=xi36_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8000 1340 8000 {lab=s36_33}
C {devices/lab_pin.sym} 1340 8000 0 0 {name=p1571 sig_type=std_logic lab=s36_33}
N 1420 8000 1420 8000 {lab=s36_33n}
C {devices/lab_pin.sym} 1420 8000 0 0 {name=p1572 sig_type=std_logic lab=s36_33n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 8000 0 0 {name=ms36_33
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 7970 1620 7970 {lab=n36_33}
C {devices/lab_pin.sym} 1620 7970 0 0 {name=p1573 sig_type=std_logic lab=n36_33}
N 1580 8000 1580 8000 {lab=vg36}
C {devices/lab_pin.sym} 1580 8000 1 0 {name=p1574 sig_type=std_logic lab=vg36}
N 1620 8030 1620 8030 {lab=vss}
C {devices/lab_pin.sym} 1620 8030 0 0 {name=p1575 sig_type=std_logic lab=vss}
N 1620 8000 1620 8000 {lab=vss}
C {devices/lab_pin.sym} 1620 8000 0 0 {name=p1576 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 8000 0 0 {name=mc36_33
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 7970 1780 7970 {lab=w36_33}
C {devices/lab_pin.sym} 1780 7970 0 0 {name=p1577 sig_type=std_logic lab=w36_33}
N 1740 8000 1740 8000 {lab=vcas}
C {devices/lab_pin.sym} 1740 8000 1 0 {name=p1578 sig_type=std_logic lab=vcas}
N 1780 8030 1780 8030 {lab=n36_33}
C {devices/lab_pin.sym} 1780 8030 0 0 {name=p1579 sig_type=std_logic lab=n36_33}
N 1780 8000 1780 8000 {lab=vss}
C {devices/lab_pin.sym} 1780 8000 0 0 {name=p1580 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 7960 0 0 {name=mo36_33
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 7930 1940 7930 {lab=out}
C {devices/lab_pin.sym} 1940 7930 0 0 {name=p1581 sig_type=std_logic lab=out}
N 1900 7960 1900 7960 {lab=s36_33}
C {devices/lab_pin.sym} 1900 7960 1 0 {name=p1582 sig_type=std_logic lab=s36_33}
N 1940 7990 1940 7990 {lab=w36_33}
C {devices/lab_pin.sym} 1940 7990 0 0 {name=p1583 sig_type=std_logic lab=w36_33}
N 1940 7960 1940 7960 {lab=vss}
C {devices/lab_pin.sym} 1940 7960 0 0 {name=p1584 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 8040 0 0 {name=md36_33
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 8010 1940 8010 {lab=dump}
C {devices/lab_pin.sym} 1940 8010 0 0 {name=p1585 sig_type=std_logic lab=dump}
N 1900 8040 1900 8040 {lab=s36_33n}
C {devices/lab_pin.sym} 1900 8040 1 0 {name=p1586 sig_type=std_logic lab=s36_33n}
N 1940 8070 1940 8070 {lab=w36_33}
C {devices/lab_pin.sym} 1940 8070 0 0 {name=p1587 sig_type=std_logic lab=w36_33}
N 1940 8040 1940 8040 {lab=vss}
C {devices/lab_pin.sym} 1940 8040 0 0 {name=p1588 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1180 8240 0 0 {name=xa36_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 1120 8220 1120 8220 {lab=b34}
C {devices/lab_pin.sym} 1120 8220 0 0 {name=p1589 sig_type=std_logic lab=b34}
N 1120 8260 1120 8260 {lab=ref_36}
C {devices/lab_pin.sym} 1120 8260 0 0 {name=p1590 sig_type=std_logic lab=ref_36}
N 1240 8240 1240 8240 {lab=s36_34}
C {devices/lab_pin.sym} 1240 8240 0 0 {name=p1591 sig_type=std_logic lab=s36_34}
C {sg13g2_inv_2.sym} 1380 8240 0 0 {name=xi36_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8240 1340 8240 {lab=s36_34}
C {devices/lab_pin.sym} 1340 8240 0 0 {name=p1592 sig_type=std_logic lab=s36_34}
N 1420 8240 1420 8240 {lab=s36_34n}
C {devices/lab_pin.sym} 1420 8240 0 0 {name=p1593 sig_type=std_logic lab=s36_34n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 8240 0 0 {name=ms36_34
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1620 8210 1620 8210 {lab=n36_34}
C {devices/lab_pin.sym} 1620 8210 0 0 {name=p1594 sig_type=std_logic lab=n36_34}
N 1580 8240 1580 8240 {lab=vg36}
C {devices/lab_pin.sym} 1580 8240 1 0 {name=p1595 sig_type=std_logic lab=vg36}
N 1620 8270 1620 8270 {lab=vss}
C {devices/lab_pin.sym} 1620 8270 0 0 {name=p1596 sig_type=std_logic lab=vss}
N 1620 8240 1620 8240 {lab=vss}
C {devices/lab_pin.sym} 1620 8240 0 0 {name=p1597 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1760 8240 0 0 {name=mc36_34
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1780 8210 1780 8210 {lab=w36_34}
C {devices/lab_pin.sym} 1780 8210 0 0 {name=p1598 sig_type=std_logic lab=w36_34}
N 1740 8240 1740 8240 {lab=vcas}
C {devices/lab_pin.sym} 1740 8240 1 0 {name=p1599 sig_type=std_logic lab=vcas}
N 1780 8270 1780 8270 {lab=n36_34}
C {devices/lab_pin.sym} 1780 8270 0 0 {name=p1600 sig_type=std_logic lab=n36_34}
N 1780 8240 1780 8240 {lab=vss}
C {devices/lab_pin.sym} 1780 8240 0 0 {name=p1601 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 8200 0 0 {name=mo36_34
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 8170 1940 8170 {lab=out}
C {devices/lab_pin.sym} 1940 8170 0 0 {name=p1602 sig_type=std_logic lab=out}
N 1900 8200 1900 8200 {lab=s36_34}
C {devices/lab_pin.sym} 1900 8200 1 0 {name=p1603 sig_type=std_logic lab=s36_34}
N 1940 8230 1940 8230 {lab=w36_34}
C {devices/lab_pin.sym} 1940 8230 0 0 {name=p1604 sig_type=std_logic lab=w36_34}
N 1940 8200 1940 8200 {lab=vss}
C {devices/lab_pin.sym} 1940 8200 0 0 {name=p1605 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1920 8280 0 0 {name=md36_34
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1940 8250 1940 8250 {lab=dump}
C {devices/lab_pin.sym} 1940 8250 0 0 {name=p1606 sig_type=std_logic lab=dump}
N 1900 8280 1900 8280 {lab=s36_34n}
C {devices/lab_pin.sym} 1900 8280 1 0 {name=p1607 sig_type=std_logic lab=s36_34n}
N 1940 8310 1940 8310 {lab=w36_34}
C {devices/lab_pin.sym} 1940 8310 0 0 {name=p1608 sig_type=std_logic lab=w36_34}
N 1940 8280 1940 8280 {lab=vss}
C {devices/lab_pin.sym} 1940 8280 0 0 {name=p1609 sig_type=std_logic lab=vss}
