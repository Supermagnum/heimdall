v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.3"}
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
C {sg13g2_buf_8.sym} 160 -520 0 0 {name=xclk4 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -520 120 -520 {lab=clk_b}
C {devices/lab_pin.sym} 120 -520 0 0 {name=p31 sig_type=std_logic lab=clk_b}
N 200 -520 200 -520 {lab=clke}
C {devices/lab_pin.sym} 200 -520 0 0 {name=p32 sig_type=std_logic lab=clke}
C {sg13g2_buf_8.sym} 160 -600 0 0 {name=xclk5 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -600 120 -600 {lab=clk_b}
C {devices/lab_pin.sym} 120 -600 0 0 {name=p33 sig_type=std_logic lab=clk_b}
N 200 -600 200 -600 {lab=clkf}
C {devices/lab_pin.sym} 200 -600 0 0 {name=p34 sig_type=std_logic lab=clkf}
C {sg13g2_buf_8.sym} 160 -680 0 0 {name=xclk6 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -680 120 -680 {lab=clk_b}
C {devices/lab_pin.sym} 120 -680 0 0 {name=p35 sig_type=std_logic lab=clk_b}
N 200 -680 200 -680 {lab=clkg}
C {devices/lab_pin.sym} 200 -680 0 0 {name=p36 sig_type=std_logic lab=clkg}
C {sg13g2_buf_8.sym} 160 -760 0 0 {name=xclk7 VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -760 120 -760 {lab=clk_b}
C {devices/lab_pin.sym} 120 -760 0 0 {name=p37 sig_type=std_logic lab=clk_b}
N 200 -760 200 -760 {lab=clkh}
C {devices/lab_pin.sym} 200 -760 0 0 {name=p38 sig_type=std_logic lab=clkh}
C {sg13g2_inv_1.sym} 0 -80 0 0 {name=xrefi VDD=vdd VSS=vss prefix=sg13g2_}
N -40 -80 -40 -80 {lab=ref_36}
C {devices/lab_pin.sym} -40 -80 0 0 {name=p39 sig_type=std_logic lab=ref_36}
N 40 -80 40 -80 {lab=ref_32}
C {devices/lab_pin.sym} 40 -80 0 0 {name=p40 sig_type=std_logic lab=ref_32}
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
C {devices/lab_pin.sym} -20 10 0 0 {name=p41 sig_type=std_logic lab=vg32}
N -60 40 -60 40 {lab=ref_32}
C {devices/lab_pin.sym} -60 40 1 0 {name=p42 sig_type=std_logic lab=ref_32}
N -20 70 -20 70 {lab=vg}
C {devices/lab_pin.sym} -20 70 0 0 {name=p43 sig_type=std_logic lab=vg}
N -20 40 -20 40 {lab=vss}
C {devices/lab_pin.sym} -20 40 0 0 {name=p44 sig_type=std_logic lab=vss}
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
C {devices/lab_pin.sym} -20 110 0 0 {name=p45 sig_type=std_logic lab=vg32}
N -60 140 -60 140 {lab=ref_36}
C {devices/lab_pin.sym} -60 140 1 0 {name=p46 sig_type=std_logic lab=ref_36}
N -20 170 -20 170 {lab=vss}
C {devices/lab_pin.sym} -20 170 0 0 {name=p47 sig_type=std_logic lab=vss}
N -20 140 -20 140 {lab=vss}
C {devices/lab_pin.sym} -20 140 0 0 {name=p48 sig_type=std_logic lab=vss}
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
C {devices/lab_pin.sym} -20 210 0 0 {name=p49 sig_type=std_logic lab=vg36}
N -60 240 -60 240 {lab=ref_36}
C {devices/lab_pin.sym} -60 240 1 0 {name=p50 sig_type=std_logic lab=ref_36}
N -20 270 -20 270 {lab=vg}
C {devices/lab_pin.sym} -20 270 0 0 {name=p51 sig_type=std_logic lab=vg}
N -20 240 -20 240 {lab=vss}
C {devices/lab_pin.sym} -20 240 0 0 {name=p52 sig_type=std_logic lab=vss}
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
C {devices/lab_pin.sym} -20 310 0 0 {name=p53 sig_type=std_logic lab=vg36}
N -60 340 -60 340 {lab=ref_32}
C {devices/lab_pin.sym} -60 340 1 0 {name=p54 sig_type=std_logic lab=ref_32}
N -20 370 -20 370 {lab=vss}
C {devices/lab_pin.sym} -20 370 0 0 {name=p55 sig_type=std_logic lab=vss}
N -20 340 -20 340 {lab=vss}
C {devices/lab_pin.sym} -20 340 0 0 {name=p56 sig_type=std_logic lab=vss}
C {sg13g2_dfrbp_1.sym} 520 -200 0 0 {name=xrt VDD=vdd VSS=vss prefix=sg13g2_}
N 430 -220 430 -220 {lab=clka}
C {devices/lab_pin.sym} 430 -220 0 0 {name=p57 sig_type=std_logic lab=clka}
N 430 -200 430 -200 {lab=din}
C {devices/lab_pin.sym} 430 -200 0 0 {name=p58 sig_type=std_logic lab=din}
N 430 -180 430 -180 {lab=reset_b}
C {devices/lab_pin.sym} 430 -180 0 0 {name=p59 sig_type=std_logic lab=reset_b}
N 610 -220 610 -220 {lab=b0}
C {devices/lab_pin.sym} 610 -220 0 0 {name=p60 sig_type=std_logic lab=b0}
N 610 -200 610 -200 {lab=b0n}
C {devices/lab_pin.sym} 610 -200 0 0 {name=p61 sig_type=std_logic lab=b0n}
C {sg13g2_dfrbp_1.sym} 740 -200 0 0 {name=xd1 VDD=vdd VSS=vss prefix=sg13g2_}
N 650 -220 650 -220 {lab=clka}
C {devices/lab_pin.sym} 650 -220 0 0 {name=p62 sig_type=std_logic lab=clka}
N 650 -200 650 -200 {lab=b0}
C {devices/lab_pin.sym} 650 -200 0 0 {name=p63 sig_type=std_logic lab=b0}
N 650 -180 650 -180 {lab=reset_b}
C {devices/lab_pin.sym} 650 -180 0 0 {name=p64 sig_type=std_logic lab=reset_b}
N 830 -220 830 -220 {lab=b1}
C {devices/lab_pin.sym} 830 -220 0 0 {name=p65 sig_type=std_logic lab=b1}
N 830 -200 830 -200 {lab=b1n}
C {devices/lab_pin.sym} 830 -200 0 0 {name=p66 sig_type=std_logic lab=b1n}
C {sg13g2_dfrbp_1.sym} 960 -200 0 0 {name=xd2 VDD=vdd VSS=vss prefix=sg13g2_}
N 870 -220 870 -220 {lab=clka}
C {devices/lab_pin.sym} 870 -220 0 0 {name=p67 sig_type=std_logic lab=clka}
N 870 -200 870 -200 {lab=b1}
C {devices/lab_pin.sym} 870 -200 0 0 {name=p68 sig_type=std_logic lab=b1}
N 870 -180 870 -180 {lab=reset_b}
C {devices/lab_pin.sym} 870 -180 0 0 {name=p69 sig_type=std_logic lab=reset_b}
N 1050 -220 1050 -220 {lab=b2}
C {devices/lab_pin.sym} 1050 -220 0 0 {name=p70 sig_type=std_logic lab=b2}
N 1050 -200 1050 -200 {lab=b2n}
C {devices/lab_pin.sym} 1050 -200 0 0 {name=p71 sig_type=std_logic lab=b2n}
C {sg13g2_dfrbp_1.sym} 1180 -200 0 0 {name=xd3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1090 -220 1090 -220 {lab=clka}
C {devices/lab_pin.sym} 1090 -220 0 0 {name=p72 sig_type=std_logic lab=clka}
N 1090 -200 1090 -200 {lab=b2}
C {devices/lab_pin.sym} 1090 -200 0 0 {name=p73 sig_type=std_logic lab=b2}
N 1090 -180 1090 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1090 -180 0 0 {name=p74 sig_type=std_logic lab=reset_b}
N 1270 -220 1270 -220 {lab=b3}
C {devices/lab_pin.sym} 1270 -220 0 0 {name=p75 sig_type=std_logic lab=b3}
N 1270 -200 1270 -200 {lab=b3n}
C {devices/lab_pin.sym} 1270 -200 0 0 {name=p76 sig_type=std_logic lab=b3n}
C {sg13g2_dfrbp_1.sym} 1400 -200 0 0 {name=xd4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1310 -220 1310 -220 {lab=clka}
C {devices/lab_pin.sym} 1310 -220 0 0 {name=p77 sig_type=std_logic lab=clka}
N 1310 -200 1310 -200 {lab=b3}
C {devices/lab_pin.sym} 1310 -200 0 0 {name=p78 sig_type=std_logic lab=b3}
N 1310 -180 1310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1310 -180 0 0 {name=p79 sig_type=std_logic lab=reset_b}
N 1490 -220 1490 -220 {lab=b4}
C {devices/lab_pin.sym} 1490 -220 0 0 {name=p80 sig_type=std_logic lab=b4}
N 1490 -200 1490 -200 {lab=b4n}
C {devices/lab_pin.sym} 1490 -200 0 0 {name=p81 sig_type=std_logic lab=b4n}
C {sg13g2_dfrbp_1.sym} 1620 -200 0 0 {name=xd5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1530 -220 1530 -220 {lab=clka}
C {devices/lab_pin.sym} 1530 -220 0 0 {name=p82 sig_type=std_logic lab=clka}
N 1530 -200 1530 -200 {lab=b4}
C {devices/lab_pin.sym} 1530 -200 0 0 {name=p83 sig_type=std_logic lab=b4}
N 1530 -180 1530 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1530 -180 0 0 {name=p84 sig_type=std_logic lab=reset_b}
N 1710 -220 1710 -220 {lab=b5}
C {devices/lab_pin.sym} 1710 -220 0 0 {name=p85 sig_type=std_logic lab=b5}
N 1710 -200 1710 -200 {lab=b5n}
C {devices/lab_pin.sym} 1710 -200 0 0 {name=p86 sig_type=std_logic lab=b5n}
C {sg13g2_dfrbp_1.sym} 1840 -200 0 0 {name=xd6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1750 -220 1750 -220 {lab=clka}
C {devices/lab_pin.sym} 1750 -220 0 0 {name=p87 sig_type=std_logic lab=clka}
N 1750 -200 1750 -200 {lab=b5}
C {devices/lab_pin.sym} 1750 -200 0 0 {name=p88 sig_type=std_logic lab=b5}
N 1750 -180 1750 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1750 -180 0 0 {name=p89 sig_type=std_logic lab=reset_b}
N 1930 -220 1930 -220 {lab=b6}
C {devices/lab_pin.sym} 1930 -220 0 0 {name=p90 sig_type=std_logic lab=b6}
N 1930 -200 1930 -200 {lab=b6n}
C {devices/lab_pin.sym} 1930 -200 0 0 {name=p91 sig_type=std_logic lab=b6n}
C {sg13g2_dfrbp_1.sym} 2060 -200 0 0 {name=xd7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1970 -220 1970 -220 {lab=clka}
C {devices/lab_pin.sym} 1970 -220 0 0 {name=p92 sig_type=std_logic lab=clka}
N 1970 -200 1970 -200 {lab=b6}
C {devices/lab_pin.sym} 1970 -200 0 0 {name=p93 sig_type=std_logic lab=b6}
N 1970 -180 1970 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1970 -180 0 0 {name=p94 sig_type=std_logic lab=reset_b}
N 2150 -220 2150 -220 {lab=b7}
C {devices/lab_pin.sym} 2150 -220 0 0 {name=p95 sig_type=std_logic lab=b7}
N 2150 -200 2150 -200 {lab=b7n}
C {devices/lab_pin.sym} 2150 -200 0 0 {name=p96 sig_type=std_logic lab=b7n}
C {sg13g2_dfrbp_1.sym} 2280 -200 0 0 {name=xd8 VDD=vdd VSS=vss prefix=sg13g2_}
N 2190 -220 2190 -220 {lab=clka}
C {devices/lab_pin.sym} 2190 -220 0 0 {name=p97 sig_type=std_logic lab=clka}
N 2190 -200 2190 -200 {lab=b7}
C {devices/lab_pin.sym} 2190 -200 0 0 {name=p98 sig_type=std_logic lab=b7}
N 2190 -180 2190 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2190 -180 0 0 {name=p99 sig_type=std_logic lab=reset_b}
N 2370 -220 2370 -220 {lab=b8}
C {devices/lab_pin.sym} 2370 -220 0 0 {name=p100 sig_type=std_logic lab=b8}
N 2370 -200 2370 -200 {lab=b8n}
C {devices/lab_pin.sym} 2370 -200 0 0 {name=p101 sig_type=std_logic lab=b8n}
C {sg13g2_dfrbp_1.sym} 2500 -200 0 0 {name=xd9 VDD=vdd VSS=vss prefix=sg13g2_}
N 2410 -220 2410 -220 {lab=clkb}
C {devices/lab_pin.sym} 2410 -220 0 0 {name=p102 sig_type=std_logic lab=clkb}
N 2410 -200 2410 -200 {lab=b8}
C {devices/lab_pin.sym} 2410 -200 0 0 {name=p103 sig_type=std_logic lab=b8}
N 2410 -180 2410 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2410 -180 0 0 {name=p104 sig_type=std_logic lab=reset_b}
N 2590 -220 2590 -220 {lab=b9}
C {devices/lab_pin.sym} 2590 -220 0 0 {name=p105 sig_type=std_logic lab=b9}
N 2590 -200 2590 -200 {lab=b9n}
C {devices/lab_pin.sym} 2590 -200 0 0 {name=p106 sig_type=std_logic lab=b9n}
C {sg13g2_dfrbp_1.sym} 2720 -200 0 0 {name=xd10 VDD=vdd VSS=vss prefix=sg13g2_}
N 2630 -220 2630 -220 {lab=clkb}
C {devices/lab_pin.sym} 2630 -220 0 0 {name=p107 sig_type=std_logic lab=clkb}
N 2630 -200 2630 -200 {lab=b9}
C {devices/lab_pin.sym} 2630 -200 0 0 {name=p108 sig_type=std_logic lab=b9}
N 2630 -180 2630 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2630 -180 0 0 {name=p109 sig_type=std_logic lab=reset_b}
N 2810 -220 2810 -220 {lab=b10}
C {devices/lab_pin.sym} 2810 -220 0 0 {name=p110 sig_type=std_logic lab=b10}
N 2810 -200 2810 -200 {lab=b10n}
C {devices/lab_pin.sym} 2810 -200 0 0 {name=p111 sig_type=std_logic lab=b10n}
C {sg13g2_dfrbp_1.sym} 2940 -200 0 0 {name=xd11 VDD=vdd VSS=vss prefix=sg13g2_}
N 2850 -220 2850 -220 {lab=clkb}
C {devices/lab_pin.sym} 2850 -220 0 0 {name=p112 sig_type=std_logic lab=clkb}
N 2850 -200 2850 -200 {lab=b10}
C {devices/lab_pin.sym} 2850 -200 0 0 {name=p113 sig_type=std_logic lab=b10}
N 2850 -180 2850 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2850 -180 0 0 {name=p114 sig_type=std_logic lab=reset_b}
N 3030 -220 3030 -220 {lab=b11}
C {devices/lab_pin.sym} 3030 -220 0 0 {name=p115 sig_type=std_logic lab=b11}
N 3030 -200 3030 -200 {lab=b11n}
C {devices/lab_pin.sym} 3030 -200 0 0 {name=p116 sig_type=std_logic lab=b11n}
C {sg13g2_dfrbp_1.sym} 3160 -200 0 0 {name=xd12 VDD=vdd VSS=vss prefix=sg13g2_}
N 3070 -220 3070 -220 {lab=clkb}
C {devices/lab_pin.sym} 3070 -220 0 0 {name=p117 sig_type=std_logic lab=clkb}
N 3070 -200 3070 -200 {lab=b11}
C {devices/lab_pin.sym} 3070 -200 0 0 {name=p118 sig_type=std_logic lab=b11}
N 3070 -180 3070 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3070 -180 0 0 {name=p119 sig_type=std_logic lab=reset_b}
N 3250 -220 3250 -220 {lab=b12}
C {devices/lab_pin.sym} 3250 -220 0 0 {name=p120 sig_type=std_logic lab=b12}
N 3250 -200 3250 -200 {lab=b12n}
C {devices/lab_pin.sym} 3250 -200 0 0 {name=p121 sig_type=std_logic lab=b12n}
C {sg13g2_dfrbp_1.sym} 3380 -200 0 0 {name=xd13 VDD=vdd VSS=vss prefix=sg13g2_}
N 3290 -220 3290 -220 {lab=clkb}
C {devices/lab_pin.sym} 3290 -220 0 0 {name=p122 sig_type=std_logic lab=clkb}
N 3290 -200 3290 -200 {lab=b12}
C {devices/lab_pin.sym} 3290 -200 0 0 {name=p123 sig_type=std_logic lab=b12}
N 3290 -180 3290 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3290 -180 0 0 {name=p124 sig_type=std_logic lab=reset_b}
N 3470 -220 3470 -220 {lab=b13}
C {devices/lab_pin.sym} 3470 -220 0 0 {name=p125 sig_type=std_logic lab=b13}
N 3470 -200 3470 -200 {lab=b13n}
C {devices/lab_pin.sym} 3470 -200 0 0 {name=p126 sig_type=std_logic lab=b13n}
C {sg13g2_dfrbp_1.sym} 3600 -200 0 0 {name=xd14 VDD=vdd VSS=vss prefix=sg13g2_}
N 3510 -220 3510 -220 {lab=clkb}
C {devices/lab_pin.sym} 3510 -220 0 0 {name=p127 sig_type=std_logic lab=clkb}
N 3510 -200 3510 -200 {lab=b13}
C {devices/lab_pin.sym} 3510 -200 0 0 {name=p128 sig_type=std_logic lab=b13}
N 3510 -180 3510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3510 -180 0 0 {name=p129 sig_type=std_logic lab=reset_b}
N 3690 -220 3690 -220 {lab=b14}
C {devices/lab_pin.sym} 3690 -220 0 0 {name=p130 sig_type=std_logic lab=b14}
N 3690 -200 3690 -200 {lab=b14n}
C {devices/lab_pin.sym} 3690 -200 0 0 {name=p131 sig_type=std_logic lab=b14n}
C {sg13g2_dfrbp_1.sym} 3820 -200 0 0 {name=xd15 VDD=vdd VSS=vss prefix=sg13g2_}
N 3730 -220 3730 -220 {lab=clkb}
C {devices/lab_pin.sym} 3730 -220 0 0 {name=p132 sig_type=std_logic lab=clkb}
N 3730 -200 3730 -200 {lab=b14}
C {devices/lab_pin.sym} 3730 -200 0 0 {name=p133 sig_type=std_logic lab=b14}
N 3730 -180 3730 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3730 -180 0 0 {name=p134 sig_type=std_logic lab=reset_b}
N 3910 -220 3910 -220 {lab=b15}
C {devices/lab_pin.sym} 3910 -220 0 0 {name=p135 sig_type=std_logic lab=b15}
N 3910 -200 3910 -200 {lab=b15n}
C {devices/lab_pin.sym} 3910 -200 0 0 {name=p136 sig_type=std_logic lab=b15n}
C {sg13g2_dfrbp_1.sym} 4040 -200 0 0 {name=xd16 VDD=vdd VSS=vss prefix=sg13g2_}
N 3950 -220 3950 -220 {lab=clkb}
C {devices/lab_pin.sym} 3950 -220 0 0 {name=p137 sig_type=std_logic lab=clkb}
N 3950 -200 3950 -200 {lab=b15}
C {devices/lab_pin.sym} 3950 -200 0 0 {name=p138 sig_type=std_logic lab=b15}
N 3950 -180 3950 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3950 -180 0 0 {name=p139 sig_type=std_logic lab=reset_b}
N 4130 -220 4130 -220 {lab=b16}
C {devices/lab_pin.sym} 4130 -220 0 0 {name=p140 sig_type=std_logic lab=b16}
N 4130 -200 4130 -200 {lab=b16n}
C {devices/lab_pin.sym} 4130 -200 0 0 {name=p141 sig_type=std_logic lab=b16n}
C {sg13g2_dfrbp_1.sym} 4260 -200 0 0 {name=xd17 VDD=vdd VSS=vss prefix=sg13g2_}
N 4170 -220 4170 -220 {lab=clkb}
C {devices/lab_pin.sym} 4170 -220 0 0 {name=p142 sig_type=std_logic lab=clkb}
N 4170 -200 4170 -200 {lab=b16}
C {devices/lab_pin.sym} 4170 -200 0 0 {name=p143 sig_type=std_logic lab=b16}
N 4170 -180 4170 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4170 -180 0 0 {name=p144 sig_type=std_logic lab=reset_b}
N 4350 -220 4350 -220 {lab=b17}
C {devices/lab_pin.sym} 4350 -220 0 0 {name=p145 sig_type=std_logic lab=b17}
N 4350 -200 4350 -200 {lab=b17n}
C {devices/lab_pin.sym} 4350 -200 0 0 {name=p146 sig_type=std_logic lab=b17n}
C {sg13g2_dfrbp_1.sym} 4480 -200 0 0 {name=xd18 VDD=vdd VSS=vss prefix=sg13g2_}
N 4390 -220 4390 -220 {lab=clkc}
C {devices/lab_pin.sym} 4390 -220 0 0 {name=p147 sig_type=std_logic lab=clkc}
N 4390 -200 4390 -200 {lab=b17}
C {devices/lab_pin.sym} 4390 -200 0 0 {name=p148 sig_type=std_logic lab=b17}
N 4390 -180 4390 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4390 -180 0 0 {name=p149 sig_type=std_logic lab=reset_b}
N 4570 -220 4570 -220 {lab=b18}
C {devices/lab_pin.sym} 4570 -220 0 0 {name=p150 sig_type=std_logic lab=b18}
N 4570 -200 4570 -200 {lab=b18n}
C {devices/lab_pin.sym} 4570 -200 0 0 {name=p151 sig_type=std_logic lab=b18n}
C {sg13g2_dfrbp_1.sym} 4700 -200 0 0 {name=xd19 VDD=vdd VSS=vss prefix=sg13g2_}
N 4610 -220 4610 -220 {lab=clkc}
C {devices/lab_pin.sym} 4610 -220 0 0 {name=p152 sig_type=std_logic lab=clkc}
N 4610 -200 4610 -200 {lab=b18}
C {devices/lab_pin.sym} 4610 -200 0 0 {name=p153 sig_type=std_logic lab=b18}
N 4610 -180 4610 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4610 -180 0 0 {name=p154 sig_type=std_logic lab=reset_b}
N 4790 -220 4790 -220 {lab=b19}
C {devices/lab_pin.sym} 4790 -220 0 0 {name=p155 sig_type=std_logic lab=b19}
N 4790 -200 4790 -200 {lab=b19n}
C {devices/lab_pin.sym} 4790 -200 0 0 {name=p156 sig_type=std_logic lab=b19n}
C {sg13g2_dfrbp_1.sym} 4920 -200 0 0 {name=xd20 VDD=vdd VSS=vss prefix=sg13g2_}
N 4830 -220 4830 -220 {lab=clkc}
C {devices/lab_pin.sym} 4830 -220 0 0 {name=p157 sig_type=std_logic lab=clkc}
N 4830 -200 4830 -200 {lab=b19}
C {devices/lab_pin.sym} 4830 -200 0 0 {name=p158 sig_type=std_logic lab=b19}
N 4830 -180 4830 -180 {lab=reset_b}
C {devices/lab_pin.sym} 4830 -180 0 0 {name=p159 sig_type=std_logic lab=reset_b}
N 5010 -220 5010 -220 {lab=b20}
C {devices/lab_pin.sym} 5010 -220 0 0 {name=p160 sig_type=std_logic lab=b20}
N 5010 -200 5010 -200 {lab=b20n}
C {devices/lab_pin.sym} 5010 -200 0 0 {name=p161 sig_type=std_logic lab=b20n}
C {sg13g2_dfrbp_1.sym} 5140 -200 0 0 {name=xd21 VDD=vdd VSS=vss prefix=sg13g2_}
N 5050 -220 5050 -220 {lab=clkc}
C {devices/lab_pin.sym} 5050 -220 0 0 {name=p162 sig_type=std_logic lab=clkc}
N 5050 -200 5050 -200 {lab=b20}
C {devices/lab_pin.sym} 5050 -200 0 0 {name=p163 sig_type=std_logic lab=b20}
N 5050 -180 5050 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5050 -180 0 0 {name=p164 sig_type=std_logic lab=reset_b}
N 5230 -220 5230 -220 {lab=b21}
C {devices/lab_pin.sym} 5230 -220 0 0 {name=p165 sig_type=std_logic lab=b21}
N 5230 -200 5230 -200 {lab=b21n}
C {devices/lab_pin.sym} 5230 -200 0 0 {name=p166 sig_type=std_logic lab=b21n}
C {sg13g2_dfrbp_1.sym} 5360 -200 0 0 {name=xd22 VDD=vdd VSS=vss prefix=sg13g2_}
N 5270 -220 5270 -220 {lab=clkc}
C {devices/lab_pin.sym} 5270 -220 0 0 {name=p167 sig_type=std_logic lab=clkc}
N 5270 -200 5270 -200 {lab=b21}
C {devices/lab_pin.sym} 5270 -200 0 0 {name=p168 sig_type=std_logic lab=b21}
N 5270 -180 5270 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5270 -180 0 0 {name=p169 sig_type=std_logic lab=reset_b}
N 5450 -220 5450 -220 {lab=b22}
C {devices/lab_pin.sym} 5450 -220 0 0 {name=p170 sig_type=std_logic lab=b22}
N 5450 -200 5450 -200 {lab=b22n}
C {devices/lab_pin.sym} 5450 -200 0 0 {name=p171 sig_type=std_logic lab=b22n}
C {sg13g2_dfrbp_1.sym} 5580 -200 0 0 {name=xd23 VDD=vdd VSS=vss prefix=sg13g2_}
N 5490 -220 5490 -220 {lab=clkc}
C {devices/lab_pin.sym} 5490 -220 0 0 {name=p172 sig_type=std_logic lab=clkc}
N 5490 -200 5490 -200 {lab=b22}
C {devices/lab_pin.sym} 5490 -200 0 0 {name=p173 sig_type=std_logic lab=b22}
N 5490 -180 5490 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5490 -180 0 0 {name=p174 sig_type=std_logic lab=reset_b}
N 5670 -220 5670 -220 {lab=b23}
C {devices/lab_pin.sym} 5670 -220 0 0 {name=p175 sig_type=std_logic lab=b23}
N 5670 -200 5670 -200 {lab=b23n}
C {devices/lab_pin.sym} 5670 -200 0 0 {name=p176 sig_type=std_logic lab=b23n}
C {sg13g2_dfrbp_1.sym} 5800 -200 0 0 {name=xd24 VDD=vdd VSS=vss prefix=sg13g2_}
N 5710 -220 5710 -220 {lab=clkc}
C {devices/lab_pin.sym} 5710 -220 0 0 {name=p177 sig_type=std_logic lab=clkc}
N 5710 -200 5710 -200 {lab=b23}
C {devices/lab_pin.sym} 5710 -200 0 0 {name=p178 sig_type=std_logic lab=b23}
N 5710 -180 5710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5710 -180 0 0 {name=p179 sig_type=std_logic lab=reset_b}
N 5890 -220 5890 -220 {lab=b24}
C {devices/lab_pin.sym} 5890 -220 0 0 {name=p180 sig_type=std_logic lab=b24}
N 5890 -200 5890 -200 {lab=b24n}
C {devices/lab_pin.sym} 5890 -200 0 0 {name=p181 sig_type=std_logic lab=b24n}
C {sg13g2_dfrbp_1.sym} 6020 -200 0 0 {name=xd25 VDD=vdd VSS=vss prefix=sg13g2_}
N 5930 -220 5930 -220 {lab=clkc}
C {devices/lab_pin.sym} 5930 -220 0 0 {name=p182 sig_type=std_logic lab=clkc}
N 5930 -200 5930 -200 {lab=b24}
C {devices/lab_pin.sym} 5930 -200 0 0 {name=p183 sig_type=std_logic lab=b24}
N 5930 -180 5930 -180 {lab=reset_b}
C {devices/lab_pin.sym} 5930 -180 0 0 {name=p184 sig_type=std_logic lab=reset_b}
N 6110 -220 6110 -220 {lab=b25}
C {devices/lab_pin.sym} 6110 -220 0 0 {name=p185 sig_type=std_logic lab=b25}
N 6110 -200 6110 -200 {lab=b25n}
C {devices/lab_pin.sym} 6110 -200 0 0 {name=p186 sig_type=std_logic lab=b25n}
C {sg13g2_dfrbp_1.sym} 6240 -200 0 0 {name=xd26 VDD=vdd VSS=vss prefix=sg13g2_}
N 6150 -220 6150 -220 {lab=clkc}
C {devices/lab_pin.sym} 6150 -220 0 0 {name=p187 sig_type=std_logic lab=clkc}
N 6150 -200 6150 -200 {lab=b25}
C {devices/lab_pin.sym} 6150 -200 0 0 {name=p188 sig_type=std_logic lab=b25}
N 6150 -180 6150 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6150 -180 0 0 {name=p189 sig_type=std_logic lab=reset_b}
N 6330 -220 6330 -220 {lab=b26}
C {devices/lab_pin.sym} 6330 -220 0 0 {name=p190 sig_type=std_logic lab=b26}
N 6330 -200 6330 -200 {lab=b26n}
C {devices/lab_pin.sym} 6330 -200 0 0 {name=p191 sig_type=std_logic lab=b26n}
C {sg13g2_dfrbp_1.sym} 6460 -200 0 0 {name=xd27 VDD=vdd VSS=vss prefix=sg13g2_}
N 6370 -220 6370 -220 {lab=clkd}
C {devices/lab_pin.sym} 6370 -220 0 0 {name=p192 sig_type=std_logic lab=clkd}
N 6370 -200 6370 -200 {lab=b26}
C {devices/lab_pin.sym} 6370 -200 0 0 {name=p193 sig_type=std_logic lab=b26}
N 6370 -180 6370 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6370 -180 0 0 {name=p194 sig_type=std_logic lab=reset_b}
N 6550 -220 6550 -220 {lab=b27}
C {devices/lab_pin.sym} 6550 -220 0 0 {name=p195 sig_type=std_logic lab=b27}
N 6550 -200 6550 -200 {lab=b27n}
C {devices/lab_pin.sym} 6550 -200 0 0 {name=p196 sig_type=std_logic lab=b27n}
C {sg13g2_dfrbp_1.sym} 6680 -200 0 0 {name=xd28 VDD=vdd VSS=vss prefix=sg13g2_}
N 6590 -220 6590 -220 {lab=clkd}
C {devices/lab_pin.sym} 6590 -220 0 0 {name=p197 sig_type=std_logic lab=clkd}
N 6590 -200 6590 -200 {lab=b27}
C {devices/lab_pin.sym} 6590 -200 0 0 {name=p198 sig_type=std_logic lab=b27}
N 6590 -180 6590 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6590 -180 0 0 {name=p199 sig_type=std_logic lab=reset_b}
N 6770 -220 6770 -220 {lab=b28}
C {devices/lab_pin.sym} 6770 -220 0 0 {name=p200 sig_type=std_logic lab=b28}
N 6770 -200 6770 -200 {lab=b28n}
C {devices/lab_pin.sym} 6770 -200 0 0 {name=p201 sig_type=std_logic lab=b28n}
C {sg13g2_dfrbp_1.sym} 6900 -200 0 0 {name=xd29 VDD=vdd VSS=vss prefix=sg13g2_}
N 6810 -220 6810 -220 {lab=clkd}
C {devices/lab_pin.sym} 6810 -220 0 0 {name=p202 sig_type=std_logic lab=clkd}
N 6810 -200 6810 -200 {lab=b28}
C {devices/lab_pin.sym} 6810 -200 0 0 {name=p203 sig_type=std_logic lab=b28}
N 6810 -180 6810 -180 {lab=reset_b}
C {devices/lab_pin.sym} 6810 -180 0 0 {name=p204 sig_type=std_logic lab=reset_b}
N 6990 -220 6990 -220 {lab=b29}
C {devices/lab_pin.sym} 6990 -220 0 0 {name=p205 sig_type=std_logic lab=b29}
N 6990 -200 6990 -200 {lab=b29n}
C {devices/lab_pin.sym} 6990 -200 0 0 {name=p206 sig_type=std_logic lab=b29n}
C {sg13g2_dfrbp_1.sym} 7120 -200 0 0 {name=xd30 VDD=vdd VSS=vss prefix=sg13g2_}
N 7030 -220 7030 -220 {lab=clkd}
C {devices/lab_pin.sym} 7030 -220 0 0 {name=p207 sig_type=std_logic lab=clkd}
N 7030 -200 7030 -200 {lab=b29}
C {devices/lab_pin.sym} 7030 -200 0 0 {name=p208 sig_type=std_logic lab=b29}
N 7030 -180 7030 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7030 -180 0 0 {name=p209 sig_type=std_logic lab=reset_b}
N 7210 -220 7210 -220 {lab=b30}
C {devices/lab_pin.sym} 7210 -220 0 0 {name=p210 sig_type=std_logic lab=b30}
N 7210 -200 7210 -200 {lab=b30n}
C {devices/lab_pin.sym} 7210 -200 0 0 {name=p211 sig_type=std_logic lab=b30n}
C {sg13g2_dfrbp_1.sym} 7340 -200 0 0 {name=xd31 VDD=vdd VSS=vss prefix=sg13g2_}
N 7250 -220 7250 -220 {lab=clkd}
C {devices/lab_pin.sym} 7250 -220 0 0 {name=p212 sig_type=std_logic lab=clkd}
N 7250 -200 7250 -200 {lab=b30}
C {devices/lab_pin.sym} 7250 -200 0 0 {name=p213 sig_type=std_logic lab=b30}
N 7250 -180 7250 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7250 -180 0 0 {name=p214 sig_type=std_logic lab=reset_b}
N 7430 -220 7430 -220 {lab=b31}
C {devices/lab_pin.sym} 7430 -220 0 0 {name=p215 sig_type=std_logic lab=b31}
N 7430 -200 7430 -200 {lab=b31n}
C {devices/lab_pin.sym} 7430 -200 0 0 {name=p216 sig_type=std_logic lab=b31n}
C {sg13g2_dfrbp_1.sym} 7560 -200 0 0 {name=xd32 VDD=vdd VSS=vss prefix=sg13g2_}
N 7470 -220 7470 -220 {lab=clkd}
C {devices/lab_pin.sym} 7470 -220 0 0 {name=p217 sig_type=std_logic lab=clkd}
N 7470 -200 7470 -200 {lab=b31}
C {devices/lab_pin.sym} 7470 -200 0 0 {name=p218 sig_type=std_logic lab=b31}
N 7470 -180 7470 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7470 -180 0 0 {name=p219 sig_type=std_logic lab=reset_b}
N 7650 -220 7650 -220 {lab=b32}
C {devices/lab_pin.sym} 7650 -220 0 0 {name=p220 sig_type=std_logic lab=b32}
N 7650 -200 7650 -200 {lab=b32n}
C {devices/lab_pin.sym} 7650 -200 0 0 {name=p221 sig_type=std_logic lab=b32n}
C {sg13g2_dfrbp_1.sym} 7780 -200 0 0 {name=xd33 VDD=vdd VSS=vss prefix=sg13g2_}
N 7690 -220 7690 -220 {lab=clkd}
C {devices/lab_pin.sym} 7690 -220 0 0 {name=p222 sig_type=std_logic lab=clkd}
N 7690 -200 7690 -200 {lab=b32}
C {devices/lab_pin.sym} 7690 -200 0 0 {name=p223 sig_type=std_logic lab=b32}
N 7690 -180 7690 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7690 -180 0 0 {name=p224 sig_type=std_logic lab=reset_b}
N 7870 -220 7870 -220 {lab=b33}
C {devices/lab_pin.sym} 7870 -220 0 0 {name=p225 sig_type=std_logic lab=b33}
N 7870 -200 7870 -200 {lab=b33n}
C {devices/lab_pin.sym} 7870 -200 0 0 {name=p226 sig_type=std_logic lab=b33n}
C {sg13g2_dfrbp_1.sym} 8000 -200 0 0 {name=xd34 VDD=vdd VSS=vss prefix=sg13g2_}
N 7910 -220 7910 -220 {lab=clkd}
C {devices/lab_pin.sym} 7910 -220 0 0 {name=p227 sig_type=std_logic lab=clkd}
N 7910 -200 7910 -200 {lab=b33}
C {devices/lab_pin.sym} 7910 -200 0 0 {name=p228 sig_type=std_logic lab=b33}
N 7910 -180 7910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 7910 -180 0 0 {name=p229 sig_type=std_logic lab=reset_b}
N 8090 -220 8090 -220 {lab=b34}
C {devices/lab_pin.sym} 8090 -220 0 0 {name=p230 sig_type=std_logic lab=b34}
N 8090 -200 8090 -200 {lab=b34n}
C {devices/lab_pin.sym} 8090 -200 0 0 {name=p231 sig_type=std_logic lab=b34n}
C {sg13g2_dfrbp_1.sym} 8220 -200 0 0 {name=xd35 VDD=vdd VSS=vss prefix=sg13g2_}
N 8130 -220 8130 -220 {lab=clkd}
C {devices/lab_pin.sym} 8130 -220 0 0 {name=p232 sig_type=std_logic lab=clkd}
N 8130 -200 8130 -200 {lab=b34}
C {devices/lab_pin.sym} 8130 -200 0 0 {name=p233 sig_type=std_logic lab=b34}
N 8130 -180 8130 -180 {lab=reset_b}
C {devices/lab_pin.sym} 8130 -180 0 0 {name=p234 sig_type=std_logic lab=reset_b}
N 8310 -220 8310 -220 {lab=b35}
C {devices/lab_pin.sym} 8310 -220 0 0 {name=p235 sig_type=std_logic lab=b35}
N 8310 -200 8310 -200 {lab=b35n}
C {devices/lab_pin.sym} 8310 -200 0 0 {name=p236 sig_type=std_logic lab=b35n}
C {sg13g2_dfrbp_1.sym} 8440 -200 0 0 {name=xd36 VDD=vdd VSS=vss prefix=sg13g2_}
N 8350 -220 8350 -220 {lab=clke}
C {devices/lab_pin.sym} 8350 -220 0 0 {name=p237 sig_type=std_logic lab=clke}
N 8350 -200 8350 -200 {lab=b35}
C {devices/lab_pin.sym} 8350 -200 0 0 {name=p238 sig_type=std_logic lab=b35}
N 8350 -180 8350 -180 {lab=reset_b}
C {devices/lab_pin.sym} 8350 -180 0 0 {name=p239 sig_type=std_logic lab=reset_b}
N 8530 -220 8530 -220 {lab=b36}
C {devices/lab_pin.sym} 8530 -220 0 0 {name=p240 sig_type=std_logic lab=b36}
N 8530 -200 8530 -200 {lab=b36n}
C {devices/lab_pin.sym} 8530 -200 0 0 {name=p241 sig_type=std_logic lab=b36n}
C {sg13g2_dfrbp_1.sym} 8660 -200 0 0 {name=xd37 VDD=vdd VSS=vss prefix=sg13g2_}
N 8570 -220 8570 -220 {lab=clke}
C {devices/lab_pin.sym} 8570 -220 0 0 {name=p242 sig_type=std_logic lab=clke}
N 8570 -200 8570 -200 {lab=b36}
C {devices/lab_pin.sym} 8570 -200 0 0 {name=p243 sig_type=std_logic lab=b36}
N 8570 -180 8570 -180 {lab=reset_b}
C {devices/lab_pin.sym} 8570 -180 0 0 {name=p244 sig_type=std_logic lab=reset_b}
N 8750 -220 8750 -220 {lab=b37}
C {devices/lab_pin.sym} 8750 -220 0 0 {name=p245 sig_type=std_logic lab=b37}
N 8750 -200 8750 -200 {lab=b37n}
C {devices/lab_pin.sym} 8750 -200 0 0 {name=p246 sig_type=std_logic lab=b37n}
C {sg13g2_dfrbp_1.sym} 8880 -200 0 0 {name=xd38 VDD=vdd VSS=vss prefix=sg13g2_}
N 8790 -220 8790 -220 {lab=clke}
C {devices/lab_pin.sym} 8790 -220 0 0 {name=p247 sig_type=std_logic lab=clke}
N 8790 -200 8790 -200 {lab=b37}
C {devices/lab_pin.sym} 8790 -200 0 0 {name=p248 sig_type=std_logic lab=b37}
N 8790 -180 8790 -180 {lab=reset_b}
C {devices/lab_pin.sym} 8790 -180 0 0 {name=p249 sig_type=std_logic lab=reset_b}
N 8970 -220 8970 -220 {lab=b38}
C {devices/lab_pin.sym} 8970 -220 0 0 {name=p250 sig_type=std_logic lab=b38}
N 8970 -200 8970 -200 {lab=b38n}
C {devices/lab_pin.sym} 8970 -200 0 0 {name=p251 sig_type=std_logic lab=b38n}
C {sg13g2_dfrbp_1.sym} 9100 -200 0 0 {name=xd39 VDD=vdd VSS=vss prefix=sg13g2_}
N 9010 -220 9010 -220 {lab=clke}
C {devices/lab_pin.sym} 9010 -220 0 0 {name=p252 sig_type=std_logic lab=clke}
N 9010 -200 9010 -200 {lab=b38}
C {devices/lab_pin.sym} 9010 -200 0 0 {name=p253 sig_type=std_logic lab=b38}
N 9010 -180 9010 -180 {lab=reset_b}
C {devices/lab_pin.sym} 9010 -180 0 0 {name=p254 sig_type=std_logic lab=reset_b}
N 9190 -220 9190 -220 {lab=b39}
C {devices/lab_pin.sym} 9190 -220 0 0 {name=p255 sig_type=std_logic lab=b39}
N 9190 -200 9190 -200 {lab=b39n}
C {devices/lab_pin.sym} 9190 -200 0 0 {name=p256 sig_type=std_logic lab=b39n}
C {sg13g2_dfrbp_1.sym} 9320 -200 0 0 {name=xd40 VDD=vdd VSS=vss prefix=sg13g2_}
N 9230 -220 9230 -220 {lab=clke}
C {devices/lab_pin.sym} 9230 -220 0 0 {name=p257 sig_type=std_logic lab=clke}
N 9230 -200 9230 -200 {lab=b39}
C {devices/lab_pin.sym} 9230 -200 0 0 {name=p258 sig_type=std_logic lab=b39}
N 9230 -180 9230 -180 {lab=reset_b}
C {devices/lab_pin.sym} 9230 -180 0 0 {name=p259 sig_type=std_logic lab=reset_b}
N 9410 -220 9410 -220 {lab=b40}
C {devices/lab_pin.sym} 9410 -220 0 0 {name=p260 sig_type=std_logic lab=b40}
N 9410 -200 9410 -200 {lab=b40n}
C {devices/lab_pin.sym} 9410 -200 0 0 {name=p261 sig_type=std_logic lab=b40n}
C {sg13g2_dfrbp_1.sym} 9540 -200 0 0 {name=xd41 VDD=vdd VSS=vss prefix=sg13g2_}
N 9450 -220 9450 -220 {lab=clke}
C {devices/lab_pin.sym} 9450 -220 0 0 {name=p262 sig_type=std_logic lab=clke}
N 9450 -200 9450 -200 {lab=b40}
C {devices/lab_pin.sym} 9450 -200 0 0 {name=p263 sig_type=std_logic lab=b40}
N 9450 -180 9450 -180 {lab=reset_b}
C {devices/lab_pin.sym} 9450 -180 0 0 {name=p264 sig_type=std_logic lab=reset_b}
N 9630 -220 9630 -220 {lab=b41}
C {devices/lab_pin.sym} 9630 -220 0 0 {name=p265 sig_type=std_logic lab=b41}
N 9630 -200 9630 -200 {lab=b41n}
C {devices/lab_pin.sym} 9630 -200 0 0 {name=p266 sig_type=std_logic lab=b41n}
C {sg13g2_dfrbp_1.sym} 9760 -200 0 0 {name=xd42 VDD=vdd VSS=vss prefix=sg13g2_}
N 9670 -220 9670 -220 {lab=clke}
C {devices/lab_pin.sym} 9670 -220 0 0 {name=p267 sig_type=std_logic lab=clke}
N 9670 -200 9670 -200 {lab=b41}
C {devices/lab_pin.sym} 9670 -200 0 0 {name=p268 sig_type=std_logic lab=b41}
N 9670 -180 9670 -180 {lab=reset_b}
C {devices/lab_pin.sym} 9670 -180 0 0 {name=p269 sig_type=std_logic lab=reset_b}
N 9850 -220 9850 -220 {lab=b42}
C {devices/lab_pin.sym} 9850 -220 0 0 {name=p270 sig_type=std_logic lab=b42}
N 9850 -200 9850 -200 {lab=b42n}
C {devices/lab_pin.sym} 9850 -200 0 0 {name=p271 sig_type=std_logic lab=b42n}
C {sg13g2_dfrbp_1.sym} 9980 -200 0 0 {name=xd43 VDD=vdd VSS=vss prefix=sg13g2_}
N 9890 -220 9890 -220 {lab=clke}
C {devices/lab_pin.sym} 9890 -220 0 0 {name=p272 sig_type=std_logic lab=clke}
N 9890 -200 9890 -200 {lab=b42}
C {devices/lab_pin.sym} 9890 -200 0 0 {name=p273 sig_type=std_logic lab=b42}
N 9890 -180 9890 -180 {lab=reset_b}
C {devices/lab_pin.sym} 9890 -180 0 0 {name=p274 sig_type=std_logic lab=reset_b}
N 10070 -220 10070 -220 {lab=b43}
C {devices/lab_pin.sym} 10070 -220 0 0 {name=p275 sig_type=std_logic lab=b43}
N 10070 -200 10070 -200 {lab=b43n}
C {devices/lab_pin.sym} 10070 -200 0 0 {name=p276 sig_type=std_logic lab=b43n}
C {sg13g2_dfrbp_1.sym} 10200 -200 0 0 {name=xd44 VDD=vdd VSS=vss prefix=sg13g2_}
N 10110 -220 10110 -220 {lab=clke}
C {devices/lab_pin.sym} 10110 -220 0 0 {name=p277 sig_type=std_logic lab=clke}
N 10110 -200 10110 -200 {lab=b43}
C {devices/lab_pin.sym} 10110 -200 0 0 {name=p278 sig_type=std_logic lab=b43}
N 10110 -180 10110 -180 {lab=reset_b}
C {devices/lab_pin.sym} 10110 -180 0 0 {name=p279 sig_type=std_logic lab=reset_b}
N 10290 -220 10290 -220 {lab=b44}
C {devices/lab_pin.sym} 10290 -220 0 0 {name=p280 sig_type=std_logic lab=b44}
N 10290 -200 10290 -200 {lab=b44n}
C {devices/lab_pin.sym} 10290 -200 0 0 {name=p281 sig_type=std_logic lab=b44n}
C {sg13g2_dfrbp_1.sym} 10420 -200 0 0 {name=xd45 VDD=vdd VSS=vss prefix=sg13g2_}
N 10330 -220 10330 -220 {lab=clkf}
C {devices/lab_pin.sym} 10330 -220 0 0 {name=p282 sig_type=std_logic lab=clkf}
N 10330 -200 10330 -200 {lab=b44}
C {devices/lab_pin.sym} 10330 -200 0 0 {name=p283 sig_type=std_logic lab=b44}
N 10330 -180 10330 -180 {lab=reset_b}
C {devices/lab_pin.sym} 10330 -180 0 0 {name=p284 sig_type=std_logic lab=reset_b}
N 10510 -220 10510 -220 {lab=b45}
C {devices/lab_pin.sym} 10510 -220 0 0 {name=p285 sig_type=std_logic lab=b45}
N 10510 -200 10510 -200 {lab=b45n}
C {devices/lab_pin.sym} 10510 -200 0 0 {name=p286 sig_type=std_logic lab=b45n}
C {sg13g2_dfrbp_1.sym} 10640 -200 0 0 {name=xd46 VDD=vdd VSS=vss prefix=sg13g2_}
N 10550 -220 10550 -220 {lab=clkf}
C {devices/lab_pin.sym} 10550 -220 0 0 {name=p287 sig_type=std_logic lab=clkf}
N 10550 -200 10550 -200 {lab=b45}
C {devices/lab_pin.sym} 10550 -200 0 0 {name=p288 sig_type=std_logic lab=b45}
N 10550 -180 10550 -180 {lab=reset_b}
C {devices/lab_pin.sym} 10550 -180 0 0 {name=p289 sig_type=std_logic lab=reset_b}
N 10730 -220 10730 -220 {lab=b46}
C {devices/lab_pin.sym} 10730 -220 0 0 {name=p290 sig_type=std_logic lab=b46}
N 10730 -200 10730 -200 {lab=b46n}
C {devices/lab_pin.sym} 10730 -200 0 0 {name=p291 sig_type=std_logic lab=b46n}
C {sg13g2_dfrbp_1.sym} 10860 -200 0 0 {name=xd47 VDD=vdd VSS=vss prefix=sg13g2_}
N 10770 -220 10770 -220 {lab=clkf}
C {devices/lab_pin.sym} 10770 -220 0 0 {name=p292 sig_type=std_logic lab=clkf}
N 10770 -200 10770 -200 {lab=b46}
C {devices/lab_pin.sym} 10770 -200 0 0 {name=p293 sig_type=std_logic lab=b46}
N 10770 -180 10770 -180 {lab=reset_b}
C {devices/lab_pin.sym} 10770 -180 0 0 {name=p294 sig_type=std_logic lab=reset_b}
N 10950 -220 10950 -220 {lab=b47}
C {devices/lab_pin.sym} 10950 -220 0 0 {name=p295 sig_type=std_logic lab=b47}
N 10950 -200 10950 -200 {lab=b47n}
C {devices/lab_pin.sym} 10950 -200 0 0 {name=p296 sig_type=std_logic lab=b47n}
C {sg13g2_dfrbp_1.sym} 11080 -200 0 0 {name=xd48 VDD=vdd VSS=vss prefix=sg13g2_}
N 10990 -220 10990 -220 {lab=clkf}
C {devices/lab_pin.sym} 10990 -220 0 0 {name=p297 sig_type=std_logic lab=clkf}
N 10990 -200 10990 -200 {lab=b47}
C {devices/lab_pin.sym} 10990 -200 0 0 {name=p298 sig_type=std_logic lab=b47}
N 10990 -180 10990 -180 {lab=reset_b}
C {devices/lab_pin.sym} 10990 -180 0 0 {name=p299 sig_type=std_logic lab=reset_b}
N 11170 -220 11170 -220 {lab=b48}
C {devices/lab_pin.sym} 11170 -220 0 0 {name=p300 sig_type=std_logic lab=b48}
N 11170 -200 11170 -200 {lab=b48n}
C {devices/lab_pin.sym} 11170 -200 0 0 {name=p301 sig_type=std_logic lab=b48n}
C {sg13g2_dfrbp_1.sym} 11300 -200 0 0 {name=xd49 VDD=vdd VSS=vss prefix=sg13g2_}
N 11210 -220 11210 -220 {lab=clkf}
C {devices/lab_pin.sym} 11210 -220 0 0 {name=p302 sig_type=std_logic lab=clkf}
N 11210 -200 11210 -200 {lab=b48}
C {devices/lab_pin.sym} 11210 -200 0 0 {name=p303 sig_type=std_logic lab=b48}
N 11210 -180 11210 -180 {lab=reset_b}
C {devices/lab_pin.sym} 11210 -180 0 0 {name=p304 sig_type=std_logic lab=reset_b}
N 11390 -220 11390 -220 {lab=b49}
C {devices/lab_pin.sym} 11390 -220 0 0 {name=p305 sig_type=std_logic lab=b49}
N 11390 -200 11390 -200 {lab=b49n}
C {devices/lab_pin.sym} 11390 -200 0 0 {name=p306 sig_type=std_logic lab=b49n}
C {sg13g2_dfrbp_1.sym} 11520 -200 0 0 {name=xd50 VDD=vdd VSS=vss prefix=sg13g2_}
N 11430 -220 11430 -220 {lab=clkf}
C {devices/lab_pin.sym} 11430 -220 0 0 {name=p307 sig_type=std_logic lab=clkf}
N 11430 -200 11430 -200 {lab=b49}
C {devices/lab_pin.sym} 11430 -200 0 0 {name=p308 sig_type=std_logic lab=b49}
N 11430 -180 11430 -180 {lab=reset_b}
C {devices/lab_pin.sym} 11430 -180 0 0 {name=p309 sig_type=std_logic lab=reset_b}
N 11610 -220 11610 -220 {lab=b50}
C {devices/lab_pin.sym} 11610 -220 0 0 {name=p310 sig_type=std_logic lab=b50}
N 11610 -200 11610 -200 {lab=b50n}
C {devices/lab_pin.sym} 11610 -200 0 0 {name=p311 sig_type=std_logic lab=b50n}
C {sg13g2_dfrbp_1.sym} 11740 -200 0 0 {name=xd51 VDD=vdd VSS=vss prefix=sg13g2_}
N 11650 -220 11650 -220 {lab=clkf}
C {devices/lab_pin.sym} 11650 -220 0 0 {name=p312 sig_type=std_logic lab=clkf}
N 11650 -200 11650 -200 {lab=b50}
C {devices/lab_pin.sym} 11650 -200 0 0 {name=p313 sig_type=std_logic lab=b50}
N 11650 -180 11650 -180 {lab=reset_b}
C {devices/lab_pin.sym} 11650 -180 0 0 {name=p314 sig_type=std_logic lab=reset_b}
N 11830 -220 11830 -220 {lab=b51}
C {devices/lab_pin.sym} 11830 -220 0 0 {name=p315 sig_type=std_logic lab=b51}
N 11830 -200 11830 -200 {lab=b51n}
C {devices/lab_pin.sym} 11830 -200 0 0 {name=p316 sig_type=std_logic lab=b51n}
C {sg13g2_dfrbp_1.sym} 11960 -200 0 0 {name=xd52 VDD=vdd VSS=vss prefix=sg13g2_}
N 11870 -220 11870 -220 {lab=clkf}
C {devices/lab_pin.sym} 11870 -220 0 0 {name=p317 sig_type=std_logic lab=clkf}
N 11870 -200 11870 -200 {lab=b51}
C {devices/lab_pin.sym} 11870 -200 0 0 {name=p318 sig_type=std_logic lab=b51}
N 11870 -180 11870 -180 {lab=reset_b}
C {devices/lab_pin.sym} 11870 -180 0 0 {name=p319 sig_type=std_logic lab=reset_b}
N 12050 -220 12050 -220 {lab=b52}
C {devices/lab_pin.sym} 12050 -220 0 0 {name=p320 sig_type=std_logic lab=b52}
N 12050 -200 12050 -200 {lab=b52n}
C {devices/lab_pin.sym} 12050 -200 0 0 {name=p321 sig_type=std_logic lab=b52n}
C {sg13g2_dfrbp_1.sym} 12180 -200 0 0 {name=xd53 VDD=vdd VSS=vss prefix=sg13g2_}
N 12090 -220 12090 -220 {lab=clkf}
C {devices/lab_pin.sym} 12090 -220 0 0 {name=p322 sig_type=std_logic lab=clkf}
N 12090 -200 12090 -200 {lab=b52}
C {devices/lab_pin.sym} 12090 -200 0 0 {name=p323 sig_type=std_logic lab=b52}
N 12090 -180 12090 -180 {lab=reset_b}
C {devices/lab_pin.sym} 12090 -180 0 0 {name=p324 sig_type=std_logic lab=reset_b}
N 12270 -220 12270 -220 {lab=b53}
C {devices/lab_pin.sym} 12270 -220 0 0 {name=p325 sig_type=std_logic lab=b53}
N 12270 -200 12270 -200 {lab=b53n}
C {devices/lab_pin.sym} 12270 -200 0 0 {name=p326 sig_type=std_logic lab=b53n}
C {sg13g2_dfrbp_1.sym} 12400 -200 0 0 {name=xd54 VDD=vdd VSS=vss prefix=sg13g2_}
N 12310 -220 12310 -220 {lab=clkg}
C {devices/lab_pin.sym} 12310 -220 0 0 {name=p327 sig_type=std_logic lab=clkg}
N 12310 -200 12310 -200 {lab=b53}
C {devices/lab_pin.sym} 12310 -200 0 0 {name=p328 sig_type=std_logic lab=b53}
N 12310 -180 12310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 12310 -180 0 0 {name=p329 sig_type=std_logic lab=reset_b}
N 12490 -220 12490 -220 {lab=b54}
C {devices/lab_pin.sym} 12490 -220 0 0 {name=p330 sig_type=std_logic lab=b54}
N 12490 -200 12490 -200 {lab=b54n}
C {devices/lab_pin.sym} 12490 -200 0 0 {name=p331 sig_type=std_logic lab=b54n}
C {sg13g2_dfrbp_1.sym} 12620 -200 0 0 {name=xd55 VDD=vdd VSS=vss prefix=sg13g2_}
N 12530 -220 12530 -220 {lab=clkg}
C {devices/lab_pin.sym} 12530 -220 0 0 {name=p332 sig_type=std_logic lab=clkg}
N 12530 -200 12530 -200 {lab=b54}
C {devices/lab_pin.sym} 12530 -200 0 0 {name=p333 sig_type=std_logic lab=b54}
N 12530 -180 12530 -180 {lab=reset_b}
C {devices/lab_pin.sym} 12530 -180 0 0 {name=p334 sig_type=std_logic lab=reset_b}
N 12710 -220 12710 -220 {lab=b55}
C {devices/lab_pin.sym} 12710 -220 0 0 {name=p335 sig_type=std_logic lab=b55}
N 12710 -200 12710 -200 {lab=b55n}
C {devices/lab_pin.sym} 12710 -200 0 0 {name=p336 sig_type=std_logic lab=b55n}
C {sg13g2_dfrbp_1.sym} 12840 -200 0 0 {name=xd56 VDD=vdd VSS=vss prefix=sg13g2_}
N 12750 -220 12750 -220 {lab=clkg}
C {devices/lab_pin.sym} 12750 -220 0 0 {name=p337 sig_type=std_logic lab=clkg}
N 12750 -200 12750 -200 {lab=b55}
C {devices/lab_pin.sym} 12750 -200 0 0 {name=p338 sig_type=std_logic lab=b55}
N 12750 -180 12750 -180 {lab=reset_b}
C {devices/lab_pin.sym} 12750 -180 0 0 {name=p339 sig_type=std_logic lab=reset_b}
N 12930 -220 12930 -220 {lab=b56}
C {devices/lab_pin.sym} 12930 -220 0 0 {name=p340 sig_type=std_logic lab=b56}
N 12930 -200 12930 -200 {lab=b56n}
C {devices/lab_pin.sym} 12930 -200 0 0 {name=p341 sig_type=std_logic lab=b56n}
C {sg13g2_dfrbp_1.sym} 13060 -200 0 0 {name=xd57 VDD=vdd VSS=vss prefix=sg13g2_}
N 12970 -220 12970 -220 {lab=clkg}
C {devices/lab_pin.sym} 12970 -220 0 0 {name=p342 sig_type=std_logic lab=clkg}
N 12970 -200 12970 -200 {lab=b56}
C {devices/lab_pin.sym} 12970 -200 0 0 {name=p343 sig_type=std_logic lab=b56}
N 12970 -180 12970 -180 {lab=reset_b}
C {devices/lab_pin.sym} 12970 -180 0 0 {name=p344 sig_type=std_logic lab=reset_b}
N 13150 -220 13150 -220 {lab=b57}
C {devices/lab_pin.sym} 13150 -220 0 0 {name=p345 sig_type=std_logic lab=b57}
N 13150 -200 13150 -200 {lab=b57n}
C {devices/lab_pin.sym} 13150 -200 0 0 {name=p346 sig_type=std_logic lab=b57n}
C {sg13g2_dfrbp_1.sym} 13280 -200 0 0 {name=xd58 VDD=vdd VSS=vss prefix=sg13g2_}
N 13190 -220 13190 -220 {lab=clkg}
C {devices/lab_pin.sym} 13190 -220 0 0 {name=p347 sig_type=std_logic lab=clkg}
N 13190 -200 13190 -200 {lab=b57}
C {devices/lab_pin.sym} 13190 -200 0 0 {name=p348 sig_type=std_logic lab=b57}
N 13190 -180 13190 -180 {lab=reset_b}
C {devices/lab_pin.sym} 13190 -180 0 0 {name=p349 sig_type=std_logic lab=reset_b}
N 13370 -220 13370 -220 {lab=b58}
C {devices/lab_pin.sym} 13370 -220 0 0 {name=p350 sig_type=std_logic lab=b58}
N 13370 -200 13370 -200 {lab=b58n}
C {devices/lab_pin.sym} 13370 -200 0 0 {name=p351 sig_type=std_logic lab=b58n}
C {sg13g2_dfrbp_1.sym} 13500 -200 0 0 {name=xd59 VDD=vdd VSS=vss prefix=sg13g2_}
N 13410 -220 13410 -220 {lab=clkg}
C {devices/lab_pin.sym} 13410 -220 0 0 {name=p352 sig_type=std_logic lab=clkg}
N 13410 -200 13410 -200 {lab=b58}
C {devices/lab_pin.sym} 13410 -200 0 0 {name=p353 sig_type=std_logic lab=b58}
N 13410 -180 13410 -180 {lab=reset_b}
C {devices/lab_pin.sym} 13410 -180 0 0 {name=p354 sig_type=std_logic lab=reset_b}
N 13590 -220 13590 -220 {lab=b59}
C {devices/lab_pin.sym} 13590 -220 0 0 {name=p355 sig_type=std_logic lab=b59}
N 13590 -200 13590 -200 {lab=b59n}
C {devices/lab_pin.sym} 13590 -200 0 0 {name=p356 sig_type=std_logic lab=b59n}
C {sg13g2_dfrbp_1.sym} 13720 -200 0 0 {name=xd60 VDD=vdd VSS=vss prefix=sg13g2_}
N 13630 -220 13630 -220 {lab=clkg}
C {devices/lab_pin.sym} 13630 -220 0 0 {name=p357 sig_type=std_logic lab=clkg}
N 13630 -200 13630 -200 {lab=b59}
C {devices/lab_pin.sym} 13630 -200 0 0 {name=p358 sig_type=std_logic lab=b59}
N 13630 -180 13630 -180 {lab=reset_b}
C {devices/lab_pin.sym} 13630 -180 0 0 {name=p359 sig_type=std_logic lab=reset_b}
N 13810 -220 13810 -220 {lab=b60}
C {devices/lab_pin.sym} 13810 -220 0 0 {name=p360 sig_type=std_logic lab=b60}
N 13810 -200 13810 -200 {lab=b60n}
C {devices/lab_pin.sym} 13810 -200 0 0 {name=p361 sig_type=std_logic lab=b60n}
C {sg13g2_dfrbp_1.sym} 13940 -200 0 0 {name=xd61 VDD=vdd VSS=vss prefix=sg13g2_}
N 13850 -220 13850 -220 {lab=clkg}
C {devices/lab_pin.sym} 13850 -220 0 0 {name=p362 sig_type=std_logic lab=clkg}
N 13850 -200 13850 -200 {lab=b60}
C {devices/lab_pin.sym} 13850 -200 0 0 {name=p363 sig_type=std_logic lab=b60}
N 13850 -180 13850 -180 {lab=reset_b}
C {devices/lab_pin.sym} 13850 -180 0 0 {name=p364 sig_type=std_logic lab=reset_b}
N 14030 -220 14030 -220 {lab=b61}
C {devices/lab_pin.sym} 14030 -220 0 0 {name=p365 sig_type=std_logic lab=b61}
N 14030 -200 14030 -200 {lab=b61n}
C {devices/lab_pin.sym} 14030 -200 0 0 {name=p366 sig_type=std_logic lab=b61n}
C {sg13g2_dfrbp_1.sym} 14160 -200 0 0 {name=xd62 VDD=vdd VSS=vss prefix=sg13g2_}
N 14070 -220 14070 -220 {lab=clkg}
C {devices/lab_pin.sym} 14070 -220 0 0 {name=p367 sig_type=std_logic lab=clkg}
N 14070 -200 14070 -200 {lab=b61}
C {devices/lab_pin.sym} 14070 -200 0 0 {name=p368 sig_type=std_logic lab=b61}
N 14070 -180 14070 -180 {lab=reset_b}
C {devices/lab_pin.sym} 14070 -180 0 0 {name=p369 sig_type=std_logic lab=reset_b}
N 14250 -220 14250 -220 {lab=b62}
C {devices/lab_pin.sym} 14250 -220 0 0 {name=p370 sig_type=std_logic lab=b62}
N 14250 -200 14250 -200 {lab=b62n}
C {devices/lab_pin.sym} 14250 -200 0 0 {name=p371 sig_type=std_logic lab=b62n}
C {sg13g2_dfrbp_1.sym} 14380 -200 0 0 {name=xd63 VDD=vdd VSS=vss prefix=sg13g2_}
N 14290 -220 14290 -220 {lab=clkh}
C {devices/lab_pin.sym} 14290 -220 0 0 {name=p372 sig_type=std_logic lab=clkh}
N 14290 -200 14290 -200 {lab=b62}
C {devices/lab_pin.sym} 14290 -200 0 0 {name=p373 sig_type=std_logic lab=b62}
N 14290 -180 14290 -180 {lab=reset_b}
C {devices/lab_pin.sym} 14290 -180 0 0 {name=p374 sig_type=std_logic lab=reset_b}
N 14470 -220 14470 -220 {lab=b63}
C {devices/lab_pin.sym} 14470 -220 0 0 {name=p375 sig_type=std_logic lab=b63}
N 14470 -200 14470 -200 {lab=b63n}
C {devices/lab_pin.sym} 14470 -200 0 0 {name=p376 sig_type=std_logic lab=b63n}
C {sg13g2_dfrbp_1.sym} 14600 -200 0 0 {name=xd64 VDD=vdd VSS=vss prefix=sg13g2_}
N 14510 -220 14510 -220 {lab=clkh}
C {devices/lab_pin.sym} 14510 -220 0 0 {name=p377 sig_type=std_logic lab=clkh}
N 14510 -200 14510 -200 {lab=b63}
C {devices/lab_pin.sym} 14510 -200 0 0 {name=p378 sig_type=std_logic lab=b63}
N 14510 -180 14510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 14510 -180 0 0 {name=p379 sig_type=std_logic lab=reset_b}
N 14690 -220 14690 -220 {lab=b64}
C {devices/lab_pin.sym} 14690 -220 0 0 {name=p380 sig_type=std_logic lab=b64}
N 14690 -200 14690 -200 {lab=b64n}
C {devices/lab_pin.sym} 14690 -200 0 0 {name=p381 sig_type=std_logic lab=b64n}
C {sg13g2_dfrbp_1.sym} 14820 -200 0 0 {name=xd65 VDD=vdd VSS=vss prefix=sg13g2_}
N 14730 -220 14730 -220 {lab=clkh}
C {devices/lab_pin.sym} 14730 -220 0 0 {name=p382 sig_type=std_logic lab=clkh}
N 14730 -200 14730 -200 {lab=b64}
C {devices/lab_pin.sym} 14730 -200 0 0 {name=p383 sig_type=std_logic lab=b64}
N 14730 -180 14730 -180 {lab=reset_b}
C {devices/lab_pin.sym} 14730 -180 0 0 {name=p384 sig_type=std_logic lab=reset_b}
N 14910 -220 14910 -220 {lab=b65}
C {devices/lab_pin.sym} 14910 -220 0 0 {name=p385 sig_type=std_logic lab=b65}
N 14910 -200 14910 -200 {lab=b65n}
C {devices/lab_pin.sym} 14910 -200 0 0 {name=p386 sig_type=std_logic lab=b65n}
C {sg13g2_dfrbp_1.sym} 15040 -200 0 0 {name=xd66 VDD=vdd VSS=vss prefix=sg13g2_}
N 14950 -220 14950 -220 {lab=clkh}
C {devices/lab_pin.sym} 14950 -220 0 0 {name=p387 sig_type=std_logic lab=clkh}
N 14950 -200 14950 -200 {lab=b65}
C {devices/lab_pin.sym} 14950 -200 0 0 {name=p388 sig_type=std_logic lab=b65}
N 14950 -180 14950 -180 {lab=reset_b}
C {devices/lab_pin.sym} 14950 -180 0 0 {name=p389 sig_type=std_logic lab=reset_b}
N 15130 -220 15130 -220 {lab=b66}
C {devices/lab_pin.sym} 15130 -220 0 0 {name=p390 sig_type=std_logic lab=b66}
N 15130 -200 15130 -200 {lab=b66n}
C {devices/lab_pin.sym} 15130 -200 0 0 {name=p391 sig_type=std_logic lab=b66n}
C {sg13g2_dfrbp_1.sym} 15260 -200 0 0 {name=xd67 VDD=vdd VSS=vss prefix=sg13g2_}
N 15170 -220 15170 -220 {lab=clkh}
C {devices/lab_pin.sym} 15170 -220 0 0 {name=p392 sig_type=std_logic lab=clkh}
N 15170 -200 15170 -200 {lab=b66}
C {devices/lab_pin.sym} 15170 -200 0 0 {name=p393 sig_type=std_logic lab=b66}
N 15170 -180 15170 -180 {lab=reset_b}
C {devices/lab_pin.sym} 15170 -180 0 0 {name=p394 sig_type=std_logic lab=reset_b}
N 15350 -220 15350 -220 {lab=b67}
C {devices/lab_pin.sym} 15350 -220 0 0 {name=p395 sig_type=std_logic lab=b67}
N 15350 -200 15350 -200 {lab=b67n}
C {devices/lab_pin.sym} 15350 -200 0 0 {name=p396 sig_type=std_logic lab=b67n}
C {sg13g2_dfrbp_1.sym} 15480 -200 0 0 {name=xd68 VDD=vdd VSS=vss prefix=sg13g2_}
N 15390 -220 15390 -220 {lab=clkh}
C {devices/lab_pin.sym} 15390 -220 0 0 {name=p397 sig_type=std_logic lab=clkh}
N 15390 -200 15390 -200 {lab=b67}
C {devices/lab_pin.sym} 15390 -200 0 0 {name=p398 sig_type=std_logic lab=b67}
N 15390 -180 15390 -180 {lab=reset_b}
C {devices/lab_pin.sym} 15390 -180 0 0 {name=p399 sig_type=std_logic lab=reset_b}
N 15570 -220 15570 -220 {lab=b68}
C {devices/lab_pin.sym} 15570 -220 0 0 {name=p400 sig_type=std_logic lab=b68}
N 15570 -200 15570 -200 {lab=b68n}
C {devices/lab_pin.sym} 15570 -200 0 0 {name=p401 sig_type=std_logic lab=b68n}
C {sg13g2_dfrbp_1.sym} 15700 -200 0 0 {name=xd69 VDD=vdd VSS=vss prefix=sg13g2_}
N 15610 -220 15610 -220 {lab=clkh}
C {devices/lab_pin.sym} 15610 -220 0 0 {name=p402 sig_type=std_logic lab=clkh}
N 15610 -200 15610 -200 {lab=b68}
C {devices/lab_pin.sym} 15610 -200 0 0 {name=p403 sig_type=std_logic lab=b68}
N 15610 -180 15610 -180 {lab=reset_b}
C {devices/lab_pin.sym} 15610 -180 0 0 {name=p404 sig_type=std_logic lab=reset_b}
N 15790 -220 15790 -220 {lab=b69}
C {devices/lab_pin.sym} 15790 -220 0 0 {name=p405 sig_type=std_logic lab=b69}
N 15790 -200 15790 -200 {lab=b69n}
C {devices/lab_pin.sym} 15790 -200 0 0 {name=p406 sig_type=std_logic lab=b69n}
C {sg13g2_dfrbp_1.sym} 15920 -200 0 0 {name=xd70 VDD=vdd VSS=vss prefix=sg13g2_}
N 15830 -220 15830 -220 {lab=clkh}
C {devices/lab_pin.sym} 15830 -220 0 0 {name=p407 sig_type=std_logic lab=clkh}
N 15830 -200 15830 -200 {lab=b69}
C {devices/lab_pin.sym} 15830 -200 0 0 {name=p408 sig_type=std_logic lab=b69}
N 15830 -180 15830 -180 {lab=reset_b}
C {devices/lab_pin.sym} 15830 -180 0 0 {name=p409 sig_type=std_logic lab=reset_b}
N 16010 -220 16010 -220 {lab=b70}
C {devices/lab_pin.sym} 16010 -220 0 0 {name=p410 sig_type=std_logic lab=b70}
N 16010 -200 16010 -200 {lab=b70n}
C {devices/lab_pin.sym} 16010 -200 0 0 {name=p411 sig_type=std_logic lab=b70n}
C {sg13g2_and2_1.sym} 200 80 0 0 {name=xa32_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 60 140 60 {lab=b0n}
C {devices/lab_pin.sym} 140 60 0 0 {name=p412 sig_type=std_logic lab=b0n}
N 140 100 140 100 {lab=ref_32}
C {devices/lab_pin.sym} 140 100 0 0 {name=p413 sig_type=std_logic lab=ref_32}
N 260 80 260 80 {lab=s32_0}
C {devices/lab_pin.sym} 260 80 0 0 {name=p414 sig_type=std_logic lab=s32_0}
C {sg13g2_buf_16.sym} 400 80 0 0 {name=xb32_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 80 360 80 {lab=s32_0}
C {devices/lab_pin.sym} 360 80 0 0 {name=p415 sig_type=std_logic lab=s32_0}
N 440 80 440 80 {lab=g32_0}
C {devices/lab_pin.sym} 440 80 0 0 {name=p416 sig_type=std_logic lab=g32_0}
C {sg13g2_inv_16.sym} 560 80 0 0 {name=xi32_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 80 520 80 {lab=g32_0}
C {devices/lab_pin.sym} 520 80 0 0 {name=p417 sig_type=std_logic lab=g32_0}
N 600 80 600 80 {lab=g32_0n}
C {devices/lab_pin.sym} 600 80 0 0 {name=p418 sig_type=std_logic lab=g32_0n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 80 0 0 {name=ms32_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 50 780 50 {lab=n32_0}
C {devices/lab_pin.sym} 780 50 0 0 {name=p419 sig_type=std_logic lab=n32_0}
N 740 80 740 80 {lab=vg32}
C {devices/lab_pin.sym} 740 80 1 0 {name=p420 sig_type=std_logic lab=vg32}
N 780 110 780 110 {lab=vss}
C {devices/lab_pin.sym} 780 110 0 0 {name=p421 sig_type=std_logic lab=vss}
N 780 80 780 80 {lab=vss}
C {devices/lab_pin.sym} 780 80 0 0 {name=p422 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 80 0 0 {name=mc32_0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 50 940 50 {lab=w32_0}
C {devices/lab_pin.sym} 940 50 0 0 {name=p423 sig_type=std_logic lab=w32_0}
N 900 80 900 80 {lab=vcas}
C {devices/lab_pin.sym} 900 80 1 0 {name=p424 sig_type=std_logic lab=vcas}
N 940 110 940 110 {lab=n32_0}
C {devices/lab_pin.sym} 940 110 0 0 {name=p425 sig_type=std_logic lab=n32_0}
N 940 80 940 80 {lab=vss}
C {devices/lab_pin.sym} 940 80 0 0 {name=p426 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 40 0 0 {name=mo32_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10 1100 10 {lab=out}
C {devices/lab_pin.sym} 1100 10 0 0 {name=p427 sig_type=std_logic lab=out}
N 1060 40 1060 40 {lab=g32_0}
C {devices/lab_pin.sym} 1060 40 1 0 {name=p428 sig_type=std_logic lab=g32_0}
N 1100 70 1100 70 {lab=w32_0}
C {devices/lab_pin.sym} 1100 70 0 0 {name=p429 sig_type=std_logic lab=w32_0}
N 1100 40 1100 40 {lab=vss}
C {devices/lab_pin.sym} 1100 40 0 0 {name=p430 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 120 0 0 {name=md32_0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 90 1100 90 {lab=dump}
C {devices/lab_pin.sym} 1100 90 0 0 {name=p431 sig_type=std_logic lab=dump}
N 1060 120 1060 120 {lab=g32_0n}
C {devices/lab_pin.sym} 1060 120 1 0 {name=p432 sig_type=std_logic lab=g32_0n}
N 1100 150 1100 150 {lab=w32_0}
C {devices/lab_pin.sym} 1100 150 0 0 {name=p433 sig_type=std_logic lab=w32_0}
N 1100 120 1100 120 {lab=vss}
C {devices/lab_pin.sym} 1100 120 0 0 {name=p434 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 320 0 0 {name=xa32_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 300 140 300 {lab=b1n}
C {devices/lab_pin.sym} 140 300 0 0 {name=p435 sig_type=std_logic lab=b1n}
N 140 340 140 340 {lab=ref_32}
C {devices/lab_pin.sym} 140 340 0 0 {name=p436 sig_type=std_logic lab=ref_32}
N 260 320 260 320 {lab=s32_1}
C {devices/lab_pin.sym} 260 320 0 0 {name=p437 sig_type=std_logic lab=s32_1}
C {sg13g2_buf_16.sym} 400 320 0 0 {name=xb32_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 320 360 320 {lab=s32_1}
C {devices/lab_pin.sym} 360 320 0 0 {name=p438 sig_type=std_logic lab=s32_1}
N 440 320 440 320 {lab=g32_1}
C {devices/lab_pin.sym} 440 320 0 0 {name=p439 sig_type=std_logic lab=g32_1}
C {sg13g2_inv_16.sym} 560 320 0 0 {name=xi32_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 320 520 320 {lab=g32_1}
C {devices/lab_pin.sym} 520 320 0 0 {name=p440 sig_type=std_logic lab=g32_1}
N 600 320 600 320 {lab=g32_1n}
C {devices/lab_pin.sym} 600 320 0 0 {name=p441 sig_type=std_logic lab=g32_1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 320 0 0 {name=ms32_1
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 290 780 290 {lab=n32_1}
C {devices/lab_pin.sym} 780 290 0 0 {name=p442 sig_type=std_logic lab=n32_1}
N 740 320 740 320 {lab=vg32}
C {devices/lab_pin.sym} 740 320 1 0 {name=p443 sig_type=std_logic lab=vg32}
N 780 350 780 350 {lab=vss}
C {devices/lab_pin.sym} 780 350 0 0 {name=p444 sig_type=std_logic lab=vss}
N 780 320 780 320 {lab=vss}
C {devices/lab_pin.sym} 780 320 0 0 {name=p445 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 320 0 0 {name=mc32_1
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 290 940 290 {lab=w32_1}
C {devices/lab_pin.sym} 940 290 0 0 {name=p446 sig_type=std_logic lab=w32_1}
N 900 320 900 320 {lab=vcas}
C {devices/lab_pin.sym} 900 320 1 0 {name=p447 sig_type=std_logic lab=vcas}
N 940 350 940 350 {lab=n32_1}
C {devices/lab_pin.sym} 940 350 0 0 {name=p448 sig_type=std_logic lab=n32_1}
N 940 320 940 320 {lab=vss}
C {devices/lab_pin.sym} 940 320 0 0 {name=p449 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 280 0 0 {name=mo32_1
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 250 1100 250 {lab=out}
C {devices/lab_pin.sym} 1100 250 0 0 {name=p450 sig_type=std_logic lab=out}
N 1060 280 1060 280 {lab=g32_1}
C {devices/lab_pin.sym} 1060 280 1 0 {name=p451 sig_type=std_logic lab=g32_1}
N 1100 310 1100 310 {lab=w32_1}
C {devices/lab_pin.sym} 1100 310 0 0 {name=p452 sig_type=std_logic lab=w32_1}
N 1100 280 1100 280 {lab=vss}
C {devices/lab_pin.sym} 1100 280 0 0 {name=p453 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 360 0 0 {name=md32_1
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 330 1100 330 {lab=dump}
C {devices/lab_pin.sym} 1100 330 0 0 {name=p454 sig_type=std_logic lab=dump}
N 1060 360 1060 360 {lab=g32_1n}
C {devices/lab_pin.sym} 1060 360 1 0 {name=p455 sig_type=std_logic lab=g32_1n}
N 1100 390 1100 390 {lab=w32_1}
C {devices/lab_pin.sym} 1100 390 0 0 {name=p456 sig_type=std_logic lab=w32_1}
N 1100 360 1100 360 {lab=vss}
C {devices/lab_pin.sym} 1100 360 0 0 {name=p457 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 560 0 0 {name=xa32_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 540 140 540 {lab=b2n}
C {devices/lab_pin.sym} 140 540 0 0 {name=p458 sig_type=std_logic lab=b2n}
N 140 580 140 580 {lab=ref_32}
C {devices/lab_pin.sym} 140 580 0 0 {name=p459 sig_type=std_logic lab=ref_32}
N 260 560 260 560 {lab=s32_2}
C {devices/lab_pin.sym} 260 560 0 0 {name=p460 sig_type=std_logic lab=s32_2}
C {sg13g2_buf_16.sym} 400 560 0 0 {name=xb32_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 560 360 560 {lab=s32_2}
C {devices/lab_pin.sym} 360 560 0 0 {name=p461 sig_type=std_logic lab=s32_2}
N 440 560 440 560 {lab=g32_2}
C {devices/lab_pin.sym} 440 560 0 0 {name=p462 sig_type=std_logic lab=g32_2}
C {sg13g2_inv_16.sym} 560 560 0 0 {name=xi32_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 560 520 560 {lab=g32_2}
C {devices/lab_pin.sym} 520 560 0 0 {name=p463 sig_type=std_logic lab=g32_2}
N 600 560 600 560 {lab=g32_2n}
C {devices/lab_pin.sym} 600 560 0 0 {name=p464 sig_type=std_logic lab=g32_2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 560 0 0 {name=ms32_2
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 530 780 530 {lab=n32_2}
C {devices/lab_pin.sym} 780 530 0 0 {name=p465 sig_type=std_logic lab=n32_2}
N 740 560 740 560 {lab=vg32}
C {devices/lab_pin.sym} 740 560 1 0 {name=p466 sig_type=std_logic lab=vg32}
N 780 590 780 590 {lab=vss}
C {devices/lab_pin.sym} 780 590 0 0 {name=p467 sig_type=std_logic lab=vss}
N 780 560 780 560 {lab=vss}
C {devices/lab_pin.sym} 780 560 0 0 {name=p468 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 560 0 0 {name=mc32_2
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 530 940 530 {lab=w32_2}
C {devices/lab_pin.sym} 940 530 0 0 {name=p469 sig_type=std_logic lab=w32_2}
N 900 560 900 560 {lab=vcas}
C {devices/lab_pin.sym} 900 560 1 0 {name=p470 sig_type=std_logic lab=vcas}
N 940 590 940 590 {lab=n32_2}
C {devices/lab_pin.sym} 940 590 0 0 {name=p471 sig_type=std_logic lab=n32_2}
N 940 560 940 560 {lab=vss}
C {devices/lab_pin.sym} 940 560 0 0 {name=p472 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 520 0 0 {name=mo32_2
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 490 1100 490 {lab=out}
C {devices/lab_pin.sym} 1100 490 0 0 {name=p473 sig_type=std_logic lab=out}
N 1060 520 1060 520 {lab=g32_2}
C {devices/lab_pin.sym} 1060 520 1 0 {name=p474 sig_type=std_logic lab=g32_2}
N 1100 550 1100 550 {lab=w32_2}
C {devices/lab_pin.sym} 1100 550 0 0 {name=p475 sig_type=std_logic lab=w32_2}
N 1100 520 1100 520 {lab=vss}
C {devices/lab_pin.sym} 1100 520 0 0 {name=p476 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 600 0 0 {name=md32_2
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 570 1100 570 {lab=dump}
C {devices/lab_pin.sym} 1100 570 0 0 {name=p477 sig_type=std_logic lab=dump}
N 1060 600 1060 600 {lab=g32_2n}
C {devices/lab_pin.sym} 1060 600 1 0 {name=p478 sig_type=std_logic lab=g32_2n}
N 1100 630 1100 630 {lab=w32_2}
C {devices/lab_pin.sym} 1100 630 0 0 {name=p479 sig_type=std_logic lab=w32_2}
N 1100 600 1100 600 {lab=vss}
C {devices/lab_pin.sym} 1100 600 0 0 {name=p480 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 800 0 0 {name=xa32_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 780 140 780 {lab=b3n}
C {devices/lab_pin.sym} 140 780 0 0 {name=p481 sig_type=std_logic lab=b3n}
N 140 820 140 820 {lab=ref_32}
C {devices/lab_pin.sym} 140 820 0 0 {name=p482 sig_type=std_logic lab=ref_32}
N 260 800 260 800 {lab=s32_3}
C {devices/lab_pin.sym} 260 800 0 0 {name=p483 sig_type=std_logic lab=s32_3}
C {sg13g2_buf_16.sym} 400 800 0 0 {name=xb32_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 800 360 800 {lab=s32_3}
C {devices/lab_pin.sym} 360 800 0 0 {name=p484 sig_type=std_logic lab=s32_3}
N 440 800 440 800 {lab=g32_3}
C {devices/lab_pin.sym} 440 800 0 0 {name=p485 sig_type=std_logic lab=g32_3}
C {sg13g2_inv_16.sym} 560 800 0 0 {name=xi32_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 800 520 800 {lab=g32_3}
C {devices/lab_pin.sym} 520 800 0 0 {name=p486 sig_type=std_logic lab=g32_3}
N 600 800 600 800 {lab=g32_3n}
C {devices/lab_pin.sym} 600 800 0 0 {name=p487 sig_type=std_logic lab=g32_3n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 800 0 0 {name=ms32_3
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 770 780 770 {lab=n32_3}
C {devices/lab_pin.sym} 780 770 0 0 {name=p488 sig_type=std_logic lab=n32_3}
N 740 800 740 800 {lab=vg32}
C {devices/lab_pin.sym} 740 800 1 0 {name=p489 sig_type=std_logic lab=vg32}
N 780 830 780 830 {lab=vss}
C {devices/lab_pin.sym} 780 830 0 0 {name=p490 sig_type=std_logic lab=vss}
N 780 800 780 800 {lab=vss}
C {devices/lab_pin.sym} 780 800 0 0 {name=p491 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 800 0 0 {name=mc32_3
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 770 940 770 {lab=w32_3}
C {devices/lab_pin.sym} 940 770 0 0 {name=p492 sig_type=std_logic lab=w32_3}
N 900 800 900 800 {lab=vcas}
C {devices/lab_pin.sym} 900 800 1 0 {name=p493 sig_type=std_logic lab=vcas}
N 940 830 940 830 {lab=n32_3}
C {devices/lab_pin.sym} 940 830 0 0 {name=p494 sig_type=std_logic lab=n32_3}
N 940 800 940 800 {lab=vss}
C {devices/lab_pin.sym} 940 800 0 0 {name=p495 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 760 0 0 {name=mo32_3
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 730 1100 730 {lab=out}
C {devices/lab_pin.sym} 1100 730 0 0 {name=p496 sig_type=std_logic lab=out}
N 1060 760 1060 760 {lab=g32_3}
C {devices/lab_pin.sym} 1060 760 1 0 {name=p497 sig_type=std_logic lab=g32_3}
N 1100 790 1100 790 {lab=w32_3}
C {devices/lab_pin.sym} 1100 790 0 0 {name=p498 sig_type=std_logic lab=w32_3}
N 1100 760 1100 760 {lab=vss}
C {devices/lab_pin.sym} 1100 760 0 0 {name=p499 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 840 0 0 {name=md32_3
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 810 1100 810 {lab=dump}
C {devices/lab_pin.sym} 1100 810 0 0 {name=p500 sig_type=std_logic lab=dump}
N 1060 840 1060 840 {lab=g32_3n}
C {devices/lab_pin.sym} 1060 840 1 0 {name=p501 sig_type=std_logic lab=g32_3n}
N 1100 870 1100 870 {lab=w32_3}
C {devices/lab_pin.sym} 1100 870 0 0 {name=p502 sig_type=std_logic lab=w32_3}
N 1100 840 1100 840 {lab=vss}
C {devices/lab_pin.sym} 1100 840 0 0 {name=p503 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1040 0 0 {name=xa32_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1020 140 1020 {lab=b4n}
C {devices/lab_pin.sym} 140 1020 0 0 {name=p504 sig_type=std_logic lab=b4n}
N 140 1060 140 1060 {lab=ref_32}
C {devices/lab_pin.sym} 140 1060 0 0 {name=p505 sig_type=std_logic lab=ref_32}
N 260 1040 260 1040 {lab=s32_4}
C {devices/lab_pin.sym} 260 1040 0 0 {name=p506 sig_type=std_logic lab=s32_4}
C {sg13g2_buf_16.sym} 400 1040 0 0 {name=xb32_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1040 360 1040 {lab=s32_4}
C {devices/lab_pin.sym} 360 1040 0 0 {name=p507 sig_type=std_logic lab=s32_4}
N 440 1040 440 1040 {lab=g32_4}
C {devices/lab_pin.sym} 440 1040 0 0 {name=p508 sig_type=std_logic lab=g32_4}
C {sg13g2_inv_16.sym} 560 1040 0 0 {name=xi32_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1040 520 1040 {lab=g32_4}
C {devices/lab_pin.sym} 520 1040 0 0 {name=p509 sig_type=std_logic lab=g32_4}
N 600 1040 600 1040 {lab=g32_4n}
C {devices/lab_pin.sym} 600 1040 0 0 {name=p510 sig_type=std_logic lab=g32_4n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 1040 0 0 {name=ms32_4
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 1010 780 1010 {lab=n32_4}
C {devices/lab_pin.sym} 780 1010 0 0 {name=p511 sig_type=std_logic lab=n32_4}
N 740 1040 740 1040 {lab=vg32}
C {devices/lab_pin.sym} 740 1040 1 0 {name=p512 sig_type=std_logic lab=vg32}
N 780 1070 780 1070 {lab=vss}
C {devices/lab_pin.sym} 780 1070 0 0 {name=p513 sig_type=std_logic lab=vss}
N 780 1040 780 1040 {lab=vss}
C {devices/lab_pin.sym} 780 1040 0 0 {name=p514 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 1040 0 0 {name=mc32_4
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 1010 940 1010 {lab=w32_4}
C {devices/lab_pin.sym} 940 1010 0 0 {name=p515 sig_type=std_logic lab=w32_4}
N 900 1040 900 1040 {lab=vcas}
C {devices/lab_pin.sym} 900 1040 1 0 {name=p516 sig_type=std_logic lab=vcas}
N 940 1070 940 1070 {lab=n32_4}
C {devices/lab_pin.sym} 940 1070 0 0 {name=p517 sig_type=std_logic lab=n32_4}
N 940 1040 940 1040 {lab=vss}
C {devices/lab_pin.sym} 940 1040 0 0 {name=p518 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1000 0 0 {name=mo32_4
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 970 1100 970 {lab=out}
C {devices/lab_pin.sym} 1100 970 0 0 {name=p519 sig_type=std_logic lab=out}
N 1060 1000 1060 1000 {lab=g32_4}
C {devices/lab_pin.sym} 1060 1000 1 0 {name=p520 sig_type=std_logic lab=g32_4}
N 1100 1030 1100 1030 {lab=w32_4}
C {devices/lab_pin.sym} 1100 1030 0 0 {name=p521 sig_type=std_logic lab=w32_4}
N 1100 1000 1100 1000 {lab=vss}
C {devices/lab_pin.sym} 1100 1000 0 0 {name=p522 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1080 0 0 {name=md32_4
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1050 1100 1050 {lab=dump}
C {devices/lab_pin.sym} 1100 1050 0 0 {name=p523 sig_type=std_logic lab=dump}
N 1060 1080 1060 1080 {lab=g32_4n}
C {devices/lab_pin.sym} 1060 1080 1 0 {name=p524 sig_type=std_logic lab=g32_4n}
N 1100 1110 1100 1110 {lab=w32_4}
C {devices/lab_pin.sym} 1100 1110 0 0 {name=p525 sig_type=std_logic lab=w32_4}
N 1100 1080 1100 1080 {lab=vss}
C {devices/lab_pin.sym} 1100 1080 0 0 {name=p526 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1280 0 0 {name=xa32_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1260 140 1260 {lab=b5n}
C {devices/lab_pin.sym} 140 1260 0 0 {name=p527 sig_type=std_logic lab=b5n}
N 140 1300 140 1300 {lab=ref_32}
C {devices/lab_pin.sym} 140 1300 0 0 {name=p528 sig_type=std_logic lab=ref_32}
N 260 1280 260 1280 {lab=s32_5}
C {devices/lab_pin.sym} 260 1280 0 0 {name=p529 sig_type=std_logic lab=s32_5}
C {sg13g2_buf_16.sym} 400 1280 0 0 {name=xb32_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1280 360 1280 {lab=s32_5}
C {devices/lab_pin.sym} 360 1280 0 0 {name=p530 sig_type=std_logic lab=s32_5}
N 440 1280 440 1280 {lab=g32_5}
C {devices/lab_pin.sym} 440 1280 0 0 {name=p531 sig_type=std_logic lab=g32_5}
C {sg13g2_inv_16.sym} 560 1280 0 0 {name=xi32_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1280 520 1280 {lab=g32_5}
C {devices/lab_pin.sym} 520 1280 0 0 {name=p532 sig_type=std_logic lab=g32_5}
N 600 1280 600 1280 {lab=g32_5n}
C {devices/lab_pin.sym} 600 1280 0 0 {name=p533 sig_type=std_logic lab=g32_5n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 1280 0 0 {name=ms32_5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 1250 780 1250 {lab=n32_5}
C {devices/lab_pin.sym} 780 1250 0 0 {name=p534 sig_type=std_logic lab=n32_5}
N 740 1280 740 1280 {lab=vg32}
C {devices/lab_pin.sym} 740 1280 1 0 {name=p535 sig_type=std_logic lab=vg32}
N 780 1310 780 1310 {lab=vss}
C {devices/lab_pin.sym} 780 1310 0 0 {name=p536 sig_type=std_logic lab=vss}
N 780 1280 780 1280 {lab=vss}
C {devices/lab_pin.sym} 780 1280 0 0 {name=p537 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 1280 0 0 {name=mc32_5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 1250 940 1250 {lab=w32_5}
C {devices/lab_pin.sym} 940 1250 0 0 {name=p538 sig_type=std_logic lab=w32_5}
N 900 1280 900 1280 {lab=vcas}
C {devices/lab_pin.sym} 900 1280 1 0 {name=p539 sig_type=std_logic lab=vcas}
N 940 1310 940 1310 {lab=n32_5}
C {devices/lab_pin.sym} 940 1310 0 0 {name=p540 sig_type=std_logic lab=n32_5}
N 940 1280 940 1280 {lab=vss}
C {devices/lab_pin.sym} 940 1280 0 0 {name=p541 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1240 0 0 {name=mo32_5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1210 1100 1210 {lab=out}
C {devices/lab_pin.sym} 1100 1210 0 0 {name=p542 sig_type=std_logic lab=out}
N 1060 1240 1060 1240 {lab=g32_5}
C {devices/lab_pin.sym} 1060 1240 1 0 {name=p543 sig_type=std_logic lab=g32_5}
N 1100 1270 1100 1270 {lab=w32_5}
C {devices/lab_pin.sym} 1100 1270 0 0 {name=p544 sig_type=std_logic lab=w32_5}
N 1100 1240 1100 1240 {lab=vss}
C {devices/lab_pin.sym} 1100 1240 0 0 {name=p545 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1320 0 0 {name=md32_5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1290 1100 1290 {lab=dump}
C {devices/lab_pin.sym} 1100 1290 0 0 {name=p546 sig_type=std_logic lab=dump}
N 1060 1320 1060 1320 {lab=g32_5n}
C {devices/lab_pin.sym} 1060 1320 1 0 {name=p547 sig_type=std_logic lab=g32_5n}
N 1100 1350 1100 1350 {lab=w32_5}
C {devices/lab_pin.sym} 1100 1350 0 0 {name=p548 sig_type=std_logic lab=w32_5}
N 1100 1320 1100 1320 {lab=vss}
C {devices/lab_pin.sym} 1100 1320 0 0 {name=p549 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1520 0 0 {name=xa32_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1500 140 1500 {lab=b6n}
C {devices/lab_pin.sym} 140 1500 0 0 {name=p550 sig_type=std_logic lab=b6n}
N 140 1540 140 1540 {lab=ref_32}
C {devices/lab_pin.sym} 140 1540 0 0 {name=p551 sig_type=std_logic lab=ref_32}
N 260 1520 260 1520 {lab=s32_6}
C {devices/lab_pin.sym} 260 1520 0 0 {name=p552 sig_type=std_logic lab=s32_6}
C {sg13g2_buf_16.sym} 400 1520 0 0 {name=xb32_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1520 360 1520 {lab=s32_6}
C {devices/lab_pin.sym} 360 1520 0 0 {name=p553 sig_type=std_logic lab=s32_6}
N 440 1520 440 1520 {lab=g32_6}
C {devices/lab_pin.sym} 440 1520 0 0 {name=p554 sig_type=std_logic lab=g32_6}
C {sg13g2_inv_16.sym} 560 1520 0 0 {name=xi32_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1520 520 1520 {lab=g32_6}
C {devices/lab_pin.sym} 520 1520 0 0 {name=p555 sig_type=std_logic lab=g32_6}
N 600 1520 600 1520 {lab=g32_6n}
C {devices/lab_pin.sym} 600 1520 0 0 {name=p556 sig_type=std_logic lab=g32_6n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 1520 0 0 {name=ms32_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 1490 780 1490 {lab=n32_6}
C {devices/lab_pin.sym} 780 1490 0 0 {name=p557 sig_type=std_logic lab=n32_6}
N 740 1520 740 1520 {lab=vg32}
C {devices/lab_pin.sym} 740 1520 1 0 {name=p558 sig_type=std_logic lab=vg32}
N 780 1550 780 1550 {lab=vss}
C {devices/lab_pin.sym} 780 1550 0 0 {name=p559 sig_type=std_logic lab=vss}
N 780 1520 780 1520 {lab=vss}
C {devices/lab_pin.sym} 780 1520 0 0 {name=p560 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 1520 0 0 {name=mc32_6
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 1490 940 1490 {lab=w32_6}
C {devices/lab_pin.sym} 940 1490 0 0 {name=p561 sig_type=std_logic lab=w32_6}
N 900 1520 900 1520 {lab=vcas}
C {devices/lab_pin.sym} 900 1520 1 0 {name=p562 sig_type=std_logic lab=vcas}
N 940 1550 940 1550 {lab=n32_6}
C {devices/lab_pin.sym} 940 1550 0 0 {name=p563 sig_type=std_logic lab=n32_6}
N 940 1520 940 1520 {lab=vss}
C {devices/lab_pin.sym} 940 1520 0 0 {name=p564 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1480 0 0 {name=mo32_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1450 1100 1450 {lab=out}
C {devices/lab_pin.sym} 1100 1450 0 0 {name=p565 sig_type=std_logic lab=out}
N 1060 1480 1060 1480 {lab=g32_6}
C {devices/lab_pin.sym} 1060 1480 1 0 {name=p566 sig_type=std_logic lab=g32_6}
N 1100 1510 1100 1510 {lab=w32_6}
C {devices/lab_pin.sym} 1100 1510 0 0 {name=p567 sig_type=std_logic lab=w32_6}
N 1100 1480 1100 1480 {lab=vss}
C {devices/lab_pin.sym} 1100 1480 0 0 {name=p568 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1560 0 0 {name=md32_6
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1530 1100 1530 {lab=dump}
C {devices/lab_pin.sym} 1100 1530 0 0 {name=p569 sig_type=std_logic lab=dump}
N 1060 1560 1060 1560 {lab=g32_6n}
C {devices/lab_pin.sym} 1060 1560 1 0 {name=p570 sig_type=std_logic lab=g32_6n}
N 1100 1590 1100 1590 {lab=w32_6}
C {devices/lab_pin.sym} 1100 1590 0 0 {name=p571 sig_type=std_logic lab=w32_6}
N 1100 1560 1100 1560 {lab=vss}
C {devices/lab_pin.sym} 1100 1560 0 0 {name=p572 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 1760 0 0 {name=xa32_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1740 140 1740 {lab=b7n}
C {devices/lab_pin.sym} 140 1740 0 0 {name=p573 sig_type=std_logic lab=b7n}
N 140 1780 140 1780 {lab=ref_32}
C {devices/lab_pin.sym} 140 1780 0 0 {name=p574 sig_type=std_logic lab=ref_32}
N 260 1760 260 1760 {lab=s32_7}
C {devices/lab_pin.sym} 260 1760 0 0 {name=p575 sig_type=std_logic lab=s32_7}
C {sg13g2_buf_16.sym} 400 1760 0 0 {name=xb32_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 1760 360 1760 {lab=s32_7}
C {devices/lab_pin.sym} 360 1760 0 0 {name=p576 sig_type=std_logic lab=s32_7}
N 440 1760 440 1760 {lab=g32_7}
C {devices/lab_pin.sym} 440 1760 0 0 {name=p577 sig_type=std_logic lab=g32_7}
C {sg13g2_inv_16.sym} 560 1760 0 0 {name=xi32_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1760 520 1760 {lab=g32_7}
C {devices/lab_pin.sym} 520 1760 0 0 {name=p578 sig_type=std_logic lab=g32_7}
N 600 1760 600 1760 {lab=g32_7n}
C {devices/lab_pin.sym} 600 1760 0 0 {name=p579 sig_type=std_logic lab=g32_7n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 1760 0 0 {name=ms32_7
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 1730 780 1730 {lab=n32_7}
C {devices/lab_pin.sym} 780 1730 0 0 {name=p580 sig_type=std_logic lab=n32_7}
N 740 1760 740 1760 {lab=vg32}
C {devices/lab_pin.sym} 740 1760 1 0 {name=p581 sig_type=std_logic lab=vg32}
N 780 1790 780 1790 {lab=vss}
C {devices/lab_pin.sym} 780 1790 0 0 {name=p582 sig_type=std_logic lab=vss}
N 780 1760 780 1760 {lab=vss}
C {devices/lab_pin.sym} 780 1760 0 0 {name=p583 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 1760 0 0 {name=mc32_7
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 1730 940 1730 {lab=w32_7}
C {devices/lab_pin.sym} 940 1730 0 0 {name=p584 sig_type=std_logic lab=w32_7}
N 900 1760 900 1760 {lab=vcas}
C {devices/lab_pin.sym} 900 1760 1 0 {name=p585 sig_type=std_logic lab=vcas}
N 940 1790 940 1790 {lab=n32_7}
C {devices/lab_pin.sym} 940 1790 0 0 {name=p586 sig_type=std_logic lab=n32_7}
N 940 1760 940 1760 {lab=vss}
C {devices/lab_pin.sym} 940 1760 0 0 {name=p587 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1720 0 0 {name=mo32_7
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1690 1100 1690 {lab=out}
C {devices/lab_pin.sym} 1100 1690 0 0 {name=p588 sig_type=std_logic lab=out}
N 1060 1720 1060 1720 {lab=g32_7}
C {devices/lab_pin.sym} 1060 1720 1 0 {name=p589 sig_type=std_logic lab=g32_7}
N 1100 1750 1100 1750 {lab=w32_7}
C {devices/lab_pin.sym} 1100 1750 0 0 {name=p590 sig_type=std_logic lab=w32_7}
N 1100 1720 1100 1720 {lab=vss}
C {devices/lab_pin.sym} 1100 1720 0 0 {name=p591 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1800 0 0 {name=md32_7
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1770 1100 1770 {lab=dump}
C {devices/lab_pin.sym} 1100 1770 0 0 {name=p592 sig_type=std_logic lab=dump}
N 1060 1800 1060 1800 {lab=g32_7n}
C {devices/lab_pin.sym} 1060 1800 1 0 {name=p593 sig_type=std_logic lab=g32_7n}
N 1100 1830 1100 1830 {lab=w32_7}
C {devices/lab_pin.sym} 1100 1830 0 0 {name=p594 sig_type=std_logic lab=w32_7}
N 1100 1800 1100 1800 {lab=vss}
C {devices/lab_pin.sym} 1100 1800 0 0 {name=p595 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2000 0 0 {name=xa32_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1980 140 1980 {lab=b8n}
C {devices/lab_pin.sym} 140 1980 0 0 {name=p596 sig_type=std_logic lab=b8n}
N 140 2020 140 2020 {lab=ref_32}
C {devices/lab_pin.sym} 140 2020 0 0 {name=p597 sig_type=std_logic lab=ref_32}
N 260 2000 260 2000 {lab=s32_8}
C {devices/lab_pin.sym} 260 2000 0 0 {name=p598 sig_type=std_logic lab=s32_8}
C {sg13g2_buf_16.sym} 400 2000 0 0 {name=xb32_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2000 360 2000 {lab=s32_8}
C {devices/lab_pin.sym} 360 2000 0 0 {name=p599 sig_type=std_logic lab=s32_8}
N 440 2000 440 2000 {lab=g32_8}
C {devices/lab_pin.sym} 440 2000 0 0 {name=p600 sig_type=std_logic lab=g32_8}
C {sg13g2_inv_16.sym} 560 2000 0 0 {name=xi32_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2000 520 2000 {lab=g32_8}
C {devices/lab_pin.sym} 520 2000 0 0 {name=p601 sig_type=std_logic lab=g32_8}
N 600 2000 600 2000 {lab=g32_8n}
C {devices/lab_pin.sym} 600 2000 0 0 {name=p602 sig_type=std_logic lab=g32_8n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 2000 0 0 {name=ms32_8
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 1970 780 1970 {lab=n32_8}
C {devices/lab_pin.sym} 780 1970 0 0 {name=p603 sig_type=std_logic lab=n32_8}
N 740 2000 740 2000 {lab=vg32}
C {devices/lab_pin.sym} 740 2000 1 0 {name=p604 sig_type=std_logic lab=vg32}
N 780 2030 780 2030 {lab=vss}
C {devices/lab_pin.sym} 780 2030 0 0 {name=p605 sig_type=std_logic lab=vss}
N 780 2000 780 2000 {lab=vss}
C {devices/lab_pin.sym} 780 2000 0 0 {name=p606 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 2000 0 0 {name=mc32_8
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 1970 940 1970 {lab=w32_8}
C {devices/lab_pin.sym} 940 1970 0 0 {name=p607 sig_type=std_logic lab=w32_8}
N 900 2000 900 2000 {lab=vcas}
C {devices/lab_pin.sym} 900 2000 1 0 {name=p608 sig_type=std_logic lab=vcas}
N 940 2030 940 2030 {lab=n32_8}
C {devices/lab_pin.sym} 940 2030 0 0 {name=p609 sig_type=std_logic lab=n32_8}
N 940 2000 940 2000 {lab=vss}
C {devices/lab_pin.sym} 940 2000 0 0 {name=p610 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 1960 0 0 {name=mo32_8
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 1930 1100 1930 {lab=out}
C {devices/lab_pin.sym} 1100 1930 0 0 {name=p611 sig_type=std_logic lab=out}
N 1060 1960 1060 1960 {lab=g32_8}
C {devices/lab_pin.sym} 1060 1960 1 0 {name=p612 sig_type=std_logic lab=g32_8}
N 1100 1990 1100 1990 {lab=w32_8}
C {devices/lab_pin.sym} 1100 1990 0 0 {name=p613 sig_type=std_logic lab=w32_8}
N 1100 1960 1100 1960 {lab=vss}
C {devices/lab_pin.sym} 1100 1960 0 0 {name=p614 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2040 0 0 {name=md32_8
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2010 1100 2010 {lab=dump}
C {devices/lab_pin.sym} 1100 2010 0 0 {name=p615 sig_type=std_logic lab=dump}
N 1060 2040 1060 2040 {lab=g32_8n}
C {devices/lab_pin.sym} 1060 2040 1 0 {name=p616 sig_type=std_logic lab=g32_8n}
N 1100 2070 1100 2070 {lab=w32_8}
C {devices/lab_pin.sym} 1100 2070 0 0 {name=p617 sig_type=std_logic lab=w32_8}
N 1100 2040 1100 2040 {lab=vss}
C {devices/lab_pin.sym} 1100 2040 0 0 {name=p618 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2240 0 0 {name=xa32_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2220 140 2220 {lab=b9n}
C {devices/lab_pin.sym} 140 2220 0 0 {name=p619 sig_type=std_logic lab=b9n}
N 140 2260 140 2260 {lab=ref_32}
C {devices/lab_pin.sym} 140 2260 0 0 {name=p620 sig_type=std_logic lab=ref_32}
N 260 2240 260 2240 {lab=s32_9}
C {devices/lab_pin.sym} 260 2240 0 0 {name=p621 sig_type=std_logic lab=s32_9}
C {sg13g2_buf_16.sym} 400 2240 0 0 {name=xb32_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2240 360 2240 {lab=s32_9}
C {devices/lab_pin.sym} 360 2240 0 0 {name=p622 sig_type=std_logic lab=s32_9}
N 440 2240 440 2240 {lab=g32_9}
C {devices/lab_pin.sym} 440 2240 0 0 {name=p623 sig_type=std_logic lab=g32_9}
C {sg13g2_inv_16.sym} 560 2240 0 0 {name=xi32_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2240 520 2240 {lab=g32_9}
C {devices/lab_pin.sym} 520 2240 0 0 {name=p624 sig_type=std_logic lab=g32_9}
N 600 2240 600 2240 {lab=g32_9n}
C {devices/lab_pin.sym} 600 2240 0 0 {name=p625 sig_type=std_logic lab=g32_9n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 2240 0 0 {name=ms32_9
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 2210 780 2210 {lab=n32_9}
C {devices/lab_pin.sym} 780 2210 0 0 {name=p626 sig_type=std_logic lab=n32_9}
N 740 2240 740 2240 {lab=vg32}
C {devices/lab_pin.sym} 740 2240 1 0 {name=p627 sig_type=std_logic lab=vg32}
N 780 2270 780 2270 {lab=vss}
C {devices/lab_pin.sym} 780 2270 0 0 {name=p628 sig_type=std_logic lab=vss}
N 780 2240 780 2240 {lab=vss}
C {devices/lab_pin.sym} 780 2240 0 0 {name=p629 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 2240 0 0 {name=mc32_9
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 2210 940 2210 {lab=w32_9}
C {devices/lab_pin.sym} 940 2210 0 0 {name=p630 sig_type=std_logic lab=w32_9}
N 900 2240 900 2240 {lab=vcas}
C {devices/lab_pin.sym} 900 2240 1 0 {name=p631 sig_type=std_logic lab=vcas}
N 940 2270 940 2270 {lab=n32_9}
C {devices/lab_pin.sym} 940 2270 0 0 {name=p632 sig_type=std_logic lab=n32_9}
N 940 2240 940 2240 {lab=vss}
C {devices/lab_pin.sym} 940 2240 0 0 {name=p633 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2200 0 0 {name=mo32_9
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2170 1100 2170 {lab=out}
C {devices/lab_pin.sym} 1100 2170 0 0 {name=p634 sig_type=std_logic lab=out}
N 1060 2200 1060 2200 {lab=g32_9}
C {devices/lab_pin.sym} 1060 2200 1 0 {name=p635 sig_type=std_logic lab=g32_9}
N 1100 2230 1100 2230 {lab=w32_9}
C {devices/lab_pin.sym} 1100 2230 0 0 {name=p636 sig_type=std_logic lab=w32_9}
N 1100 2200 1100 2200 {lab=vss}
C {devices/lab_pin.sym} 1100 2200 0 0 {name=p637 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2280 0 0 {name=md32_9
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2250 1100 2250 {lab=dump}
C {devices/lab_pin.sym} 1100 2250 0 0 {name=p638 sig_type=std_logic lab=dump}
N 1060 2280 1060 2280 {lab=g32_9n}
C {devices/lab_pin.sym} 1060 2280 1 0 {name=p639 sig_type=std_logic lab=g32_9n}
N 1100 2310 1100 2310 {lab=w32_9}
C {devices/lab_pin.sym} 1100 2310 0 0 {name=p640 sig_type=std_logic lab=w32_9}
N 1100 2280 1100 2280 {lab=vss}
C {devices/lab_pin.sym} 1100 2280 0 0 {name=p641 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2480 0 0 {name=xa32_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2460 140 2460 {lab=b10n}
C {devices/lab_pin.sym} 140 2460 0 0 {name=p642 sig_type=std_logic lab=b10n}
N 140 2500 140 2500 {lab=ref_32}
C {devices/lab_pin.sym} 140 2500 0 0 {name=p643 sig_type=std_logic lab=ref_32}
N 260 2480 260 2480 {lab=s32_10}
C {devices/lab_pin.sym} 260 2480 0 0 {name=p644 sig_type=std_logic lab=s32_10}
C {sg13g2_buf_16.sym} 400 2480 0 0 {name=xb32_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2480 360 2480 {lab=s32_10}
C {devices/lab_pin.sym} 360 2480 0 0 {name=p645 sig_type=std_logic lab=s32_10}
N 440 2480 440 2480 {lab=g32_10}
C {devices/lab_pin.sym} 440 2480 0 0 {name=p646 sig_type=std_logic lab=g32_10}
C {sg13g2_inv_16.sym} 560 2480 0 0 {name=xi32_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2480 520 2480 {lab=g32_10}
C {devices/lab_pin.sym} 520 2480 0 0 {name=p647 sig_type=std_logic lab=g32_10}
N 600 2480 600 2480 {lab=g32_10n}
C {devices/lab_pin.sym} 600 2480 0 0 {name=p648 sig_type=std_logic lab=g32_10n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 2480 0 0 {name=ms32_10
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 2450 780 2450 {lab=n32_10}
C {devices/lab_pin.sym} 780 2450 0 0 {name=p649 sig_type=std_logic lab=n32_10}
N 740 2480 740 2480 {lab=vg32}
C {devices/lab_pin.sym} 740 2480 1 0 {name=p650 sig_type=std_logic lab=vg32}
N 780 2510 780 2510 {lab=vss}
C {devices/lab_pin.sym} 780 2510 0 0 {name=p651 sig_type=std_logic lab=vss}
N 780 2480 780 2480 {lab=vss}
C {devices/lab_pin.sym} 780 2480 0 0 {name=p652 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 2480 0 0 {name=mc32_10
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 2450 940 2450 {lab=w32_10}
C {devices/lab_pin.sym} 940 2450 0 0 {name=p653 sig_type=std_logic lab=w32_10}
N 900 2480 900 2480 {lab=vcas}
C {devices/lab_pin.sym} 900 2480 1 0 {name=p654 sig_type=std_logic lab=vcas}
N 940 2510 940 2510 {lab=n32_10}
C {devices/lab_pin.sym} 940 2510 0 0 {name=p655 sig_type=std_logic lab=n32_10}
N 940 2480 940 2480 {lab=vss}
C {devices/lab_pin.sym} 940 2480 0 0 {name=p656 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2440 0 0 {name=mo32_10
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2410 1100 2410 {lab=out}
C {devices/lab_pin.sym} 1100 2410 0 0 {name=p657 sig_type=std_logic lab=out}
N 1060 2440 1060 2440 {lab=g32_10}
C {devices/lab_pin.sym} 1060 2440 1 0 {name=p658 sig_type=std_logic lab=g32_10}
N 1100 2470 1100 2470 {lab=w32_10}
C {devices/lab_pin.sym} 1100 2470 0 0 {name=p659 sig_type=std_logic lab=w32_10}
N 1100 2440 1100 2440 {lab=vss}
C {devices/lab_pin.sym} 1100 2440 0 0 {name=p660 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2520 0 0 {name=md32_10
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2490 1100 2490 {lab=dump}
C {devices/lab_pin.sym} 1100 2490 0 0 {name=p661 sig_type=std_logic lab=dump}
N 1060 2520 1060 2520 {lab=g32_10n}
C {devices/lab_pin.sym} 1060 2520 1 0 {name=p662 sig_type=std_logic lab=g32_10n}
N 1100 2550 1100 2550 {lab=w32_10}
C {devices/lab_pin.sym} 1100 2550 0 0 {name=p663 sig_type=std_logic lab=w32_10}
N 1100 2520 1100 2520 {lab=vss}
C {devices/lab_pin.sym} 1100 2520 0 0 {name=p664 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2720 0 0 {name=xa32_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2700 140 2700 {lab=b11n}
C {devices/lab_pin.sym} 140 2700 0 0 {name=p665 sig_type=std_logic lab=b11n}
N 140 2740 140 2740 {lab=ref_32}
C {devices/lab_pin.sym} 140 2740 0 0 {name=p666 sig_type=std_logic lab=ref_32}
N 260 2720 260 2720 {lab=s32_11}
C {devices/lab_pin.sym} 260 2720 0 0 {name=p667 sig_type=std_logic lab=s32_11}
C {sg13g2_buf_16.sym} 400 2720 0 0 {name=xb32_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2720 360 2720 {lab=s32_11}
C {devices/lab_pin.sym} 360 2720 0 0 {name=p668 sig_type=std_logic lab=s32_11}
N 440 2720 440 2720 {lab=g32_11}
C {devices/lab_pin.sym} 440 2720 0 0 {name=p669 sig_type=std_logic lab=g32_11}
C {sg13g2_inv_16.sym} 560 2720 0 0 {name=xi32_11 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2720 520 2720 {lab=g32_11}
C {devices/lab_pin.sym} 520 2720 0 0 {name=p670 sig_type=std_logic lab=g32_11}
N 600 2720 600 2720 {lab=g32_11n}
C {devices/lab_pin.sym} 600 2720 0 0 {name=p671 sig_type=std_logic lab=g32_11n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 2720 0 0 {name=ms32_11
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 2690 780 2690 {lab=n32_11}
C {devices/lab_pin.sym} 780 2690 0 0 {name=p672 sig_type=std_logic lab=n32_11}
N 740 2720 740 2720 {lab=vg32}
C {devices/lab_pin.sym} 740 2720 1 0 {name=p673 sig_type=std_logic lab=vg32}
N 780 2750 780 2750 {lab=vss}
C {devices/lab_pin.sym} 780 2750 0 0 {name=p674 sig_type=std_logic lab=vss}
N 780 2720 780 2720 {lab=vss}
C {devices/lab_pin.sym} 780 2720 0 0 {name=p675 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 2720 0 0 {name=mc32_11
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 2690 940 2690 {lab=w32_11}
C {devices/lab_pin.sym} 940 2690 0 0 {name=p676 sig_type=std_logic lab=w32_11}
N 900 2720 900 2720 {lab=vcas}
C {devices/lab_pin.sym} 900 2720 1 0 {name=p677 sig_type=std_logic lab=vcas}
N 940 2750 940 2750 {lab=n32_11}
C {devices/lab_pin.sym} 940 2750 0 0 {name=p678 sig_type=std_logic lab=n32_11}
N 940 2720 940 2720 {lab=vss}
C {devices/lab_pin.sym} 940 2720 0 0 {name=p679 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2680 0 0 {name=mo32_11
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2650 1100 2650 {lab=out}
C {devices/lab_pin.sym} 1100 2650 0 0 {name=p680 sig_type=std_logic lab=out}
N 1060 2680 1060 2680 {lab=g32_11}
C {devices/lab_pin.sym} 1060 2680 1 0 {name=p681 sig_type=std_logic lab=g32_11}
N 1100 2710 1100 2710 {lab=w32_11}
C {devices/lab_pin.sym} 1100 2710 0 0 {name=p682 sig_type=std_logic lab=w32_11}
N 1100 2680 1100 2680 {lab=vss}
C {devices/lab_pin.sym} 1100 2680 0 0 {name=p683 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2760 0 0 {name=md32_11
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2730 1100 2730 {lab=dump}
C {devices/lab_pin.sym} 1100 2730 0 0 {name=p684 sig_type=std_logic lab=dump}
N 1060 2760 1060 2760 {lab=g32_11n}
C {devices/lab_pin.sym} 1060 2760 1 0 {name=p685 sig_type=std_logic lab=g32_11n}
N 1100 2790 1100 2790 {lab=w32_11}
C {devices/lab_pin.sym} 1100 2790 0 0 {name=p686 sig_type=std_logic lab=w32_11}
N 1100 2760 1100 2760 {lab=vss}
C {devices/lab_pin.sym} 1100 2760 0 0 {name=p687 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 2960 0 0 {name=xa32_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2940 140 2940 {lab=b12n}
C {devices/lab_pin.sym} 140 2940 0 0 {name=p688 sig_type=std_logic lab=b12n}
N 140 2980 140 2980 {lab=ref_32}
C {devices/lab_pin.sym} 140 2980 0 0 {name=p689 sig_type=std_logic lab=ref_32}
N 260 2960 260 2960 {lab=s32_12}
C {devices/lab_pin.sym} 260 2960 0 0 {name=p690 sig_type=std_logic lab=s32_12}
C {sg13g2_buf_16.sym} 400 2960 0 0 {name=xb32_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 2960 360 2960 {lab=s32_12}
C {devices/lab_pin.sym} 360 2960 0 0 {name=p691 sig_type=std_logic lab=s32_12}
N 440 2960 440 2960 {lab=g32_12}
C {devices/lab_pin.sym} 440 2960 0 0 {name=p692 sig_type=std_logic lab=g32_12}
C {sg13g2_inv_16.sym} 560 2960 0 0 {name=xi32_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2960 520 2960 {lab=g32_12}
C {devices/lab_pin.sym} 520 2960 0 0 {name=p693 sig_type=std_logic lab=g32_12}
N 600 2960 600 2960 {lab=g32_12n}
C {devices/lab_pin.sym} 600 2960 0 0 {name=p694 sig_type=std_logic lab=g32_12n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 2960 0 0 {name=ms32_12
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 2930 780 2930 {lab=n32_12}
C {devices/lab_pin.sym} 780 2930 0 0 {name=p695 sig_type=std_logic lab=n32_12}
N 740 2960 740 2960 {lab=vg32}
C {devices/lab_pin.sym} 740 2960 1 0 {name=p696 sig_type=std_logic lab=vg32}
N 780 2990 780 2990 {lab=vss}
C {devices/lab_pin.sym} 780 2990 0 0 {name=p697 sig_type=std_logic lab=vss}
N 780 2960 780 2960 {lab=vss}
C {devices/lab_pin.sym} 780 2960 0 0 {name=p698 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 2960 0 0 {name=mc32_12
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 2930 940 2930 {lab=w32_12}
C {devices/lab_pin.sym} 940 2930 0 0 {name=p699 sig_type=std_logic lab=w32_12}
N 900 2960 900 2960 {lab=vcas}
C {devices/lab_pin.sym} 900 2960 1 0 {name=p700 sig_type=std_logic lab=vcas}
N 940 2990 940 2990 {lab=n32_12}
C {devices/lab_pin.sym} 940 2990 0 0 {name=p701 sig_type=std_logic lab=n32_12}
N 940 2960 940 2960 {lab=vss}
C {devices/lab_pin.sym} 940 2960 0 0 {name=p702 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 2920 0 0 {name=mo32_12
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2890 1100 2890 {lab=out}
C {devices/lab_pin.sym} 1100 2890 0 0 {name=p703 sig_type=std_logic lab=out}
N 1060 2920 1060 2920 {lab=g32_12}
C {devices/lab_pin.sym} 1060 2920 1 0 {name=p704 sig_type=std_logic lab=g32_12}
N 1100 2950 1100 2950 {lab=w32_12}
C {devices/lab_pin.sym} 1100 2950 0 0 {name=p705 sig_type=std_logic lab=w32_12}
N 1100 2920 1100 2920 {lab=vss}
C {devices/lab_pin.sym} 1100 2920 0 0 {name=p706 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3000 0 0 {name=md32_12
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 2970 1100 2970 {lab=dump}
C {devices/lab_pin.sym} 1100 2970 0 0 {name=p707 sig_type=std_logic lab=dump}
N 1060 3000 1060 3000 {lab=g32_12n}
C {devices/lab_pin.sym} 1060 3000 1 0 {name=p708 sig_type=std_logic lab=g32_12n}
N 1100 3030 1100 3030 {lab=w32_12}
C {devices/lab_pin.sym} 1100 3030 0 0 {name=p709 sig_type=std_logic lab=w32_12}
N 1100 3000 1100 3000 {lab=vss}
C {devices/lab_pin.sym} 1100 3000 0 0 {name=p710 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3200 0 0 {name=xa32_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3180 140 3180 {lab=b13}
C {devices/lab_pin.sym} 140 3180 0 0 {name=p711 sig_type=std_logic lab=b13}
N 140 3220 140 3220 {lab=ref_32}
C {devices/lab_pin.sym} 140 3220 0 0 {name=p712 sig_type=std_logic lab=ref_32}
N 260 3200 260 3200 {lab=s32_13}
C {devices/lab_pin.sym} 260 3200 0 0 {name=p713 sig_type=std_logic lab=s32_13}
C {sg13g2_buf_16.sym} 400 3200 0 0 {name=xb32_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3200 360 3200 {lab=s32_13}
C {devices/lab_pin.sym} 360 3200 0 0 {name=p714 sig_type=std_logic lab=s32_13}
N 440 3200 440 3200 {lab=g32_13}
C {devices/lab_pin.sym} 440 3200 0 0 {name=p715 sig_type=std_logic lab=g32_13}
C {sg13g2_inv_16.sym} 560 3200 0 0 {name=xi32_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3200 520 3200 {lab=g32_13}
C {devices/lab_pin.sym} 520 3200 0 0 {name=p716 sig_type=std_logic lab=g32_13}
N 600 3200 600 3200 {lab=g32_13n}
C {devices/lab_pin.sym} 600 3200 0 0 {name=p717 sig_type=std_logic lab=g32_13n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 3200 0 0 {name=ms32_13
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 3170 780 3170 {lab=n32_13}
C {devices/lab_pin.sym} 780 3170 0 0 {name=p718 sig_type=std_logic lab=n32_13}
N 740 3200 740 3200 {lab=vg32}
C {devices/lab_pin.sym} 740 3200 1 0 {name=p719 sig_type=std_logic lab=vg32}
N 780 3230 780 3230 {lab=vss}
C {devices/lab_pin.sym} 780 3230 0 0 {name=p720 sig_type=std_logic lab=vss}
N 780 3200 780 3200 {lab=vss}
C {devices/lab_pin.sym} 780 3200 0 0 {name=p721 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 3200 0 0 {name=mc32_13
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 3170 940 3170 {lab=w32_13}
C {devices/lab_pin.sym} 940 3170 0 0 {name=p722 sig_type=std_logic lab=w32_13}
N 900 3200 900 3200 {lab=vcas}
C {devices/lab_pin.sym} 900 3200 1 0 {name=p723 sig_type=std_logic lab=vcas}
N 940 3230 940 3230 {lab=n32_13}
C {devices/lab_pin.sym} 940 3230 0 0 {name=p724 sig_type=std_logic lab=n32_13}
N 940 3200 940 3200 {lab=vss}
C {devices/lab_pin.sym} 940 3200 0 0 {name=p725 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3160 0 0 {name=mo32_13
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3130 1100 3130 {lab=out}
C {devices/lab_pin.sym} 1100 3130 0 0 {name=p726 sig_type=std_logic lab=out}
N 1060 3160 1060 3160 {lab=g32_13}
C {devices/lab_pin.sym} 1060 3160 1 0 {name=p727 sig_type=std_logic lab=g32_13}
N 1100 3190 1100 3190 {lab=w32_13}
C {devices/lab_pin.sym} 1100 3190 0 0 {name=p728 sig_type=std_logic lab=w32_13}
N 1100 3160 1100 3160 {lab=vss}
C {devices/lab_pin.sym} 1100 3160 0 0 {name=p729 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3240 0 0 {name=md32_13
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3210 1100 3210 {lab=dump}
C {devices/lab_pin.sym} 1100 3210 0 0 {name=p730 sig_type=std_logic lab=dump}
N 1060 3240 1060 3240 {lab=g32_13n}
C {devices/lab_pin.sym} 1060 3240 1 0 {name=p731 sig_type=std_logic lab=g32_13n}
N 1100 3270 1100 3270 {lab=w32_13}
C {devices/lab_pin.sym} 1100 3270 0 0 {name=p732 sig_type=std_logic lab=w32_13}
N 1100 3240 1100 3240 {lab=vss}
C {devices/lab_pin.sym} 1100 3240 0 0 {name=p733 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3440 0 0 {name=xa32_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3420 140 3420 {lab=b14}
C {devices/lab_pin.sym} 140 3420 0 0 {name=p734 sig_type=std_logic lab=b14}
N 140 3460 140 3460 {lab=ref_32}
C {devices/lab_pin.sym} 140 3460 0 0 {name=p735 sig_type=std_logic lab=ref_32}
N 260 3440 260 3440 {lab=s32_14}
C {devices/lab_pin.sym} 260 3440 0 0 {name=p736 sig_type=std_logic lab=s32_14}
C {sg13g2_buf_16.sym} 400 3440 0 0 {name=xb32_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3440 360 3440 {lab=s32_14}
C {devices/lab_pin.sym} 360 3440 0 0 {name=p737 sig_type=std_logic lab=s32_14}
N 440 3440 440 3440 {lab=g32_14}
C {devices/lab_pin.sym} 440 3440 0 0 {name=p738 sig_type=std_logic lab=g32_14}
C {sg13g2_inv_16.sym} 560 3440 0 0 {name=xi32_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3440 520 3440 {lab=g32_14}
C {devices/lab_pin.sym} 520 3440 0 0 {name=p739 sig_type=std_logic lab=g32_14}
N 600 3440 600 3440 {lab=g32_14n}
C {devices/lab_pin.sym} 600 3440 0 0 {name=p740 sig_type=std_logic lab=g32_14n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 3440 0 0 {name=ms32_14
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 3410 780 3410 {lab=n32_14}
C {devices/lab_pin.sym} 780 3410 0 0 {name=p741 sig_type=std_logic lab=n32_14}
N 740 3440 740 3440 {lab=vg32}
C {devices/lab_pin.sym} 740 3440 1 0 {name=p742 sig_type=std_logic lab=vg32}
N 780 3470 780 3470 {lab=vss}
C {devices/lab_pin.sym} 780 3470 0 0 {name=p743 sig_type=std_logic lab=vss}
N 780 3440 780 3440 {lab=vss}
C {devices/lab_pin.sym} 780 3440 0 0 {name=p744 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 3440 0 0 {name=mc32_14
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 3410 940 3410 {lab=w32_14}
C {devices/lab_pin.sym} 940 3410 0 0 {name=p745 sig_type=std_logic lab=w32_14}
N 900 3440 900 3440 {lab=vcas}
C {devices/lab_pin.sym} 900 3440 1 0 {name=p746 sig_type=std_logic lab=vcas}
N 940 3470 940 3470 {lab=n32_14}
C {devices/lab_pin.sym} 940 3470 0 0 {name=p747 sig_type=std_logic lab=n32_14}
N 940 3440 940 3440 {lab=vss}
C {devices/lab_pin.sym} 940 3440 0 0 {name=p748 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3400 0 0 {name=mo32_14
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3370 1100 3370 {lab=out}
C {devices/lab_pin.sym} 1100 3370 0 0 {name=p749 sig_type=std_logic lab=out}
N 1060 3400 1060 3400 {lab=g32_14}
C {devices/lab_pin.sym} 1060 3400 1 0 {name=p750 sig_type=std_logic lab=g32_14}
N 1100 3430 1100 3430 {lab=w32_14}
C {devices/lab_pin.sym} 1100 3430 0 0 {name=p751 sig_type=std_logic lab=w32_14}
N 1100 3400 1100 3400 {lab=vss}
C {devices/lab_pin.sym} 1100 3400 0 0 {name=p752 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3480 0 0 {name=md32_14
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3450 1100 3450 {lab=dump}
C {devices/lab_pin.sym} 1100 3450 0 0 {name=p753 sig_type=std_logic lab=dump}
N 1060 3480 1060 3480 {lab=g32_14n}
C {devices/lab_pin.sym} 1060 3480 1 0 {name=p754 sig_type=std_logic lab=g32_14n}
N 1100 3510 1100 3510 {lab=w32_14}
C {devices/lab_pin.sym} 1100 3510 0 0 {name=p755 sig_type=std_logic lab=w32_14}
N 1100 3480 1100 3480 {lab=vss}
C {devices/lab_pin.sym} 1100 3480 0 0 {name=p756 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3680 0 0 {name=xa32_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3660 140 3660 {lab=b15}
C {devices/lab_pin.sym} 140 3660 0 0 {name=p757 sig_type=std_logic lab=b15}
N 140 3700 140 3700 {lab=ref_32}
C {devices/lab_pin.sym} 140 3700 0 0 {name=p758 sig_type=std_logic lab=ref_32}
N 260 3680 260 3680 {lab=s32_15}
C {devices/lab_pin.sym} 260 3680 0 0 {name=p759 sig_type=std_logic lab=s32_15}
C {sg13g2_buf_16.sym} 400 3680 0 0 {name=xb32_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3680 360 3680 {lab=s32_15}
C {devices/lab_pin.sym} 360 3680 0 0 {name=p760 sig_type=std_logic lab=s32_15}
N 440 3680 440 3680 {lab=g32_15}
C {devices/lab_pin.sym} 440 3680 0 0 {name=p761 sig_type=std_logic lab=g32_15}
C {sg13g2_inv_16.sym} 560 3680 0 0 {name=xi32_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3680 520 3680 {lab=g32_15}
C {devices/lab_pin.sym} 520 3680 0 0 {name=p762 sig_type=std_logic lab=g32_15}
N 600 3680 600 3680 {lab=g32_15n}
C {devices/lab_pin.sym} 600 3680 0 0 {name=p763 sig_type=std_logic lab=g32_15n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 3680 0 0 {name=ms32_15
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 3650 780 3650 {lab=n32_15}
C {devices/lab_pin.sym} 780 3650 0 0 {name=p764 sig_type=std_logic lab=n32_15}
N 740 3680 740 3680 {lab=vg32}
C {devices/lab_pin.sym} 740 3680 1 0 {name=p765 sig_type=std_logic lab=vg32}
N 780 3710 780 3710 {lab=vss}
C {devices/lab_pin.sym} 780 3710 0 0 {name=p766 sig_type=std_logic lab=vss}
N 780 3680 780 3680 {lab=vss}
C {devices/lab_pin.sym} 780 3680 0 0 {name=p767 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 3680 0 0 {name=mc32_15
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 3650 940 3650 {lab=w32_15}
C {devices/lab_pin.sym} 940 3650 0 0 {name=p768 sig_type=std_logic lab=w32_15}
N 900 3680 900 3680 {lab=vcas}
C {devices/lab_pin.sym} 900 3680 1 0 {name=p769 sig_type=std_logic lab=vcas}
N 940 3710 940 3710 {lab=n32_15}
C {devices/lab_pin.sym} 940 3710 0 0 {name=p770 sig_type=std_logic lab=n32_15}
N 940 3680 940 3680 {lab=vss}
C {devices/lab_pin.sym} 940 3680 0 0 {name=p771 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3640 0 0 {name=mo32_15
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3610 1100 3610 {lab=out}
C {devices/lab_pin.sym} 1100 3610 0 0 {name=p772 sig_type=std_logic lab=out}
N 1060 3640 1060 3640 {lab=g32_15}
C {devices/lab_pin.sym} 1060 3640 1 0 {name=p773 sig_type=std_logic lab=g32_15}
N 1100 3670 1100 3670 {lab=w32_15}
C {devices/lab_pin.sym} 1100 3670 0 0 {name=p774 sig_type=std_logic lab=w32_15}
N 1100 3640 1100 3640 {lab=vss}
C {devices/lab_pin.sym} 1100 3640 0 0 {name=p775 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3720 0 0 {name=md32_15
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3690 1100 3690 {lab=dump}
C {devices/lab_pin.sym} 1100 3690 0 0 {name=p776 sig_type=std_logic lab=dump}
N 1060 3720 1060 3720 {lab=g32_15n}
C {devices/lab_pin.sym} 1060 3720 1 0 {name=p777 sig_type=std_logic lab=g32_15n}
N 1100 3750 1100 3750 {lab=w32_15}
C {devices/lab_pin.sym} 1100 3750 0 0 {name=p778 sig_type=std_logic lab=w32_15}
N 1100 3720 1100 3720 {lab=vss}
C {devices/lab_pin.sym} 1100 3720 0 0 {name=p779 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 3920 0 0 {name=xa32_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3900 140 3900 {lab=b16}
C {devices/lab_pin.sym} 140 3900 0 0 {name=p780 sig_type=std_logic lab=b16}
N 140 3940 140 3940 {lab=ref_32}
C {devices/lab_pin.sym} 140 3940 0 0 {name=p781 sig_type=std_logic lab=ref_32}
N 260 3920 260 3920 {lab=s32_16}
C {devices/lab_pin.sym} 260 3920 0 0 {name=p782 sig_type=std_logic lab=s32_16}
C {sg13g2_buf_16.sym} 400 3920 0 0 {name=xb32_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 3920 360 3920 {lab=s32_16}
C {devices/lab_pin.sym} 360 3920 0 0 {name=p783 sig_type=std_logic lab=s32_16}
N 440 3920 440 3920 {lab=g32_16}
C {devices/lab_pin.sym} 440 3920 0 0 {name=p784 sig_type=std_logic lab=g32_16}
C {sg13g2_inv_16.sym} 560 3920 0 0 {name=xi32_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3920 520 3920 {lab=g32_16}
C {devices/lab_pin.sym} 520 3920 0 0 {name=p785 sig_type=std_logic lab=g32_16}
N 600 3920 600 3920 {lab=g32_16n}
C {devices/lab_pin.sym} 600 3920 0 0 {name=p786 sig_type=std_logic lab=g32_16n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 3920 0 0 {name=ms32_16
w=8u
l=8u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 3890 780 3890 {lab=n32_16}
C {devices/lab_pin.sym} 780 3890 0 0 {name=p787 sig_type=std_logic lab=n32_16}
N 740 3920 740 3920 {lab=vg32}
C {devices/lab_pin.sym} 740 3920 1 0 {name=p788 sig_type=std_logic lab=vg32}
N 780 3950 780 3950 {lab=vss}
C {devices/lab_pin.sym} 780 3950 0 0 {name=p789 sig_type=std_logic lab=vss}
N 780 3920 780 3920 {lab=vss}
C {devices/lab_pin.sym} 780 3920 0 0 {name=p790 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 3920 0 0 {name=mc32_16
w=8u
l=8u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 3890 940 3890 {lab=w32_16}
C {devices/lab_pin.sym} 940 3890 0 0 {name=p791 sig_type=std_logic lab=w32_16}
N 900 3920 900 3920 {lab=vcas}
C {devices/lab_pin.sym} 900 3920 1 0 {name=p792 sig_type=std_logic lab=vcas}
N 940 3950 940 3950 {lab=n32_16}
C {devices/lab_pin.sym} 940 3950 0 0 {name=p793 sig_type=std_logic lab=n32_16}
N 940 3920 940 3920 {lab=vss}
C {devices/lab_pin.sym} 940 3920 0 0 {name=p794 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3880 0 0 {name=mo32_16
w=8u
l=0.5u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3850 1100 3850 {lab=out}
C {devices/lab_pin.sym} 1100 3850 0 0 {name=p795 sig_type=std_logic lab=out}
N 1060 3880 1060 3880 {lab=g32_16}
C {devices/lab_pin.sym} 1060 3880 1 0 {name=p796 sig_type=std_logic lab=g32_16}
N 1100 3910 1100 3910 {lab=w32_16}
C {devices/lab_pin.sym} 1100 3910 0 0 {name=p797 sig_type=std_logic lab=w32_16}
N 1100 3880 1100 3880 {lab=vss}
C {devices/lab_pin.sym} 1100 3880 0 0 {name=p798 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 3960 0 0 {name=md32_16
w=8u
l=0.5u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 3930 1100 3930 {lab=dump}
C {devices/lab_pin.sym} 1100 3930 0 0 {name=p799 sig_type=std_logic lab=dump}
N 1060 3960 1060 3960 {lab=g32_16n}
C {devices/lab_pin.sym} 1060 3960 1 0 {name=p800 sig_type=std_logic lab=g32_16n}
N 1100 3990 1100 3990 {lab=w32_16}
C {devices/lab_pin.sym} 1100 3990 0 0 {name=p801 sig_type=std_logic lab=w32_16}
N 1100 3960 1100 3960 {lab=vss}
C {devices/lab_pin.sym} 1100 3960 0 0 {name=p802 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4160 0 0 {name=xa32_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4140 140 4140 {lab=b17}
C {devices/lab_pin.sym} 140 4140 0 0 {name=p803 sig_type=std_logic lab=b17}
N 140 4180 140 4180 {lab=ref_32}
C {devices/lab_pin.sym} 140 4180 0 0 {name=p804 sig_type=std_logic lab=ref_32}
N 260 4160 260 4160 {lab=s32_17}
C {devices/lab_pin.sym} 260 4160 0 0 {name=p805 sig_type=std_logic lab=s32_17}
C {sg13g2_buf_16.sym} 400 4160 0 0 {name=xb32_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4160 360 4160 {lab=s32_17}
C {devices/lab_pin.sym} 360 4160 0 0 {name=p806 sig_type=std_logic lab=s32_17}
N 440 4160 440 4160 {lab=g32_17}
C {devices/lab_pin.sym} 440 4160 0 0 {name=p807 sig_type=std_logic lab=g32_17}
C {sg13g2_inv_16.sym} 560 4160 0 0 {name=xi32_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 4160 520 4160 {lab=g32_17}
C {devices/lab_pin.sym} 520 4160 0 0 {name=p808 sig_type=std_logic lab=g32_17}
N 600 4160 600 4160 {lab=g32_17n}
C {devices/lab_pin.sym} 600 4160 0 0 {name=p809 sig_type=std_logic lab=g32_17n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 4160 0 0 {name=ms32_17
w=8u
l=8u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 4130 780 4130 {lab=n32_17}
C {devices/lab_pin.sym} 780 4130 0 0 {name=p810 sig_type=std_logic lab=n32_17}
N 740 4160 740 4160 {lab=vg32}
C {devices/lab_pin.sym} 740 4160 1 0 {name=p811 sig_type=std_logic lab=vg32}
N 780 4190 780 4190 {lab=vss}
C {devices/lab_pin.sym} 780 4190 0 0 {name=p812 sig_type=std_logic lab=vss}
N 780 4160 780 4160 {lab=vss}
C {devices/lab_pin.sym} 780 4160 0 0 {name=p813 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 4160 0 0 {name=mc32_17
w=8u
l=8u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 4130 940 4130 {lab=w32_17}
C {devices/lab_pin.sym} 940 4130 0 0 {name=p814 sig_type=std_logic lab=w32_17}
N 900 4160 900 4160 {lab=vcas}
C {devices/lab_pin.sym} 900 4160 1 0 {name=p815 sig_type=std_logic lab=vcas}
N 940 4190 940 4190 {lab=n32_17}
C {devices/lab_pin.sym} 940 4190 0 0 {name=p816 sig_type=std_logic lab=n32_17}
N 940 4160 940 4160 {lab=vss}
C {devices/lab_pin.sym} 940 4160 0 0 {name=p817 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4120 0 0 {name=mo32_17
w=8u
l=0.5u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4090 1100 4090 {lab=out}
C {devices/lab_pin.sym} 1100 4090 0 0 {name=p818 sig_type=std_logic lab=out}
N 1060 4120 1060 4120 {lab=g32_17}
C {devices/lab_pin.sym} 1060 4120 1 0 {name=p819 sig_type=std_logic lab=g32_17}
N 1100 4150 1100 4150 {lab=w32_17}
C {devices/lab_pin.sym} 1100 4150 0 0 {name=p820 sig_type=std_logic lab=w32_17}
N 1100 4120 1100 4120 {lab=vss}
C {devices/lab_pin.sym} 1100 4120 0 0 {name=p821 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4200 0 0 {name=md32_17
w=8u
l=0.5u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4170 1100 4170 {lab=dump}
C {devices/lab_pin.sym} 1100 4170 0 0 {name=p822 sig_type=std_logic lab=dump}
N 1060 4200 1060 4200 {lab=g32_17n}
C {devices/lab_pin.sym} 1060 4200 1 0 {name=p823 sig_type=std_logic lab=g32_17n}
N 1100 4230 1100 4230 {lab=w32_17}
C {devices/lab_pin.sym} 1100 4230 0 0 {name=p824 sig_type=std_logic lab=w32_17}
N 1100 4200 1100 4200 {lab=vss}
C {devices/lab_pin.sym} 1100 4200 0 0 {name=p825 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4400 0 0 {name=xa32_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4380 140 4380 {lab=b18}
C {devices/lab_pin.sym} 140 4380 0 0 {name=p826 sig_type=std_logic lab=b18}
N 140 4420 140 4420 {lab=ref_32}
C {devices/lab_pin.sym} 140 4420 0 0 {name=p827 sig_type=std_logic lab=ref_32}
N 260 4400 260 4400 {lab=s32_18}
C {devices/lab_pin.sym} 260 4400 0 0 {name=p828 sig_type=std_logic lab=s32_18}
C {sg13g2_buf_16.sym} 400 4400 0 0 {name=xb32_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4400 360 4400 {lab=s32_18}
C {devices/lab_pin.sym} 360 4400 0 0 {name=p829 sig_type=std_logic lab=s32_18}
N 440 4400 440 4400 {lab=g32_18}
C {devices/lab_pin.sym} 440 4400 0 0 {name=p830 sig_type=std_logic lab=g32_18}
C {sg13g2_inv_16.sym} 560 4400 0 0 {name=xi32_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 4400 520 4400 {lab=g32_18}
C {devices/lab_pin.sym} 520 4400 0 0 {name=p831 sig_type=std_logic lab=g32_18}
N 600 4400 600 4400 {lab=g32_18n}
C {devices/lab_pin.sym} 600 4400 0 0 {name=p832 sig_type=std_logic lab=g32_18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 4400 0 0 {name=ms32_18
w=8u
l=8u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 4370 780 4370 {lab=n32_18}
C {devices/lab_pin.sym} 780 4370 0 0 {name=p833 sig_type=std_logic lab=n32_18}
N 740 4400 740 4400 {lab=vg32}
C {devices/lab_pin.sym} 740 4400 1 0 {name=p834 sig_type=std_logic lab=vg32}
N 780 4430 780 4430 {lab=vss}
C {devices/lab_pin.sym} 780 4430 0 0 {name=p835 sig_type=std_logic lab=vss}
N 780 4400 780 4400 {lab=vss}
C {devices/lab_pin.sym} 780 4400 0 0 {name=p836 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 4400 0 0 {name=mc32_18
w=8u
l=8u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 4370 940 4370 {lab=w32_18}
C {devices/lab_pin.sym} 940 4370 0 0 {name=p837 sig_type=std_logic lab=w32_18}
N 900 4400 900 4400 {lab=vcas}
C {devices/lab_pin.sym} 900 4400 1 0 {name=p838 sig_type=std_logic lab=vcas}
N 940 4430 940 4430 {lab=n32_18}
C {devices/lab_pin.sym} 940 4430 0 0 {name=p839 sig_type=std_logic lab=n32_18}
N 940 4400 940 4400 {lab=vss}
C {devices/lab_pin.sym} 940 4400 0 0 {name=p840 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4360 0 0 {name=mo32_18
w=8u
l=0.5u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4330 1100 4330 {lab=out}
C {devices/lab_pin.sym} 1100 4330 0 0 {name=p841 sig_type=std_logic lab=out}
N 1060 4360 1060 4360 {lab=g32_18}
C {devices/lab_pin.sym} 1060 4360 1 0 {name=p842 sig_type=std_logic lab=g32_18}
N 1100 4390 1100 4390 {lab=w32_18}
C {devices/lab_pin.sym} 1100 4390 0 0 {name=p843 sig_type=std_logic lab=w32_18}
N 1100 4360 1100 4360 {lab=vss}
C {devices/lab_pin.sym} 1100 4360 0 0 {name=p844 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4440 0 0 {name=md32_18
w=8u
l=0.5u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4410 1100 4410 {lab=dump}
C {devices/lab_pin.sym} 1100 4410 0 0 {name=p845 sig_type=std_logic lab=dump}
N 1060 4440 1060 4440 {lab=g32_18n}
C {devices/lab_pin.sym} 1060 4440 1 0 {name=p846 sig_type=std_logic lab=g32_18n}
N 1100 4470 1100 4470 {lab=w32_18}
C {devices/lab_pin.sym} 1100 4470 0 0 {name=p847 sig_type=std_logic lab=w32_18}
N 1100 4440 1100 4440 {lab=vss}
C {devices/lab_pin.sym} 1100 4440 0 0 {name=p848 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4640 0 0 {name=xa32_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4620 140 4620 {lab=b19}
C {devices/lab_pin.sym} 140 4620 0 0 {name=p849 sig_type=std_logic lab=b19}
N 140 4660 140 4660 {lab=ref_32}
C {devices/lab_pin.sym} 140 4660 0 0 {name=p850 sig_type=std_logic lab=ref_32}
N 260 4640 260 4640 {lab=s32_19}
C {devices/lab_pin.sym} 260 4640 0 0 {name=p851 sig_type=std_logic lab=s32_19}
C {sg13g2_buf_16.sym} 400 4640 0 0 {name=xb32_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4640 360 4640 {lab=s32_19}
C {devices/lab_pin.sym} 360 4640 0 0 {name=p852 sig_type=std_logic lab=s32_19}
N 440 4640 440 4640 {lab=g32_19}
C {devices/lab_pin.sym} 440 4640 0 0 {name=p853 sig_type=std_logic lab=g32_19}
C {sg13g2_inv_16.sym} 560 4640 0 0 {name=xi32_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 4640 520 4640 {lab=g32_19}
C {devices/lab_pin.sym} 520 4640 0 0 {name=p854 sig_type=std_logic lab=g32_19}
N 600 4640 600 4640 {lab=g32_19n}
C {devices/lab_pin.sym} 600 4640 0 0 {name=p855 sig_type=std_logic lab=g32_19n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 4640 0 0 {name=ms32_19
w=8u
l=8u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 4610 780 4610 {lab=n32_19}
C {devices/lab_pin.sym} 780 4610 0 0 {name=p856 sig_type=std_logic lab=n32_19}
N 740 4640 740 4640 {lab=vg32}
C {devices/lab_pin.sym} 740 4640 1 0 {name=p857 sig_type=std_logic lab=vg32}
N 780 4670 780 4670 {lab=vss}
C {devices/lab_pin.sym} 780 4670 0 0 {name=p858 sig_type=std_logic lab=vss}
N 780 4640 780 4640 {lab=vss}
C {devices/lab_pin.sym} 780 4640 0 0 {name=p859 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 4640 0 0 {name=mc32_19
w=8u
l=8u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 4610 940 4610 {lab=w32_19}
C {devices/lab_pin.sym} 940 4610 0 0 {name=p860 sig_type=std_logic lab=w32_19}
N 900 4640 900 4640 {lab=vcas}
C {devices/lab_pin.sym} 900 4640 1 0 {name=p861 sig_type=std_logic lab=vcas}
N 940 4670 940 4670 {lab=n32_19}
C {devices/lab_pin.sym} 940 4670 0 0 {name=p862 sig_type=std_logic lab=n32_19}
N 940 4640 940 4640 {lab=vss}
C {devices/lab_pin.sym} 940 4640 0 0 {name=p863 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4600 0 0 {name=mo32_19
w=8u
l=0.5u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4570 1100 4570 {lab=out}
C {devices/lab_pin.sym} 1100 4570 0 0 {name=p864 sig_type=std_logic lab=out}
N 1060 4600 1060 4600 {lab=g32_19}
C {devices/lab_pin.sym} 1060 4600 1 0 {name=p865 sig_type=std_logic lab=g32_19}
N 1100 4630 1100 4630 {lab=w32_19}
C {devices/lab_pin.sym} 1100 4630 0 0 {name=p866 sig_type=std_logic lab=w32_19}
N 1100 4600 1100 4600 {lab=vss}
C {devices/lab_pin.sym} 1100 4600 0 0 {name=p867 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4680 0 0 {name=md32_19
w=8u
l=0.5u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4650 1100 4650 {lab=dump}
C {devices/lab_pin.sym} 1100 4650 0 0 {name=p868 sig_type=std_logic lab=dump}
N 1060 4680 1060 4680 {lab=g32_19n}
C {devices/lab_pin.sym} 1060 4680 1 0 {name=p869 sig_type=std_logic lab=g32_19n}
N 1100 4710 1100 4710 {lab=w32_19}
C {devices/lab_pin.sym} 1100 4710 0 0 {name=p870 sig_type=std_logic lab=w32_19}
N 1100 4680 1100 4680 {lab=vss}
C {devices/lab_pin.sym} 1100 4680 0 0 {name=p871 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 4880 0 0 {name=xa32_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4860 140 4860 {lab=b20}
C {devices/lab_pin.sym} 140 4860 0 0 {name=p872 sig_type=std_logic lab=b20}
N 140 4900 140 4900 {lab=ref_32}
C {devices/lab_pin.sym} 140 4900 0 0 {name=p873 sig_type=std_logic lab=ref_32}
N 260 4880 260 4880 {lab=s32_20}
C {devices/lab_pin.sym} 260 4880 0 0 {name=p874 sig_type=std_logic lab=s32_20}
C {sg13g2_buf_16.sym} 400 4880 0 0 {name=xb32_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 4880 360 4880 {lab=s32_20}
C {devices/lab_pin.sym} 360 4880 0 0 {name=p875 sig_type=std_logic lab=s32_20}
N 440 4880 440 4880 {lab=g32_20}
C {devices/lab_pin.sym} 440 4880 0 0 {name=p876 sig_type=std_logic lab=g32_20}
C {sg13g2_inv_16.sym} 560 4880 0 0 {name=xi32_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 4880 520 4880 {lab=g32_20}
C {devices/lab_pin.sym} 520 4880 0 0 {name=p877 sig_type=std_logic lab=g32_20}
N 600 4880 600 4880 {lab=g32_20n}
C {devices/lab_pin.sym} 600 4880 0 0 {name=p878 sig_type=std_logic lab=g32_20n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 4880 0 0 {name=ms32_20
w=8u
l=8u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 4850 780 4850 {lab=n32_20}
C {devices/lab_pin.sym} 780 4850 0 0 {name=p879 sig_type=std_logic lab=n32_20}
N 740 4880 740 4880 {lab=vg32}
C {devices/lab_pin.sym} 740 4880 1 0 {name=p880 sig_type=std_logic lab=vg32}
N 780 4910 780 4910 {lab=vss}
C {devices/lab_pin.sym} 780 4910 0 0 {name=p881 sig_type=std_logic lab=vss}
N 780 4880 780 4880 {lab=vss}
C {devices/lab_pin.sym} 780 4880 0 0 {name=p882 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 4880 0 0 {name=mc32_20
w=8u
l=8u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 4850 940 4850 {lab=w32_20}
C {devices/lab_pin.sym} 940 4850 0 0 {name=p883 sig_type=std_logic lab=w32_20}
N 900 4880 900 4880 {lab=vcas}
C {devices/lab_pin.sym} 900 4880 1 0 {name=p884 sig_type=std_logic lab=vcas}
N 940 4910 940 4910 {lab=n32_20}
C {devices/lab_pin.sym} 940 4910 0 0 {name=p885 sig_type=std_logic lab=n32_20}
N 940 4880 940 4880 {lab=vss}
C {devices/lab_pin.sym} 940 4880 0 0 {name=p886 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4840 0 0 {name=mo32_20
w=8u
l=0.5u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4810 1100 4810 {lab=out}
C {devices/lab_pin.sym} 1100 4810 0 0 {name=p887 sig_type=std_logic lab=out}
N 1060 4840 1060 4840 {lab=g32_20}
C {devices/lab_pin.sym} 1060 4840 1 0 {name=p888 sig_type=std_logic lab=g32_20}
N 1100 4870 1100 4870 {lab=w32_20}
C {devices/lab_pin.sym} 1100 4870 0 0 {name=p889 sig_type=std_logic lab=w32_20}
N 1100 4840 1100 4840 {lab=vss}
C {devices/lab_pin.sym} 1100 4840 0 0 {name=p890 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 4920 0 0 {name=md32_20
w=8u
l=0.5u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 4890 1100 4890 {lab=dump}
C {devices/lab_pin.sym} 1100 4890 0 0 {name=p891 sig_type=std_logic lab=dump}
N 1060 4920 1060 4920 {lab=g32_20n}
C {devices/lab_pin.sym} 1060 4920 1 0 {name=p892 sig_type=std_logic lab=g32_20n}
N 1100 4950 1100 4950 {lab=w32_20}
C {devices/lab_pin.sym} 1100 4950 0 0 {name=p893 sig_type=std_logic lab=w32_20}
N 1100 4920 1100 4920 {lab=vss}
C {devices/lab_pin.sym} 1100 4920 0 0 {name=p894 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5120 0 0 {name=xa32_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5100 140 5100 {lab=b21}
C {devices/lab_pin.sym} 140 5100 0 0 {name=p895 sig_type=std_logic lab=b21}
N 140 5140 140 5140 {lab=ref_32}
C {devices/lab_pin.sym} 140 5140 0 0 {name=p896 sig_type=std_logic lab=ref_32}
N 260 5120 260 5120 {lab=s32_21}
C {devices/lab_pin.sym} 260 5120 0 0 {name=p897 sig_type=std_logic lab=s32_21}
C {sg13g2_buf_16.sym} 400 5120 0 0 {name=xb32_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5120 360 5120 {lab=s32_21}
C {devices/lab_pin.sym} 360 5120 0 0 {name=p898 sig_type=std_logic lab=s32_21}
N 440 5120 440 5120 {lab=g32_21}
C {devices/lab_pin.sym} 440 5120 0 0 {name=p899 sig_type=std_logic lab=g32_21}
C {sg13g2_inv_16.sym} 560 5120 0 0 {name=xi32_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 5120 520 5120 {lab=g32_21}
C {devices/lab_pin.sym} 520 5120 0 0 {name=p900 sig_type=std_logic lab=g32_21}
N 600 5120 600 5120 {lab=g32_21n}
C {devices/lab_pin.sym} 600 5120 0 0 {name=p901 sig_type=std_logic lab=g32_21n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 5120 0 0 {name=ms32_21
w=8u
l=8u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 5090 780 5090 {lab=n32_21}
C {devices/lab_pin.sym} 780 5090 0 0 {name=p902 sig_type=std_logic lab=n32_21}
N 740 5120 740 5120 {lab=vg32}
C {devices/lab_pin.sym} 740 5120 1 0 {name=p903 sig_type=std_logic lab=vg32}
N 780 5150 780 5150 {lab=vss}
C {devices/lab_pin.sym} 780 5150 0 0 {name=p904 sig_type=std_logic lab=vss}
N 780 5120 780 5120 {lab=vss}
C {devices/lab_pin.sym} 780 5120 0 0 {name=p905 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 5120 0 0 {name=mc32_21
w=8u
l=8u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 5090 940 5090 {lab=w32_21}
C {devices/lab_pin.sym} 940 5090 0 0 {name=p906 sig_type=std_logic lab=w32_21}
N 900 5120 900 5120 {lab=vcas}
C {devices/lab_pin.sym} 900 5120 1 0 {name=p907 sig_type=std_logic lab=vcas}
N 940 5150 940 5150 {lab=n32_21}
C {devices/lab_pin.sym} 940 5150 0 0 {name=p908 sig_type=std_logic lab=n32_21}
N 940 5120 940 5120 {lab=vss}
C {devices/lab_pin.sym} 940 5120 0 0 {name=p909 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5080 0 0 {name=mo32_21
w=8u
l=0.5u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5050 1100 5050 {lab=out}
C {devices/lab_pin.sym} 1100 5050 0 0 {name=p910 sig_type=std_logic lab=out}
N 1060 5080 1060 5080 {lab=g32_21}
C {devices/lab_pin.sym} 1060 5080 1 0 {name=p911 sig_type=std_logic lab=g32_21}
N 1100 5110 1100 5110 {lab=w32_21}
C {devices/lab_pin.sym} 1100 5110 0 0 {name=p912 sig_type=std_logic lab=w32_21}
N 1100 5080 1100 5080 {lab=vss}
C {devices/lab_pin.sym} 1100 5080 0 0 {name=p913 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5160 0 0 {name=md32_21
w=8u
l=0.5u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5130 1100 5130 {lab=dump}
C {devices/lab_pin.sym} 1100 5130 0 0 {name=p914 sig_type=std_logic lab=dump}
N 1060 5160 1060 5160 {lab=g32_21n}
C {devices/lab_pin.sym} 1060 5160 1 0 {name=p915 sig_type=std_logic lab=g32_21n}
N 1100 5190 1100 5190 {lab=w32_21}
C {devices/lab_pin.sym} 1100 5190 0 0 {name=p916 sig_type=std_logic lab=w32_21}
N 1100 5160 1100 5160 {lab=vss}
C {devices/lab_pin.sym} 1100 5160 0 0 {name=p917 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5360 0 0 {name=xa32_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5340 140 5340 {lab=b22}
C {devices/lab_pin.sym} 140 5340 0 0 {name=p918 sig_type=std_logic lab=b22}
N 140 5380 140 5380 {lab=ref_32}
C {devices/lab_pin.sym} 140 5380 0 0 {name=p919 sig_type=std_logic lab=ref_32}
N 260 5360 260 5360 {lab=s32_22}
C {devices/lab_pin.sym} 260 5360 0 0 {name=p920 sig_type=std_logic lab=s32_22}
C {sg13g2_buf_16.sym} 400 5360 0 0 {name=xb32_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5360 360 5360 {lab=s32_22}
C {devices/lab_pin.sym} 360 5360 0 0 {name=p921 sig_type=std_logic lab=s32_22}
N 440 5360 440 5360 {lab=g32_22}
C {devices/lab_pin.sym} 440 5360 0 0 {name=p922 sig_type=std_logic lab=g32_22}
C {sg13g2_inv_16.sym} 560 5360 0 0 {name=xi32_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 5360 520 5360 {lab=g32_22}
C {devices/lab_pin.sym} 520 5360 0 0 {name=p923 sig_type=std_logic lab=g32_22}
N 600 5360 600 5360 {lab=g32_22n}
C {devices/lab_pin.sym} 600 5360 0 0 {name=p924 sig_type=std_logic lab=g32_22n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 5360 0 0 {name=ms32_22
w=8u
l=8u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 5330 780 5330 {lab=n32_22}
C {devices/lab_pin.sym} 780 5330 0 0 {name=p925 sig_type=std_logic lab=n32_22}
N 740 5360 740 5360 {lab=vg32}
C {devices/lab_pin.sym} 740 5360 1 0 {name=p926 sig_type=std_logic lab=vg32}
N 780 5390 780 5390 {lab=vss}
C {devices/lab_pin.sym} 780 5390 0 0 {name=p927 sig_type=std_logic lab=vss}
N 780 5360 780 5360 {lab=vss}
C {devices/lab_pin.sym} 780 5360 0 0 {name=p928 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 5360 0 0 {name=mc32_22
w=8u
l=8u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 5330 940 5330 {lab=w32_22}
C {devices/lab_pin.sym} 940 5330 0 0 {name=p929 sig_type=std_logic lab=w32_22}
N 900 5360 900 5360 {lab=vcas}
C {devices/lab_pin.sym} 900 5360 1 0 {name=p930 sig_type=std_logic lab=vcas}
N 940 5390 940 5390 {lab=n32_22}
C {devices/lab_pin.sym} 940 5390 0 0 {name=p931 sig_type=std_logic lab=n32_22}
N 940 5360 940 5360 {lab=vss}
C {devices/lab_pin.sym} 940 5360 0 0 {name=p932 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5320 0 0 {name=mo32_22
w=8u
l=0.5u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5290 1100 5290 {lab=out}
C {devices/lab_pin.sym} 1100 5290 0 0 {name=p933 sig_type=std_logic lab=out}
N 1060 5320 1060 5320 {lab=g32_22}
C {devices/lab_pin.sym} 1060 5320 1 0 {name=p934 sig_type=std_logic lab=g32_22}
N 1100 5350 1100 5350 {lab=w32_22}
C {devices/lab_pin.sym} 1100 5350 0 0 {name=p935 sig_type=std_logic lab=w32_22}
N 1100 5320 1100 5320 {lab=vss}
C {devices/lab_pin.sym} 1100 5320 0 0 {name=p936 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5400 0 0 {name=md32_22
w=8u
l=0.5u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5370 1100 5370 {lab=dump}
C {devices/lab_pin.sym} 1100 5370 0 0 {name=p937 sig_type=std_logic lab=dump}
N 1060 5400 1060 5400 {lab=g32_22n}
C {devices/lab_pin.sym} 1060 5400 1 0 {name=p938 sig_type=std_logic lab=g32_22n}
N 1100 5430 1100 5430 {lab=w32_22}
C {devices/lab_pin.sym} 1100 5430 0 0 {name=p939 sig_type=std_logic lab=w32_22}
N 1100 5400 1100 5400 {lab=vss}
C {devices/lab_pin.sym} 1100 5400 0 0 {name=p940 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5600 0 0 {name=xa32_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5580 140 5580 {lab=b23}
C {devices/lab_pin.sym} 140 5580 0 0 {name=p941 sig_type=std_logic lab=b23}
N 140 5620 140 5620 {lab=ref_32}
C {devices/lab_pin.sym} 140 5620 0 0 {name=p942 sig_type=std_logic lab=ref_32}
N 260 5600 260 5600 {lab=s32_23}
C {devices/lab_pin.sym} 260 5600 0 0 {name=p943 sig_type=std_logic lab=s32_23}
C {sg13g2_buf_16.sym} 400 5600 0 0 {name=xb32_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5600 360 5600 {lab=s32_23}
C {devices/lab_pin.sym} 360 5600 0 0 {name=p944 sig_type=std_logic lab=s32_23}
N 440 5600 440 5600 {lab=g32_23}
C {devices/lab_pin.sym} 440 5600 0 0 {name=p945 sig_type=std_logic lab=g32_23}
C {sg13g2_inv_16.sym} 560 5600 0 0 {name=xi32_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 5600 520 5600 {lab=g32_23}
C {devices/lab_pin.sym} 520 5600 0 0 {name=p946 sig_type=std_logic lab=g32_23}
N 600 5600 600 5600 {lab=g32_23n}
C {devices/lab_pin.sym} 600 5600 0 0 {name=p947 sig_type=std_logic lab=g32_23n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 5600 0 0 {name=ms32_23
w=8u
l=8u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 5570 780 5570 {lab=n32_23}
C {devices/lab_pin.sym} 780 5570 0 0 {name=p948 sig_type=std_logic lab=n32_23}
N 740 5600 740 5600 {lab=vg32}
C {devices/lab_pin.sym} 740 5600 1 0 {name=p949 sig_type=std_logic lab=vg32}
N 780 5630 780 5630 {lab=vss}
C {devices/lab_pin.sym} 780 5630 0 0 {name=p950 sig_type=std_logic lab=vss}
N 780 5600 780 5600 {lab=vss}
C {devices/lab_pin.sym} 780 5600 0 0 {name=p951 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 5600 0 0 {name=mc32_23
w=8u
l=8u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 5570 940 5570 {lab=w32_23}
C {devices/lab_pin.sym} 940 5570 0 0 {name=p952 sig_type=std_logic lab=w32_23}
N 900 5600 900 5600 {lab=vcas}
C {devices/lab_pin.sym} 900 5600 1 0 {name=p953 sig_type=std_logic lab=vcas}
N 940 5630 940 5630 {lab=n32_23}
C {devices/lab_pin.sym} 940 5630 0 0 {name=p954 sig_type=std_logic lab=n32_23}
N 940 5600 940 5600 {lab=vss}
C {devices/lab_pin.sym} 940 5600 0 0 {name=p955 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5560 0 0 {name=mo32_23
w=8u
l=0.5u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5530 1100 5530 {lab=out}
C {devices/lab_pin.sym} 1100 5530 0 0 {name=p956 sig_type=std_logic lab=out}
N 1060 5560 1060 5560 {lab=g32_23}
C {devices/lab_pin.sym} 1060 5560 1 0 {name=p957 sig_type=std_logic lab=g32_23}
N 1100 5590 1100 5590 {lab=w32_23}
C {devices/lab_pin.sym} 1100 5590 0 0 {name=p958 sig_type=std_logic lab=w32_23}
N 1100 5560 1100 5560 {lab=vss}
C {devices/lab_pin.sym} 1100 5560 0 0 {name=p959 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5640 0 0 {name=md32_23
w=8u
l=0.5u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5610 1100 5610 {lab=dump}
C {devices/lab_pin.sym} 1100 5610 0 0 {name=p960 sig_type=std_logic lab=dump}
N 1060 5640 1060 5640 {lab=g32_23n}
C {devices/lab_pin.sym} 1060 5640 1 0 {name=p961 sig_type=std_logic lab=g32_23n}
N 1100 5670 1100 5670 {lab=w32_23}
C {devices/lab_pin.sym} 1100 5670 0 0 {name=p962 sig_type=std_logic lab=w32_23}
N 1100 5640 1100 5640 {lab=vss}
C {devices/lab_pin.sym} 1100 5640 0 0 {name=p963 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 5840 0 0 {name=xa32_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 5820 140 5820 {lab=b24}
C {devices/lab_pin.sym} 140 5820 0 0 {name=p964 sig_type=std_logic lab=b24}
N 140 5860 140 5860 {lab=ref_32}
C {devices/lab_pin.sym} 140 5860 0 0 {name=p965 sig_type=std_logic lab=ref_32}
N 260 5840 260 5840 {lab=s32_24}
C {devices/lab_pin.sym} 260 5840 0 0 {name=p966 sig_type=std_logic lab=s32_24}
C {sg13g2_buf_16.sym} 400 5840 0 0 {name=xb32_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 5840 360 5840 {lab=s32_24}
C {devices/lab_pin.sym} 360 5840 0 0 {name=p967 sig_type=std_logic lab=s32_24}
N 440 5840 440 5840 {lab=g32_24}
C {devices/lab_pin.sym} 440 5840 0 0 {name=p968 sig_type=std_logic lab=g32_24}
C {sg13g2_inv_16.sym} 560 5840 0 0 {name=xi32_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 5840 520 5840 {lab=g32_24}
C {devices/lab_pin.sym} 520 5840 0 0 {name=p969 sig_type=std_logic lab=g32_24}
N 600 5840 600 5840 {lab=g32_24n}
C {devices/lab_pin.sym} 600 5840 0 0 {name=p970 sig_type=std_logic lab=g32_24n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 5840 0 0 {name=ms32_24
w=8u
l=8u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 5810 780 5810 {lab=n32_24}
C {devices/lab_pin.sym} 780 5810 0 0 {name=p971 sig_type=std_logic lab=n32_24}
N 740 5840 740 5840 {lab=vg32}
C {devices/lab_pin.sym} 740 5840 1 0 {name=p972 sig_type=std_logic lab=vg32}
N 780 5870 780 5870 {lab=vss}
C {devices/lab_pin.sym} 780 5870 0 0 {name=p973 sig_type=std_logic lab=vss}
N 780 5840 780 5840 {lab=vss}
C {devices/lab_pin.sym} 780 5840 0 0 {name=p974 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 5840 0 0 {name=mc32_24
w=8u
l=8u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 5810 940 5810 {lab=w32_24}
C {devices/lab_pin.sym} 940 5810 0 0 {name=p975 sig_type=std_logic lab=w32_24}
N 900 5840 900 5840 {lab=vcas}
C {devices/lab_pin.sym} 900 5840 1 0 {name=p976 sig_type=std_logic lab=vcas}
N 940 5870 940 5870 {lab=n32_24}
C {devices/lab_pin.sym} 940 5870 0 0 {name=p977 sig_type=std_logic lab=n32_24}
N 940 5840 940 5840 {lab=vss}
C {devices/lab_pin.sym} 940 5840 0 0 {name=p978 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5800 0 0 {name=mo32_24
w=8u
l=0.5u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5770 1100 5770 {lab=out}
C {devices/lab_pin.sym} 1100 5770 0 0 {name=p979 sig_type=std_logic lab=out}
N 1060 5800 1060 5800 {lab=g32_24}
C {devices/lab_pin.sym} 1060 5800 1 0 {name=p980 sig_type=std_logic lab=g32_24}
N 1100 5830 1100 5830 {lab=w32_24}
C {devices/lab_pin.sym} 1100 5830 0 0 {name=p981 sig_type=std_logic lab=w32_24}
N 1100 5800 1100 5800 {lab=vss}
C {devices/lab_pin.sym} 1100 5800 0 0 {name=p982 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 5880 0 0 {name=md32_24
w=8u
l=0.5u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 5850 1100 5850 {lab=dump}
C {devices/lab_pin.sym} 1100 5850 0 0 {name=p983 sig_type=std_logic lab=dump}
N 1060 5880 1060 5880 {lab=g32_24n}
C {devices/lab_pin.sym} 1060 5880 1 0 {name=p984 sig_type=std_logic lab=g32_24n}
N 1100 5910 1100 5910 {lab=w32_24}
C {devices/lab_pin.sym} 1100 5910 0 0 {name=p985 sig_type=std_logic lab=w32_24}
N 1100 5880 1100 5880 {lab=vss}
C {devices/lab_pin.sym} 1100 5880 0 0 {name=p986 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6080 0 0 {name=xa32_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6060 140 6060 {lab=b25}
C {devices/lab_pin.sym} 140 6060 0 0 {name=p987 sig_type=std_logic lab=b25}
N 140 6100 140 6100 {lab=ref_32}
C {devices/lab_pin.sym} 140 6100 0 0 {name=p988 sig_type=std_logic lab=ref_32}
N 260 6080 260 6080 {lab=s32_25}
C {devices/lab_pin.sym} 260 6080 0 0 {name=p989 sig_type=std_logic lab=s32_25}
C {sg13g2_buf_16.sym} 400 6080 0 0 {name=xb32_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6080 360 6080 {lab=s32_25}
C {devices/lab_pin.sym} 360 6080 0 0 {name=p990 sig_type=std_logic lab=s32_25}
N 440 6080 440 6080 {lab=g32_25}
C {devices/lab_pin.sym} 440 6080 0 0 {name=p991 sig_type=std_logic lab=g32_25}
C {sg13g2_inv_16.sym} 560 6080 0 0 {name=xi32_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 6080 520 6080 {lab=g32_25}
C {devices/lab_pin.sym} 520 6080 0 0 {name=p992 sig_type=std_logic lab=g32_25}
N 600 6080 600 6080 {lab=g32_25n}
C {devices/lab_pin.sym} 600 6080 0 0 {name=p993 sig_type=std_logic lab=g32_25n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 6080 0 0 {name=ms32_25
w=8u
l=8u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 6050 780 6050 {lab=n32_25}
C {devices/lab_pin.sym} 780 6050 0 0 {name=p994 sig_type=std_logic lab=n32_25}
N 740 6080 740 6080 {lab=vg32}
C {devices/lab_pin.sym} 740 6080 1 0 {name=p995 sig_type=std_logic lab=vg32}
N 780 6110 780 6110 {lab=vss}
C {devices/lab_pin.sym} 780 6110 0 0 {name=p996 sig_type=std_logic lab=vss}
N 780 6080 780 6080 {lab=vss}
C {devices/lab_pin.sym} 780 6080 0 0 {name=p997 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 6080 0 0 {name=mc32_25
w=8u
l=8u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 6050 940 6050 {lab=w32_25}
C {devices/lab_pin.sym} 940 6050 0 0 {name=p998 sig_type=std_logic lab=w32_25}
N 900 6080 900 6080 {lab=vcas}
C {devices/lab_pin.sym} 900 6080 1 0 {name=p999 sig_type=std_logic lab=vcas}
N 940 6110 940 6110 {lab=n32_25}
C {devices/lab_pin.sym} 940 6110 0 0 {name=p1000 sig_type=std_logic lab=n32_25}
N 940 6080 940 6080 {lab=vss}
C {devices/lab_pin.sym} 940 6080 0 0 {name=p1001 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6040 0 0 {name=mo32_25
w=8u
l=0.5u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6010 1100 6010 {lab=out}
C {devices/lab_pin.sym} 1100 6010 0 0 {name=p1002 sig_type=std_logic lab=out}
N 1060 6040 1060 6040 {lab=g32_25}
C {devices/lab_pin.sym} 1060 6040 1 0 {name=p1003 sig_type=std_logic lab=g32_25}
N 1100 6070 1100 6070 {lab=w32_25}
C {devices/lab_pin.sym} 1100 6070 0 0 {name=p1004 sig_type=std_logic lab=w32_25}
N 1100 6040 1100 6040 {lab=vss}
C {devices/lab_pin.sym} 1100 6040 0 0 {name=p1005 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6120 0 0 {name=md32_25
w=8u
l=0.5u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6090 1100 6090 {lab=dump}
C {devices/lab_pin.sym} 1100 6090 0 0 {name=p1006 sig_type=std_logic lab=dump}
N 1060 6120 1060 6120 {lab=g32_25n}
C {devices/lab_pin.sym} 1060 6120 1 0 {name=p1007 sig_type=std_logic lab=g32_25n}
N 1100 6150 1100 6150 {lab=w32_25}
C {devices/lab_pin.sym} 1100 6150 0 0 {name=p1008 sig_type=std_logic lab=w32_25}
N 1100 6120 1100 6120 {lab=vss}
C {devices/lab_pin.sym} 1100 6120 0 0 {name=p1009 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6320 0 0 {name=xa32_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6300 140 6300 {lab=b26}
C {devices/lab_pin.sym} 140 6300 0 0 {name=p1010 sig_type=std_logic lab=b26}
N 140 6340 140 6340 {lab=ref_32}
C {devices/lab_pin.sym} 140 6340 0 0 {name=p1011 sig_type=std_logic lab=ref_32}
N 260 6320 260 6320 {lab=s32_26}
C {devices/lab_pin.sym} 260 6320 0 0 {name=p1012 sig_type=std_logic lab=s32_26}
C {sg13g2_buf_16.sym} 400 6320 0 0 {name=xb32_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6320 360 6320 {lab=s32_26}
C {devices/lab_pin.sym} 360 6320 0 0 {name=p1013 sig_type=std_logic lab=s32_26}
N 440 6320 440 6320 {lab=g32_26}
C {devices/lab_pin.sym} 440 6320 0 0 {name=p1014 sig_type=std_logic lab=g32_26}
C {sg13g2_inv_16.sym} 560 6320 0 0 {name=xi32_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 6320 520 6320 {lab=g32_26}
C {devices/lab_pin.sym} 520 6320 0 0 {name=p1015 sig_type=std_logic lab=g32_26}
N 600 6320 600 6320 {lab=g32_26n}
C {devices/lab_pin.sym} 600 6320 0 0 {name=p1016 sig_type=std_logic lab=g32_26n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 6320 0 0 {name=ms32_26
w=8u
l=8u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 6290 780 6290 {lab=n32_26}
C {devices/lab_pin.sym} 780 6290 0 0 {name=p1017 sig_type=std_logic lab=n32_26}
N 740 6320 740 6320 {lab=vg32}
C {devices/lab_pin.sym} 740 6320 1 0 {name=p1018 sig_type=std_logic lab=vg32}
N 780 6350 780 6350 {lab=vss}
C {devices/lab_pin.sym} 780 6350 0 0 {name=p1019 sig_type=std_logic lab=vss}
N 780 6320 780 6320 {lab=vss}
C {devices/lab_pin.sym} 780 6320 0 0 {name=p1020 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 6320 0 0 {name=mc32_26
w=8u
l=8u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 6290 940 6290 {lab=w32_26}
C {devices/lab_pin.sym} 940 6290 0 0 {name=p1021 sig_type=std_logic lab=w32_26}
N 900 6320 900 6320 {lab=vcas}
C {devices/lab_pin.sym} 900 6320 1 0 {name=p1022 sig_type=std_logic lab=vcas}
N 940 6350 940 6350 {lab=n32_26}
C {devices/lab_pin.sym} 940 6350 0 0 {name=p1023 sig_type=std_logic lab=n32_26}
N 940 6320 940 6320 {lab=vss}
C {devices/lab_pin.sym} 940 6320 0 0 {name=p1024 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6280 0 0 {name=mo32_26
w=8u
l=0.5u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6250 1100 6250 {lab=out}
C {devices/lab_pin.sym} 1100 6250 0 0 {name=p1025 sig_type=std_logic lab=out}
N 1060 6280 1060 6280 {lab=g32_26}
C {devices/lab_pin.sym} 1060 6280 1 0 {name=p1026 sig_type=std_logic lab=g32_26}
N 1100 6310 1100 6310 {lab=w32_26}
C {devices/lab_pin.sym} 1100 6310 0 0 {name=p1027 sig_type=std_logic lab=w32_26}
N 1100 6280 1100 6280 {lab=vss}
C {devices/lab_pin.sym} 1100 6280 0 0 {name=p1028 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6360 0 0 {name=md32_26
w=8u
l=0.5u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6330 1100 6330 {lab=dump}
C {devices/lab_pin.sym} 1100 6330 0 0 {name=p1029 sig_type=std_logic lab=dump}
N 1060 6360 1060 6360 {lab=g32_26n}
C {devices/lab_pin.sym} 1060 6360 1 0 {name=p1030 sig_type=std_logic lab=g32_26n}
N 1100 6390 1100 6390 {lab=w32_26}
C {devices/lab_pin.sym} 1100 6390 0 0 {name=p1031 sig_type=std_logic lab=w32_26}
N 1100 6360 1100 6360 {lab=vss}
C {devices/lab_pin.sym} 1100 6360 0 0 {name=p1032 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6560 0 0 {name=xa32_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6540 140 6540 {lab=b27}
C {devices/lab_pin.sym} 140 6540 0 0 {name=p1033 sig_type=std_logic lab=b27}
N 140 6580 140 6580 {lab=ref_32}
C {devices/lab_pin.sym} 140 6580 0 0 {name=p1034 sig_type=std_logic lab=ref_32}
N 260 6560 260 6560 {lab=s32_27}
C {devices/lab_pin.sym} 260 6560 0 0 {name=p1035 sig_type=std_logic lab=s32_27}
C {sg13g2_buf_16.sym} 400 6560 0 0 {name=xb32_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6560 360 6560 {lab=s32_27}
C {devices/lab_pin.sym} 360 6560 0 0 {name=p1036 sig_type=std_logic lab=s32_27}
N 440 6560 440 6560 {lab=g32_27}
C {devices/lab_pin.sym} 440 6560 0 0 {name=p1037 sig_type=std_logic lab=g32_27}
C {sg13g2_inv_16.sym} 560 6560 0 0 {name=xi32_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 6560 520 6560 {lab=g32_27}
C {devices/lab_pin.sym} 520 6560 0 0 {name=p1038 sig_type=std_logic lab=g32_27}
N 600 6560 600 6560 {lab=g32_27n}
C {devices/lab_pin.sym} 600 6560 0 0 {name=p1039 sig_type=std_logic lab=g32_27n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 6560 0 0 {name=ms32_27
w=8u
l=8u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 6530 780 6530 {lab=n32_27}
C {devices/lab_pin.sym} 780 6530 0 0 {name=p1040 sig_type=std_logic lab=n32_27}
N 740 6560 740 6560 {lab=vg32}
C {devices/lab_pin.sym} 740 6560 1 0 {name=p1041 sig_type=std_logic lab=vg32}
N 780 6590 780 6590 {lab=vss}
C {devices/lab_pin.sym} 780 6590 0 0 {name=p1042 sig_type=std_logic lab=vss}
N 780 6560 780 6560 {lab=vss}
C {devices/lab_pin.sym} 780 6560 0 0 {name=p1043 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 6560 0 0 {name=mc32_27
w=8u
l=8u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 6530 940 6530 {lab=w32_27}
C {devices/lab_pin.sym} 940 6530 0 0 {name=p1044 sig_type=std_logic lab=w32_27}
N 900 6560 900 6560 {lab=vcas}
C {devices/lab_pin.sym} 900 6560 1 0 {name=p1045 sig_type=std_logic lab=vcas}
N 940 6590 940 6590 {lab=n32_27}
C {devices/lab_pin.sym} 940 6590 0 0 {name=p1046 sig_type=std_logic lab=n32_27}
N 940 6560 940 6560 {lab=vss}
C {devices/lab_pin.sym} 940 6560 0 0 {name=p1047 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6520 0 0 {name=mo32_27
w=8u
l=0.5u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6490 1100 6490 {lab=out}
C {devices/lab_pin.sym} 1100 6490 0 0 {name=p1048 sig_type=std_logic lab=out}
N 1060 6520 1060 6520 {lab=g32_27}
C {devices/lab_pin.sym} 1060 6520 1 0 {name=p1049 sig_type=std_logic lab=g32_27}
N 1100 6550 1100 6550 {lab=w32_27}
C {devices/lab_pin.sym} 1100 6550 0 0 {name=p1050 sig_type=std_logic lab=w32_27}
N 1100 6520 1100 6520 {lab=vss}
C {devices/lab_pin.sym} 1100 6520 0 0 {name=p1051 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6600 0 0 {name=md32_27
w=8u
l=0.5u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6570 1100 6570 {lab=dump}
C {devices/lab_pin.sym} 1100 6570 0 0 {name=p1052 sig_type=std_logic lab=dump}
N 1060 6600 1060 6600 {lab=g32_27n}
C {devices/lab_pin.sym} 1060 6600 1 0 {name=p1053 sig_type=std_logic lab=g32_27n}
N 1100 6630 1100 6630 {lab=w32_27}
C {devices/lab_pin.sym} 1100 6630 0 0 {name=p1054 sig_type=std_logic lab=w32_27}
N 1100 6600 1100 6600 {lab=vss}
C {devices/lab_pin.sym} 1100 6600 0 0 {name=p1055 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 6800 0 0 {name=xa32_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 6780 140 6780 {lab=b28}
C {devices/lab_pin.sym} 140 6780 0 0 {name=p1056 sig_type=std_logic lab=b28}
N 140 6820 140 6820 {lab=ref_32}
C {devices/lab_pin.sym} 140 6820 0 0 {name=p1057 sig_type=std_logic lab=ref_32}
N 260 6800 260 6800 {lab=s32_28}
C {devices/lab_pin.sym} 260 6800 0 0 {name=p1058 sig_type=std_logic lab=s32_28}
C {sg13g2_buf_16.sym} 400 6800 0 0 {name=xb32_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 6800 360 6800 {lab=s32_28}
C {devices/lab_pin.sym} 360 6800 0 0 {name=p1059 sig_type=std_logic lab=s32_28}
N 440 6800 440 6800 {lab=g32_28}
C {devices/lab_pin.sym} 440 6800 0 0 {name=p1060 sig_type=std_logic lab=g32_28}
C {sg13g2_inv_16.sym} 560 6800 0 0 {name=xi32_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 6800 520 6800 {lab=g32_28}
C {devices/lab_pin.sym} 520 6800 0 0 {name=p1061 sig_type=std_logic lab=g32_28}
N 600 6800 600 6800 {lab=g32_28n}
C {devices/lab_pin.sym} 600 6800 0 0 {name=p1062 sig_type=std_logic lab=g32_28n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 6800 0 0 {name=ms32_28
w=8u
l=8u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 6770 780 6770 {lab=n32_28}
C {devices/lab_pin.sym} 780 6770 0 0 {name=p1063 sig_type=std_logic lab=n32_28}
N 740 6800 740 6800 {lab=vg32}
C {devices/lab_pin.sym} 740 6800 1 0 {name=p1064 sig_type=std_logic lab=vg32}
N 780 6830 780 6830 {lab=vss}
C {devices/lab_pin.sym} 780 6830 0 0 {name=p1065 sig_type=std_logic lab=vss}
N 780 6800 780 6800 {lab=vss}
C {devices/lab_pin.sym} 780 6800 0 0 {name=p1066 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 6800 0 0 {name=mc32_28
w=8u
l=8u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 6770 940 6770 {lab=w32_28}
C {devices/lab_pin.sym} 940 6770 0 0 {name=p1067 sig_type=std_logic lab=w32_28}
N 900 6800 900 6800 {lab=vcas}
C {devices/lab_pin.sym} 900 6800 1 0 {name=p1068 sig_type=std_logic lab=vcas}
N 940 6830 940 6830 {lab=n32_28}
C {devices/lab_pin.sym} 940 6830 0 0 {name=p1069 sig_type=std_logic lab=n32_28}
N 940 6800 940 6800 {lab=vss}
C {devices/lab_pin.sym} 940 6800 0 0 {name=p1070 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6760 0 0 {name=mo32_28
w=8u
l=0.5u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6730 1100 6730 {lab=out}
C {devices/lab_pin.sym} 1100 6730 0 0 {name=p1071 sig_type=std_logic lab=out}
N 1060 6760 1060 6760 {lab=g32_28}
C {devices/lab_pin.sym} 1060 6760 1 0 {name=p1072 sig_type=std_logic lab=g32_28}
N 1100 6790 1100 6790 {lab=w32_28}
C {devices/lab_pin.sym} 1100 6790 0 0 {name=p1073 sig_type=std_logic lab=w32_28}
N 1100 6760 1100 6760 {lab=vss}
C {devices/lab_pin.sym} 1100 6760 0 0 {name=p1074 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 6840 0 0 {name=md32_28
w=8u
l=0.5u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6810 1100 6810 {lab=dump}
C {devices/lab_pin.sym} 1100 6810 0 0 {name=p1075 sig_type=std_logic lab=dump}
N 1060 6840 1060 6840 {lab=g32_28n}
C {devices/lab_pin.sym} 1060 6840 1 0 {name=p1076 sig_type=std_logic lab=g32_28n}
N 1100 6870 1100 6870 {lab=w32_28}
C {devices/lab_pin.sym} 1100 6870 0 0 {name=p1077 sig_type=std_logic lab=w32_28}
N 1100 6840 1100 6840 {lab=vss}
C {devices/lab_pin.sym} 1100 6840 0 0 {name=p1078 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7040 0 0 {name=xa32_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7020 140 7020 {lab=b29}
C {devices/lab_pin.sym} 140 7020 0 0 {name=p1079 sig_type=std_logic lab=b29}
N 140 7060 140 7060 {lab=ref_32}
C {devices/lab_pin.sym} 140 7060 0 0 {name=p1080 sig_type=std_logic lab=ref_32}
N 260 7040 260 7040 {lab=s32_29}
C {devices/lab_pin.sym} 260 7040 0 0 {name=p1081 sig_type=std_logic lab=s32_29}
C {sg13g2_buf_16.sym} 400 7040 0 0 {name=xb32_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7040 360 7040 {lab=s32_29}
C {devices/lab_pin.sym} 360 7040 0 0 {name=p1082 sig_type=std_logic lab=s32_29}
N 440 7040 440 7040 {lab=g32_29}
C {devices/lab_pin.sym} 440 7040 0 0 {name=p1083 sig_type=std_logic lab=g32_29}
C {sg13g2_inv_16.sym} 560 7040 0 0 {name=xi32_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 7040 520 7040 {lab=g32_29}
C {devices/lab_pin.sym} 520 7040 0 0 {name=p1084 sig_type=std_logic lab=g32_29}
N 600 7040 600 7040 {lab=g32_29n}
C {devices/lab_pin.sym} 600 7040 0 0 {name=p1085 sig_type=std_logic lab=g32_29n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 7040 0 0 {name=ms32_29
w=8u
l=8u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 7010 780 7010 {lab=n32_29}
C {devices/lab_pin.sym} 780 7010 0 0 {name=p1086 sig_type=std_logic lab=n32_29}
N 740 7040 740 7040 {lab=vg32}
C {devices/lab_pin.sym} 740 7040 1 0 {name=p1087 sig_type=std_logic lab=vg32}
N 780 7070 780 7070 {lab=vss}
C {devices/lab_pin.sym} 780 7070 0 0 {name=p1088 sig_type=std_logic lab=vss}
N 780 7040 780 7040 {lab=vss}
C {devices/lab_pin.sym} 780 7040 0 0 {name=p1089 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 7040 0 0 {name=mc32_29
w=8u
l=8u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 7010 940 7010 {lab=w32_29}
C {devices/lab_pin.sym} 940 7010 0 0 {name=p1090 sig_type=std_logic lab=w32_29}
N 900 7040 900 7040 {lab=vcas}
C {devices/lab_pin.sym} 900 7040 1 0 {name=p1091 sig_type=std_logic lab=vcas}
N 940 7070 940 7070 {lab=n32_29}
C {devices/lab_pin.sym} 940 7070 0 0 {name=p1092 sig_type=std_logic lab=n32_29}
N 940 7040 940 7040 {lab=vss}
C {devices/lab_pin.sym} 940 7040 0 0 {name=p1093 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7000 0 0 {name=mo32_29
w=8u
l=0.5u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 6970 1100 6970 {lab=out}
C {devices/lab_pin.sym} 1100 6970 0 0 {name=p1094 sig_type=std_logic lab=out}
N 1060 7000 1060 7000 {lab=g32_29}
C {devices/lab_pin.sym} 1060 7000 1 0 {name=p1095 sig_type=std_logic lab=g32_29}
N 1100 7030 1100 7030 {lab=w32_29}
C {devices/lab_pin.sym} 1100 7030 0 0 {name=p1096 sig_type=std_logic lab=w32_29}
N 1100 7000 1100 7000 {lab=vss}
C {devices/lab_pin.sym} 1100 7000 0 0 {name=p1097 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7080 0 0 {name=md32_29
w=8u
l=0.5u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7050 1100 7050 {lab=dump}
C {devices/lab_pin.sym} 1100 7050 0 0 {name=p1098 sig_type=std_logic lab=dump}
N 1060 7080 1060 7080 {lab=g32_29n}
C {devices/lab_pin.sym} 1060 7080 1 0 {name=p1099 sig_type=std_logic lab=g32_29n}
N 1100 7110 1100 7110 {lab=w32_29}
C {devices/lab_pin.sym} 1100 7110 0 0 {name=p1100 sig_type=std_logic lab=w32_29}
N 1100 7080 1100 7080 {lab=vss}
C {devices/lab_pin.sym} 1100 7080 0 0 {name=p1101 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7280 0 0 {name=xa32_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7260 140 7260 {lab=b30}
C {devices/lab_pin.sym} 140 7260 0 0 {name=p1102 sig_type=std_logic lab=b30}
N 140 7300 140 7300 {lab=ref_32}
C {devices/lab_pin.sym} 140 7300 0 0 {name=p1103 sig_type=std_logic lab=ref_32}
N 260 7280 260 7280 {lab=s32_30}
C {devices/lab_pin.sym} 260 7280 0 0 {name=p1104 sig_type=std_logic lab=s32_30}
C {sg13g2_buf_16.sym} 400 7280 0 0 {name=xb32_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7280 360 7280 {lab=s32_30}
C {devices/lab_pin.sym} 360 7280 0 0 {name=p1105 sig_type=std_logic lab=s32_30}
N 440 7280 440 7280 {lab=g32_30}
C {devices/lab_pin.sym} 440 7280 0 0 {name=p1106 sig_type=std_logic lab=g32_30}
C {sg13g2_inv_16.sym} 560 7280 0 0 {name=xi32_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 7280 520 7280 {lab=g32_30}
C {devices/lab_pin.sym} 520 7280 0 0 {name=p1107 sig_type=std_logic lab=g32_30}
N 600 7280 600 7280 {lab=g32_30n}
C {devices/lab_pin.sym} 600 7280 0 0 {name=p1108 sig_type=std_logic lab=g32_30n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 7280 0 0 {name=ms32_30
w=8u
l=8u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 7250 780 7250 {lab=n32_30}
C {devices/lab_pin.sym} 780 7250 0 0 {name=p1109 sig_type=std_logic lab=n32_30}
N 740 7280 740 7280 {lab=vg32}
C {devices/lab_pin.sym} 740 7280 1 0 {name=p1110 sig_type=std_logic lab=vg32}
N 780 7310 780 7310 {lab=vss}
C {devices/lab_pin.sym} 780 7310 0 0 {name=p1111 sig_type=std_logic lab=vss}
N 780 7280 780 7280 {lab=vss}
C {devices/lab_pin.sym} 780 7280 0 0 {name=p1112 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 7280 0 0 {name=mc32_30
w=8u
l=8u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 7250 940 7250 {lab=w32_30}
C {devices/lab_pin.sym} 940 7250 0 0 {name=p1113 sig_type=std_logic lab=w32_30}
N 900 7280 900 7280 {lab=vcas}
C {devices/lab_pin.sym} 900 7280 1 0 {name=p1114 sig_type=std_logic lab=vcas}
N 940 7310 940 7310 {lab=n32_30}
C {devices/lab_pin.sym} 940 7310 0 0 {name=p1115 sig_type=std_logic lab=n32_30}
N 940 7280 940 7280 {lab=vss}
C {devices/lab_pin.sym} 940 7280 0 0 {name=p1116 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7240 0 0 {name=mo32_30
w=8u
l=0.5u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7210 1100 7210 {lab=out}
C {devices/lab_pin.sym} 1100 7210 0 0 {name=p1117 sig_type=std_logic lab=out}
N 1060 7240 1060 7240 {lab=g32_30}
C {devices/lab_pin.sym} 1060 7240 1 0 {name=p1118 sig_type=std_logic lab=g32_30}
N 1100 7270 1100 7270 {lab=w32_30}
C {devices/lab_pin.sym} 1100 7270 0 0 {name=p1119 sig_type=std_logic lab=w32_30}
N 1100 7240 1100 7240 {lab=vss}
C {devices/lab_pin.sym} 1100 7240 0 0 {name=p1120 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7320 0 0 {name=md32_30
w=8u
l=0.5u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7290 1100 7290 {lab=dump}
C {devices/lab_pin.sym} 1100 7290 0 0 {name=p1121 sig_type=std_logic lab=dump}
N 1060 7320 1060 7320 {lab=g32_30n}
C {devices/lab_pin.sym} 1060 7320 1 0 {name=p1122 sig_type=std_logic lab=g32_30n}
N 1100 7350 1100 7350 {lab=w32_30}
C {devices/lab_pin.sym} 1100 7350 0 0 {name=p1123 sig_type=std_logic lab=w32_30}
N 1100 7320 1100 7320 {lab=vss}
C {devices/lab_pin.sym} 1100 7320 0 0 {name=p1124 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7520 0 0 {name=xa32_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7500 140 7500 {lab=b31}
C {devices/lab_pin.sym} 140 7500 0 0 {name=p1125 sig_type=std_logic lab=b31}
N 140 7540 140 7540 {lab=ref_32}
C {devices/lab_pin.sym} 140 7540 0 0 {name=p1126 sig_type=std_logic lab=ref_32}
N 260 7520 260 7520 {lab=s32_31}
C {devices/lab_pin.sym} 260 7520 0 0 {name=p1127 sig_type=std_logic lab=s32_31}
C {sg13g2_buf_16.sym} 400 7520 0 0 {name=xb32_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7520 360 7520 {lab=s32_31}
C {devices/lab_pin.sym} 360 7520 0 0 {name=p1128 sig_type=std_logic lab=s32_31}
N 440 7520 440 7520 {lab=g32_31}
C {devices/lab_pin.sym} 440 7520 0 0 {name=p1129 sig_type=std_logic lab=g32_31}
C {sg13g2_inv_16.sym} 560 7520 0 0 {name=xi32_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 7520 520 7520 {lab=g32_31}
C {devices/lab_pin.sym} 520 7520 0 0 {name=p1130 sig_type=std_logic lab=g32_31}
N 600 7520 600 7520 {lab=g32_31n}
C {devices/lab_pin.sym} 600 7520 0 0 {name=p1131 sig_type=std_logic lab=g32_31n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 7520 0 0 {name=ms32_31
w=8u
l=8u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 7490 780 7490 {lab=n32_31}
C {devices/lab_pin.sym} 780 7490 0 0 {name=p1132 sig_type=std_logic lab=n32_31}
N 740 7520 740 7520 {lab=vg32}
C {devices/lab_pin.sym} 740 7520 1 0 {name=p1133 sig_type=std_logic lab=vg32}
N 780 7550 780 7550 {lab=vss}
C {devices/lab_pin.sym} 780 7550 0 0 {name=p1134 sig_type=std_logic lab=vss}
N 780 7520 780 7520 {lab=vss}
C {devices/lab_pin.sym} 780 7520 0 0 {name=p1135 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 7520 0 0 {name=mc32_31
w=8u
l=8u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 7490 940 7490 {lab=w32_31}
C {devices/lab_pin.sym} 940 7490 0 0 {name=p1136 sig_type=std_logic lab=w32_31}
N 900 7520 900 7520 {lab=vcas}
C {devices/lab_pin.sym} 900 7520 1 0 {name=p1137 sig_type=std_logic lab=vcas}
N 940 7550 940 7550 {lab=n32_31}
C {devices/lab_pin.sym} 940 7550 0 0 {name=p1138 sig_type=std_logic lab=n32_31}
N 940 7520 940 7520 {lab=vss}
C {devices/lab_pin.sym} 940 7520 0 0 {name=p1139 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7480 0 0 {name=mo32_31
w=8u
l=0.5u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7450 1100 7450 {lab=out}
C {devices/lab_pin.sym} 1100 7450 0 0 {name=p1140 sig_type=std_logic lab=out}
N 1060 7480 1060 7480 {lab=g32_31}
C {devices/lab_pin.sym} 1060 7480 1 0 {name=p1141 sig_type=std_logic lab=g32_31}
N 1100 7510 1100 7510 {lab=w32_31}
C {devices/lab_pin.sym} 1100 7510 0 0 {name=p1142 sig_type=std_logic lab=w32_31}
N 1100 7480 1100 7480 {lab=vss}
C {devices/lab_pin.sym} 1100 7480 0 0 {name=p1143 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7560 0 0 {name=md32_31
w=8u
l=0.5u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7530 1100 7530 {lab=dump}
C {devices/lab_pin.sym} 1100 7530 0 0 {name=p1144 sig_type=std_logic lab=dump}
N 1060 7560 1060 7560 {lab=g32_31n}
C {devices/lab_pin.sym} 1060 7560 1 0 {name=p1145 sig_type=std_logic lab=g32_31n}
N 1100 7590 1100 7590 {lab=w32_31}
C {devices/lab_pin.sym} 1100 7590 0 0 {name=p1146 sig_type=std_logic lab=w32_31}
N 1100 7560 1100 7560 {lab=vss}
C {devices/lab_pin.sym} 1100 7560 0 0 {name=p1147 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 7760 0 0 {name=xa32_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7740 140 7740 {lab=b32}
C {devices/lab_pin.sym} 140 7740 0 0 {name=p1148 sig_type=std_logic lab=b32}
N 140 7780 140 7780 {lab=ref_32}
C {devices/lab_pin.sym} 140 7780 0 0 {name=p1149 sig_type=std_logic lab=ref_32}
N 260 7760 260 7760 {lab=s32_32}
C {devices/lab_pin.sym} 260 7760 0 0 {name=p1150 sig_type=std_logic lab=s32_32}
C {sg13g2_buf_16.sym} 400 7760 0 0 {name=xb32_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 7760 360 7760 {lab=s32_32}
C {devices/lab_pin.sym} 360 7760 0 0 {name=p1151 sig_type=std_logic lab=s32_32}
N 440 7760 440 7760 {lab=g32_32}
C {devices/lab_pin.sym} 440 7760 0 0 {name=p1152 sig_type=std_logic lab=g32_32}
C {sg13g2_inv_16.sym} 560 7760 0 0 {name=xi32_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 7760 520 7760 {lab=g32_32}
C {devices/lab_pin.sym} 520 7760 0 0 {name=p1153 sig_type=std_logic lab=g32_32}
N 600 7760 600 7760 {lab=g32_32n}
C {devices/lab_pin.sym} 600 7760 0 0 {name=p1154 sig_type=std_logic lab=g32_32n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 7760 0 0 {name=ms32_32
w=8u
l=8u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 7730 780 7730 {lab=n32_32}
C {devices/lab_pin.sym} 780 7730 0 0 {name=p1155 sig_type=std_logic lab=n32_32}
N 740 7760 740 7760 {lab=vg32}
C {devices/lab_pin.sym} 740 7760 1 0 {name=p1156 sig_type=std_logic lab=vg32}
N 780 7790 780 7790 {lab=vss}
C {devices/lab_pin.sym} 780 7790 0 0 {name=p1157 sig_type=std_logic lab=vss}
N 780 7760 780 7760 {lab=vss}
C {devices/lab_pin.sym} 780 7760 0 0 {name=p1158 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 7760 0 0 {name=mc32_32
w=8u
l=8u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 7730 940 7730 {lab=w32_32}
C {devices/lab_pin.sym} 940 7730 0 0 {name=p1159 sig_type=std_logic lab=w32_32}
N 900 7760 900 7760 {lab=vcas}
C {devices/lab_pin.sym} 900 7760 1 0 {name=p1160 sig_type=std_logic lab=vcas}
N 940 7790 940 7790 {lab=n32_32}
C {devices/lab_pin.sym} 940 7790 0 0 {name=p1161 sig_type=std_logic lab=n32_32}
N 940 7760 940 7760 {lab=vss}
C {devices/lab_pin.sym} 940 7760 0 0 {name=p1162 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7720 0 0 {name=mo32_32
w=8u
l=0.5u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7690 1100 7690 {lab=out}
C {devices/lab_pin.sym} 1100 7690 0 0 {name=p1163 sig_type=std_logic lab=out}
N 1060 7720 1060 7720 {lab=g32_32}
C {devices/lab_pin.sym} 1060 7720 1 0 {name=p1164 sig_type=std_logic lab=g32_32}
N 1100 7750 1100 7750 {lab=w32_32}
C {devices/lab_pin.sym} 1100 7750 0 0 {name=p1165 sig_type=std_logic lab=w32_32}
N 1100 7720 1100 7720 {lab=vss}
C {devices/lab_pin.sym} 1100 7720 0 0 {name=p1166 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7800 0 0 {name=md32_32
w=8u
l=0.5u
ng=1
m=254
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7770 1100 7770 {lab=dump}
C {devices/lab_pin.sym} 1100 7770 0 0 {name=p1167 sig_type=std_logic lab=dump}
N 1060 7800 1060 7800 {lab=g32_32n}
C {devices/lab_pin.sym} 1060 7800 1 0 {name=p1168 sig_type=std_logic lab=g32_32n}
N 1100 7830 1100 7830 {lab=w32_32}
C {devices/lab_pin.sym} 1100 7830 0 0 {name=p1169 sig_type=std_logic lab=w32_32}
N 1100 7800 1100 7800 {lab=vss}
C {devices/lab_pin.sym} 1100 7800 0 0 {name=p1170 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 8000 0 0 {name=xa32_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 7980 140 7980 {lab=b33}
C {devices/lab_pin.sym} 140 7980 0 0 {name=p1171 sig_type=std_logic lab=b33}
N 140 8020 140 8020 {lab=ref_32}
C {devices/lab_pin.sym} 140 8020 0 0 {name=p1172 sig_type=std_logic lab=ref_32}
N 260 8000 260 8000 {lab=s32_33}
C {devices/lab_pin.sym} 260 8000 0 0 {name=p1173 sig_type=std_logic lab=s32_33}
C {sg13g2_buf_16.sym} 400 8000 0 0 {name=xb32_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 8000 360 8000 {lab=s32_33}
C {devices/lab_pin.sym} 360 8000 0 0 {name=p1174 sig_type=std_logic lab=s32_33}
N 440 8000 440 8000 {lab=g32_33}
C {devices/lab_pin.sym} 440 8000 0 0 {name=p1175 sig_type=std_logic lab=g32_33}
C {sg13g2_inv_16.sym} 560 8000 0 0 {name=xi32_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 8000 520 8000 {lab=g32_33}
C {devices/lab_pin.sym} 520 8000 0 0 {name=p1176 sig_type=std_logic lab=g32_33}
N 600 8000 600 8000 {lab=g32_33n}
C {devices/lab_pin.sym} 600 8000 0 0 {name=p1177 sig_type=std_logic lab=g32_33n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 8000 0 0 {name=ms32_33
w=8u
l=8u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 7970 780 7970 {lab=n32_33}
C {devices/lab_pin.sym} 780 7970 0 0 {name=p1178 sig_type=std_logic lab=n32_33}
N 740 8000 740 8000 {lab=vg32}
C {devices/lab_pin.sym} 740 8000 1 0 {name=p1179 sig_type=std_logic lab=vg32}
N 780 8030 780 8030 {lab=vss}
C {devices/lab_pin.sym} 780 8030 0 0 {name=p1180 sig_type=std_logic lab=vss}
N 780 8000 780 8000 {lab=vss}
C {devices/lab_pin.sym} 780 8000 0 0 {name=p1181 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 8000 0 0 {name=mc32_33
w=8u
l=8u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 7970 940 7970 {lab=w32_33}
C {devices/lab_pin.sym} 940 7970 0 0 {name=p1182 sig_type=std_logic lab=w32_33}
N 900 8000 900 8000 {lab=vcas}
C {devices/lab_pin.sym} 900 8000 1 0 {name=p1183 sig_type=std_logic lab=vcas}
N 940 8030 940 8030 {lab=n32_33}
C {devices/lab_pin.sym} 940 8030 0 0 {name=p1184 sig_type=std_logic lab=n32_33}
N 940 8000 940 8000 {lab=vss}
C {devices/lab_pin.sym} 940 8000 0 0 {name=p1185 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 7960 0 0 {name=mo32_33
w=8u
l=0.5u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 7930 1100 7930 {lab=out}
C {devices/lab_pin.sym} 1100 7930 0 0 {name=p1186 sig_type=std_logic lab=out}
N 1060 7960 1060 7960 {lab=g32_33}
C {devices/lab_pin.sym} 1060 7960 1 0 {name=p1187 sig_type=std_logic lab=g32_33}
N 1100 7990 1100 7990 {lab=w32_33}
C {devices/lab_pin.sym} 1100 7990 0 0 {name=p1188 sig_type=std_logic lab=w32_33}
N 1100 7960 1100 7960 {lab=vss}
C {devices/lab_pin.sym} 1100 7960 0 0 {name=p1189 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8040 0 0 {name=md32_33
w=8u
l=0.5u
ng=1
m=248
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8010 1100 8010 {lab=dump}
C {devices/lab_pin.sym} 1100 8010 0 0 {name=p1190 sig_type=std_logic lab=dump}
N 1060 8040 1060 8040 {lab=g32_33n}
C {devices/lab_pin.sym} 1060 8040 1 0 {name=p1191 sig_type=std_logic lab=g32_33n}
N 1100 8070 1100 8070 {lab=w32_33}
C {devices/lab_pin.sym} 1100 8070 0 0 {name=p1192 sig_type=std_logic lab=w32_33}
N 1100 8040 1100 8040 {lab=vss}
C {devices/lab_pin.sym} 1100 8040 0 0 {name=p1193 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 8240 0 0 {name=xa32_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 8220 140 8220 {lab=b34}
C {devices/lab_pin.sym} 140 8220 0 0 {name=p1194 sig_type=std_logic lab=b34}
N 140 8260 140 8260 {lab=ref_32}
C {devices/lab_pin.sym} 140 8260 0 0 {name=p1195 sig_type=std_logic lab=ref_32}
N 260 8240 260 8240 {lab=s32_34}
C {devices/lab_pin.sym} 260 8240 0 0 {name=p1196 sig_type=std_logic lab=s32_34}
C {sg13g2_buf_16.sym} 400 8240 0 0 {name=xb32_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 8240 360 8240 {lab=s32_34}
C {devices/lab_pin.sym} 360 8240 0 0 {name=p1197 sig_type=std_logic lab=s32_34}
N 440 8240 440 8240 {lab=g32_34}
C {devices/lab_pin.sym} 440 8240 0 0 {name=p1198 sig_type=std_logic lab=g32_34}
C {sg13g2_inv_16.sym} 560 8240 0 0 {name=xi32_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 8240 520 8240 {lab=g32_34}
C {devices/lab_pin.sym} 520 8240 0 0 {name=p1199 sig_type=std_logic lab=g32_34}
N 600 8240 600 8240 {lab=g32_34n}
C {devices/lab_pin.sym} 600 8240 0 0 {name=p1200 sig_type=std_logic lab=g32_34n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 8240 0 0 {name=ms32_34
w=8u
l=8u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 8210 780 8210 {lab=n32_34}
C {devices/lab_pin.sym} 780 8210 0 0 {name=p1201 sig_type=std_logic lab=n32_34}
N 740 8240 740 8240 {lab=vg32}
C {devices/lab_pin.sym} 740 8240 1 0 {name=p1202 sig_type=std_logic lab=vg32}
N 780 8270 780 8270 {lab=vss}
C {devices/lab_pin.sym} 780 8270 0 0 {name=p1203 sig_type=std_logic lab=vss}
N 780 8240 780 8240 {lab=vss}
C {devices/lab_pin.sym} 780 8240 0 0 {name=p1204 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 8240 0 0 {name=mc32_34
w=8u
l=8u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 8210 940 8210 {lab=w32_34}
C {devices/lab_pin.sym} 940 8210 0 0 {name=p1205 sig_type=std_logic lab=w32_34}
N 900 8240 900 8240 {lab=vcas}
C {devices/lab_pin.sym} 900 8240 1 0 {name=p1206 sig_type=std_logic lab=vcas}
N 940 8270 940 8270 {lab=n32_34}
C {devices/lab_pin.sym} 940 8270 0 0 {name=p1207 sig_type=std_logic lab=n32_34}
N 940 8240 940 8240 {lab=vss}
C {devices/lab_pin.sym} 940 8240 0 0 {name=p1208 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8200 0 0 {name=mo32_34
w=8u
l=0.5u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8170 1100 8170 {lab=out}
C {devices/lab_pin.sym} 1100 8170 0 0 {name=p1209 sig_type=std_logic lab=out}
N 1060 8200 1060 8200 {lab=g32_34}
C {devices/lab_pin.sym} 1060 8200 1 0 {name=p1210 sig_type=std_logic lab=g32_34}
N 1100 8230 1100 8230 {lab=w32_34}
C {devices/lab_pin.sym} 1100 8230 0 0 {name=p1211 sig_type=std_logic lab=w32_34}
N 1100 8200 1100 8200 {lab=vss}
C {devices/lab_pin.sym} 1100 8200 0 0 {name=p1212 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8280 0 0 {name=md32_34
w=8u
l=0.5u
ng=1
m=239
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8250 1100 8250 {lab=dump}
C {devices/lab_pin.sym} 1100 8250 0 0 {name=p1213 sig_type=std_logic lab=dump}
N 1060 8280 1060 8280 {lab=g32_34n}
C {devices/lab_pin.sym} 1060 8280 1 0 {name=p1214 sig_type=std_logic lab=g32_34n}
N 1100 8310 1100 8310 {lab=w32_34}
C {devices/lab_pin.sym} 1100 8310 0 0 {name=p1215 sig_type=std_logic lab=w32_34}
N 1100 8280 1100 8280 {lab=vss}
C {devices/lab_pin.sym} 1100 8280 0 0 {name=p1216 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 8480 0 0 {name=xa32_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 8460 140 8460 {lab=b35}
C {devices/lab_pin.sym} 140 8460 0 0 {name=p1217 sig_type=std_logic lab=b35}
N 140 8500 140 8500 {lab=ref_32}
C {devices/lab_pin.sym} 140 8500 0 0 {name=p1218 sig_type=std_logic lab=ref_32}
N 260 8480 260 8480 {lab=s32_35}
C {devices/lab_pin.sym} 260 8480 0 0 {name=p1219 sig_type=std_logic lab=s32_35}
C {sg13g2_buf_16.sym} 400 8480 0 0 {name=xb32_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 8480 360 8480 {lab=s32_35}
C {devices/lab_pin.sym} 360 8480 0 0 {name=p1220 sig_type=std_logic lab=s32_35}
N 440 8480 440 8480 {lab=g32_35}
C {devices/lab_pin.sym} 440 8480 0 0 {name=p1221 sig_type=std_logic lab=g32_35}
C {sg13g2_inv_16.sym} 560 8480 0 0 {name=xi32_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 8480 520 8480 {lab=g32_35}
C {devices/lab_pin.sym} 520 8480 0 0 {name=p1222 sig_type=std_logic lab=g32_35}
N 600 8480 600 8480 {lab=g32_35n}
C {devices/lab_pin.sym} 600 8480 0 0 {name=p1223 sig_type=std_logic lab=g32_35n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 8480 0 0 {name=ms32_35
w=8u
l=8u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 8450 780 8450 {lab=n32_35}
C {devices/lab_pin.sym} 780 8450 0 0 {name=p1224 sig_type=std_logic lab=n32_35}
N 740 8480 740 8480 {lab=vg32}
C {devices/lab_pin.sym} 740 8480 1 0 {name=p1225 sig_type=std_logic lab=vg32}
N 780 8510 780 8510 {lab=vss}
C {devices/lab_pin.sym} 780 8510 0 0 {name=p1226 sig_type=std_logic lab=vss}
N 780 8480 780 8480 {lab=vss}
C {devices/lab_pin.sym} 780 8480 0 0 {name=p1227 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 8480 0 0 {name=mc32_35
w=8u
l=8u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 8450 940 8450 {lab=w32_35}
C {devices/lab_pin.sym} 940 8450 0 0 {name=p1228 sig_type=std_logic lab=w32_35}
N 900 8480 900 8480 {lab=vcas}
C {devices/lab_pin.sym} 900 8480 1 0 {name=p1229 sig_type=std_logic lab=vcas}
N 940 8510 940 8510 {lab=n32_35}
C {devices/lab_pin.sym} 940 8510 0 0 {name=p1230 sig_type=std_logic lab=n32_35}
N 940 8480 940 8480 {lab=vss}
C {devices/lab_pin.sym} 940 8480 0 0 {name=p1231 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8440 0 0 {name=mo32_35
w=8u
l=0.5u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8410 1100 8410 {lab=out}
C {devices/lab_pin.sym} 1100 8410 0 0 {name=p1232 sig_type=std_logic lab=out}
N 1060 8440 1060 8440 {lab=g32_35}
C {devices/lab_pin.sym} 1060 8440 1 0 {name=p1233 sig_type=std_logic lab=g32_35}
N 1100 8470 1100 8470 {lab=w32_35}
C {devices/lab_pin.sym} 1100 8470 0 0 {name=p1234 sig_type=std_logic lab=w32_35}
N 1100 8440 1100 8440 {lab=vss}
C {devices/lab_pin.sym} 1100 8440 0 0 {name=p1235 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8520 0 0 {name=md32_35
w=8u
l=0.5u
ng=1
m=227
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8490 1100 8490 {lab=dump}
C {devices/lab_pin.sym} 1100 8490 0 0 {name=p1236 sig_type=std_logic lab=dump}
N 1060 8520 1060 8520 {lab=g32_35n}
C {devices/lab_pin.sym} 1060 8520 1 0 {name=p1237 sig_type=std_logic lab=g32_35n}
N 1100 8550 1100 8550 {lab=w32_35}
C {devices/lab_pin.sym} 1100 8550 0 0 {name=p1238 sig_type=std_logic lab=w32_35}
N 1100 8520 1100 8520 {lab=vss}
C {devices/lab_pin.sym} 1100 8520 0 0 {name=p1239 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 8720 0 0 {name=xa32_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 8700 140 8700 {lab=b36}
C {devices/lab_pin.sym} 140 8700 0 0 {name=p1240 sig_type=std_logic lab=b36}
N 140 8740 140 8740 {lab=ref_32}
C {devices/lab_pin.sym} 140 8740 0 0 {name=p1241 sig_type=std_logic lab=ref_32}
N 260 8720 260 8720 {lab=s32_36}
C {devices/lab_pin.sym} 260 8720 0 0 {name=p1242 sig_type=std_logic lab=s32_36}
C {sg13g2_buf_16.sym} 400 8720 0 0 {name=xb32_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 8720 360 8720 {lab=s32_36}
C {devices/lab_pin.sym} 360 8720 0 0 {name=p1243 sig_type=std_logic lab=s32_36}
N 440 8720 440 8720 {lab=g32_36}
C {devices/lab_pin.sym} 440 8720 0 0 {name=p1244 sig_type=std_logic lab=g32_36}
C {sg13g2_inv_16.sym} 560 8720 0 0 {name=xi32_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 8720 520 8720 {lab=g32_36}
C {devices/lab_pin.sym} 520 8720 0 0 {name=p1245 sig_type=std_logic lab=g32_36}
N 600 8720 600 8720 {lab=g32_36n}
C {devices/lab_pin.sym} 600 8720 0 0 {name=p1246 sig_type=std_logic lab=g32_36n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 8720 0 0 {name=ms32_36
w=8u
l=8u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 8690 780 8690 {lab=n32_36}
C {devices/lab_pin.sym} 780 8690 0 0 {name=p1247 sig_type=std_logic lab=n32_36}
N 740 8720 740 8720 {lab=vg32}
C {devices/lab_pin.sym} 740 8720 1 0 {name=p1248 sig_type=std_logic lab=vg32}
N 780 8750 780 8750 {lab=vss}
C {devices/lab_pin.sym} 780 8750 0 0 {name=p1249 sig_type=std_logic lab=vss}
N 780 8720 780 8720 {lab=vss}
C {devices/lab_pin.sym} 780 8720 0 0 {name=p1250 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 8720 0 0 {name=mc32_36
w=8u
l=8u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 8690 940 8690 {lab=w32_36}
C {devices/lab_pin.sym} 940 8690 0 0 {name=p1251 sig_type=std_logic lab=w32_36}
N 900 8720 900 8720 {lab=vcas}
C {devices/lab_pin.sym} 900 8720 1 0 {name=p1252 sig_type=std_logic lab=vcas}
N 940 8750 940 8750 {lab=n32_36}
C {devices/lab_pin.sym} 940 8750 0 0 {name=p1253 sig_type=std_logic lab=n32_36}
N 940 8720 940 8720 {lab=vss}
C {devices/lab_pin.sym} 940 8720 0 0 {name=p1254 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8680 0 0 {name=mo32_36
w=8u
l=0.5u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8650 1100 8650 {lab=out}
C {devices/lab_pin.sym} 1100 8650 0 0 {name=p1255 sig_type=std_logic lab=out}
N 1060 8680 1060 8680 {lab=g32_36}
C {devices/lab_pin.sym} 1060 8680 1 0 {name=p1256 sig_type=std_logic lab=g32_36}
N 1100 8710 1100 8710 {lab=w32_36}
C {devices/lab_pin.sym} 1100 8710 0 0 {name=p1257 sig_type=std_logic lab=w32_36}
N 1100 8680 1100 8680 {lab=vss}
C {devices/lab_pin.sym} 1100 8680 0 0 {name=p1258 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8760 0 0 {name=md32_36
w=8u
l=0.5u
ng=1
m=211
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8730 1100 8730 {lab=dump}
C {devices/lab_pin.sym} 1100 8730 0 0 {name=p1259 sig_type=std_logic lab=dump}
N 1060 8760 1060 8760 {lab=g32_36n}
C {devices/lab_pin.sym} 1060 8760 1 0 {name=p1260 sig_type=std_logic lab=g32_36n}
N 1100 8790 1100 8790 {lab=w32_36}
C {devices/lab_pin.sym} 1100 8790 0 0 {name=p1261 sig_type=std_logic lab=w32_36}
N 1100 8760 1100 8760 {lab=vss}
C {devices/lab_pin.sym} 1100 8760 0 0 {name=p1262 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 8960 0 0 {name=xa32_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 8940 140 8940 {lab=b37}
C {devices/lab_pin.sym} 140 8940 0 0 {name=p1263 sig_type=std_logic lab=b37}
N 140 8980 140 8980 {lab=ref_32}
C {devices/lab_pin.sym} 140 8980 0 0 {name=p1264 sig_type=std_logic lab=ref_32}
N 260 8960 260 8960 {lab=s32_37}
C {devices/lab_pin.sym} 260 8960 0 0 {name=p1265 sig_type=std_logic lab=s32_37}
C {sg13g2_buf_16.sym} 400 8960 0 0 {name=xb32_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 8960 360 8960 {lab=s32_37}
C {devices/lab_pin.sym} 360 8960 0 0 {name=p1266 sig_type=std_logic lab=s32_37}
N 440 8960 440 8960 {lab=g32_37}
C {devices/lab_pin.sym} 440 8960 0 0 {name=p1267 sig_type=std_logic lab=g32_37}
C {sg13g2_inv_16.sym} 560 8960 0 0 {name=xi32_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 8960 520 8960 {lab=g32_37}
C {devices/lab_pin.sym} 520 8960 0 0 {name=p1268 sig_type=std_logic lab=g32_37}
N 600 8960 600 8960 {lab=g32_37n}
C {devices/lab_pin.sym} 600 8960 0 0 {name=p1269 sig_type=std_logic lab=g32_37n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 8960 0 0 {name=ms32_37
w=8u
l=8u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 8930 780 8930 {lab=n32_37}
C {devices/lab_pin.sym} 780 8930 0 0 {name=p1270 sig_type=std_logic lab=n32_37}
N 740 8960 740 8960 {lab=vg32}
C {devices/lab_pin.sym} 740 8960 1 0 {name=p1271 sig_type=std_logic lab=vg32}
N 780 8990 780 8990 {lab=vss}
C {devices/lab_pin.sym} 780 8990 0 0 {name=p1272 sig_type=std_logic lab=vss}
N 780 8960 780 8960 {lab=vss}
C {devices/lab_pin.sym} 780 8960 0 0 {name=p1273 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 8960 0 0 {name=mc32_37
w=8u
l=8u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 8930 940 8930 {lab=w32_37}
C {devices/lab_pin.sym} 940 8930 0 0 {name=p1274 sig_type=std_logic lab=w32_37}
N 900 8960 900 8960 {lab=vcas}
C {devices/lab_pin.sym} 900 8960 1 0 {name=p1275 sig_type=std_logic lab=vcas}
N 940 8990 940 8990 {lab=n32_37}
C {devices/lab_pin.sym} 940 8990 0 0 {name=p1276 sig_type=std_logic lab=n32_37}
N 940 8960 940 8960 {lab=vss}
C {devices/lab_pin.sym} 940 8960 0 0 {name=p1277 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 8920 0 0 {name=mo32_37
w=8u
l=0.5u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8890 1100 8890 {lab=out}
C {devices/lab_pin.sym} 1100 8890 0 0 {name=p1278 sig_type=std_logic lab=out}
N 1060 8920 1060 8920 {lab=g32_37}
C {devices/lab_pin.sym} 1060 8920 1 0 {name=p1279 sig_type=std_logic lab=g32_37}
N 1100 8950 1100 8950 {lab=w32_37}
C {devices/lab_pin.sym} 1100 8950 0 0 {name=p1280 sig_type=std_logic lab=w32_37}
N 1100 8920 1100 8920 {lab=vss}
C {devices/lab_pin.sym} 1100 8920 0 0 {name=p1281 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9000 0 0 {name=md32_37
w=8u
l=0.5u
ng=1
m=194
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 8970 1100 8970 {lab=dump}
C {devices/lab_pin.sym} 1100 8970 0 0 {name=p1282 sig_type=std_logic lab=dump}
N 1060 9000 1060 9000 {lab=g32_37n}
C {devices/lab_pin.sym} 1060 9000 1 0 {name=p1283 sig_type=std_logic lab=g32_37n}
N 1100 9030 1100 9030 {lab=w32_37}
C {devices/lab_pin.sym} 1100 9030 0 0 {name=p1284 sig_type=std_logic lab=w32_37}
N 1100 9000 1100 9000 {lab=vss}
C {devices/lab_pin.sym} 1100 9000 0 0 {name=p1285 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 9200 0 0 {name=xa32_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 9180 140 9180 {lab=b38}
C {devices/lab_pin.sym} 140 9180 0 0 {name=p1286 sig_type=std_logic lab=b38}
N 140 9220 140 9220 {lab=ref_32}
C {devices/lab_pin.sym} 140 9220 0 0 {name=p1287 sig_type=std_logic lab=ref_32}
N 260 9200 260 9200 {lab=s32_38}
C {devices/lab_pin.sym} 260 9200 0 0 {name=p1288 sig_type=std_logic lab=s32_38}
C {sg13g2_buf_16.sym} 400 9200 0 0 {name=xb32_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 9200 360 9200 {lab=s32_38}
C {devices/lab_pin.sym} 360 9200 0 0 {name=p1289 sig_type=std_logic lab=s32_38}
N 440 9200 440 9200 {lab=g32_38}
C {devices/lab_pin.sym} 440 9200 0 0 {name=p1290 sig_type=std_logic lab=g32_38}
C {sg13g2_inv_16.sym} 560 9200 0 0 {name=xi32_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 9200 520 9200 {lab=g32_38}
C {devices/lab_pin.sym} 520 9200 0 0 {name=p1291 sig_type=std_logic lab=g32_38}
N 600 9200 600 9200 {lab=g32_38n}
C {devices/lab_pin.sym} 600 9200 0 0 {name=p1292 sig_type=std_logic lab=g32_38n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 9200 0 0 {name=ms32_38
w=8u
l=8u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 9170 780 9170 {lab=n32_38}
C {devices/lab_pin.sym} 780 9170 0 0 {name=p1293 sig_type=std_logic lab=n32_38}
N 740 9200 740 9200 {lab=vg32}
C {devices/lab_pin.sym} 740 9200 1 0 {name=p1294 sig_type=std_logic lab=vg32}
N 780 9230 780 9230 {lab=vss}
C {devices/lab_pin.sym} 780 9230 0 0 {name=p1295 sig_type=std_logic lab=vss}
N 780 9200 780 9200 {lab=vss}
C {devices/lab_pin.sym} 780 9200 0 0 {name=p1296 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 9200 0 0 {name=mc32_38
w=8u
l=8u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 9170 940 9170 {lab=w32_38}
C {devices/lab_pin.sym} 940 9170 0 0 {name=p1297 sig_type=std_logic lab=w32_38}
N 900 9200 900 9200 {lab=vcas}
C {devices/lab_pin.sym} 900 9200 1 0 {name=p1298 sig_type=std_logic lab=vcas}
N 940 9230 940 9230 {lab=n32_38}
C {devices/lab_pin.sym} 940 9230 0 0 {name=p1299 sig_type=std_logic lab=n32_38}
N 940 9200 940 9200 {lab=vss}
C {devices/lab_pin.sym} 940 9200 0 0 {name=p1300 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9160 0 0 {name=mo32_38
w=8u
l=0.5u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9130 1100 9130 {lab=out}
C {devices/lab_pin.sym} 1100 9130 0 0 {name=p1301 sig_type=std_logic lab=out}
N 1060 9160 1060 9160 {lab=g32_38}
C {devices/lab_pin.sym} 1060 9160 1 0 {name=p1302 sig_type=std_logic lab=g32_38}
N 1100 9190 1100 9190 {lab=w32_38}
C {devices/lab_pin.sym} 1100 9190 0 0 {name=p1303 sig_type=std_logic lab=w32_38}
N 1100 9160 1100 9160 {lab=vss}
C {devices/lab_pin.sym} 1100 9160 0 0 {name=p1304 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9240 0 0 {name=md32_38
w=8u
l=0.5u
ng=1
m=175
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9210 1100 9210 {lab=dump}
C {devices/lab_pin.sym} 1100 9210 0 0 {name=p1305 sig_type=std_logic lab=dump}
N 1060 9240 1060 9240 {lab=g32_38n}
C {devices/lab_pin.sym} 1060 9240 1 0 {name=p1306 sig_type=std_logic lab=g32_38n}
N 1100 9270 1100 9270 {lab=w32_38}
C {devices/lab_pin.sym} 1100 9270 0 0 {name=p1307 sig_type=std_logic lab=w32_38}
N 1100 9240 1100 9240 {lab=vss}
C {devices/lab_pin.sym} 1100 9240 0 0 {name=p1308 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 9440 0 0 {name=xa32_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 9420 140 9420 {lab=b39}
C {devices/lab_pin.sym} 140 9420 0 0 {name=p1309 sig_type=std_logic lab=b39}
N 140 9460 140 9460 {lab=ref_32}
C {devices/lab_pin.sym} 140 9460 0 0 {name=p1310 sig_type=std_logic lab=ref_32}
N 260 9440 260 9440 {lab=s32_39}
C {devices/lab_pin.sym} 260 9440 0 0 {name=p1311 sig_type=std_logic lab=s32_39}
C {sg13g2_buf_16.sym} 400 9440 0 0 {name=xb32_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 9440 360 9440 {lab=s32_39}
C {devices/lab_pin.sym} 360 9440 0 0 {name=p1312 sig_type=std_logic lab=s32_39}
N 440 9440 440 9440 {lab=g32_39}
C {devices/lab_pin.sym} 440 9440 0 0 {name=p1313 sig_type=std_logic lab=g32_39}
C {sg13g2_inv_16.sym} 560 9440 0 0 {name=xi32_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 9440 520 9440 {lab=g32_39}
C {devices/lab_pin.sym} 520 9440 0 0 {name=p1314 sig_type=std_logic lab=g32_39}
N 600 9440 600 9440 {lab=g32_39n}
C {devices/lab_pin.sym} 600 9440 0 0 {name=p1315 sig_type=std_logic lab=g32_39n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 9440 0 0 {name=ms32_39
w=8u
l=8u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 9410 780 9410 {lab=n32_39}
C {devices/lab_pin.sym} 780 9410 0 0 {name=p1316 sig_type=std_logic lab=n32_39}
N 740 9440 740 9440 {lab=vg32}
C {devices/lab_pin.sym} 740 9440 1 0 {name=p1317 sig_type=std_logic lab=vg32}
N 780 9470 780 9470 {lab=vss}
C {devices/lab_pin.sym} 780 9470 0 0 {name=p1318 sig_type=std_logic lab=vss}
N 780 9440 780 9440 {lab=vss}
C {devices/lab_pin.sym} 780 9440 0 0 {name=p1319 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 9440 0 0 {name=mc32_39
w=8u
l=8u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 9410 940 9410 {lab=w32_39}
C {devices/lab_pin.sym} 940 9410 0 0 {name=p1320 sig_type=std_logic lab=w32_39}
N 900 9440 900 9440 {lab=vcas}
C {devices/lab_pin.sym} 900 9440 1 0 {name=p1321 sig_type=std_logic lab=vcas}
N 940 9470 940 9470 {lab=n32_39}
C {devices/lab_pin.sym} 940 9470 0 0 {name=p1322 sig_type=std_logic lab=n32_39}
N 940 9440 940 9440 {lab=vss}
C {devices/lab_pin.sym} 940 9440 0 0 {name=p1323 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9400 0 0 {name=mo32_39
w=8u
l=0.5u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9370 1100 9370 {lab=out}
C {devices/lab_pin.sym} 1100 9370 0 0 {name=p1324 sig_type=std_logic lab=out}
N 1060 9400 1060 9400 {lab=g32_39}
C {devices/lab_pin.sym} 1060 9400 1 0 {name=p1325 sig_type=std_logic lab=g32_39}
N 1100 9430 1100 9430 {lab=w32_39}
C {devices/lab_pin.sym} 1100 9430 0 0 {name=p1326 sig_type=std_logic lab=w32_39}
N 1100 9400 1100 9400 {lab=vss}
C {devices/lab_pin.sym} 1100 9400 0 0 {name=p1327 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9480 0 0 {name=md32_39
w=8u
l=0.5u
ng=1
m=154
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9450 1100 9450 {lab=dump}
C {devices/lab_pin.sym} 1100 9450 0 0 {name=p1328 sig_type=std_logic lab=dump}
N 1060 9480 1060 9480 {lab=g32_39n}
C {devices/lab_pin.sym} 1060 9480 1 0 {name=p1329 sig_type=std_logic lab=g32_39n}
N 1100 9510 1100 9510 {lab=w32_39}
C {devices/lab_pin.sym} 1100 9510 0 0 {name=p1330 sig_type=std_logic lab=w32_39}
N 1100 9480 1100 9480 {lab=vss}
C {devices/lab_pin.sym} 1100 9480 0 0 {name=p1331 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 9680 0 0 {name=xa32_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 9660 140 9660 {lab=b40}
C {devices/lab_pin.sym} 140 9660 0 0 {name=p1332 sig_type=std_logic lab=b40}
N 140 9700 140 9700 {lab=ref_32}
C {devices/lab_pin.sym} 140 9700 0 0 {name=p1333 sig_type=std_logic lab=ref_32}
N 260 9680 260 9680 {lab=s32_40}
C {devices/lab_pin.sym} 260 9680 0 0 {name=p1334 sig_type=std_logic lab=s32_40}
C {sg13g2_buf_16.sym} 400 9680 0 0 {name=xb32_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 9680 360 9680 {lab=s32_40}
C {devices/lab_pin.sym} 360 9680 0 0 {name=p1335 sig_type=std_logic lab=s32_40}
N 440 9680 440 9680 {lab=g32_40}
C {devices/lab_pin.sym} 440 9680 0 0 {name=p1336 sig_type=std_logic lab=g32_40}
C {sg13g2_inv_16.sym} 560 9680 0 0 {name=xi32_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 9680 520 9680 {lab=g32_40}
C {devices/lab_pin.sym} 520 9680 0 0 {name=p1337 sig_type=std_logic lab=g32_40}
N 600 9680 600 9680 {lab=g32_40n}
C {devices/lab_pin.sym} 600 9680 0 0 {name=p1338 sig_type=std_logic lab=g32_40n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 9680 0 0 {name=ms32_40
w=8u
l=8u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 9650 780 9650 {lab=n32_40}
C {devices/lab_pin.sym} 780 9650 0 0 {name=p1339 sig_type=std_logic lab=n32_40}
N 740 9680 740 9680 {lab=vg32}
C {devices/lab_pin.sym} 740 9680 1 0 {name=p1340 sig_type=std_logic lab=vg32}
N 780 9710 780 9710 {lab=vss}
C {devices/lab_pin.sym} 780 9710 0 0 {name=p1341 sig_type=std_logic lab=vss}
N 780 9680 780 9680 {lab=vss}
C {devices/lab_pin.sym} 780 9680 0 0 {name=p1342 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 9680 0 0 {name=mc32_40
w=8u
l=8u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 9650 940 9650 {lab=w32_40}
C {devices/lab_pin.sym} 940 9650 0 0 {name=p1343 sig_type=std_logic lab=w32_40}
N 900 9680 900 9680 {lab=vcas}
C {devices/lab_pin.sym} 900 9680 1 0 {name=p1344 sig_type=std_logic lab=vcas}
N 940 9710 940 9710 {lab=n32_40}
C {devices/lab_pin.sym} 940 9710 0 0 {name=p1345 sig_type=std_logic lab=n32_40}
N 940 9680 940 9680 {lab=vss}
C {devices/lab_pin.sym} 940 9680 0 0 {name=p1346 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9640 0 0 {name=mo32_40
w=8u
l=0.5u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9610 1100 9610 {lab=out}
C {devices/lab_pin.sym} 1100 9610 0 0 {name=p1347 sig_type=std_logic lab=out}
N 1060 9640 1060 9640 {lab=g32_40}
C {devices/lab_pin.sym} 1060 9640 1 0 {name=p1348 sig_type=std_logic lab=g32_40}
N 1100 9670 1100 9670 {lab=w32_40}
C {devices/lab_pin.sym} 1100 9670 0 0 {name=p1349 sig_type=std_logic lab=w32_40}
N 1100 9640 1100 9640 {lab=vss}
C {devices/lab_pin.sym} 1100 9640 0 0 {name=p1350 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9720 0 0 {name=md32_40
w=8u
l=0.5u
ng=1
m=134
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9690 1100 9690 {lab=dump}
C {devices/lab_pin.sym} 1100 9690 0 0 {name=p1351 sig_type=std_logic lab=dump}
N 1060 9720 1060 9720 {lab=g32_40n}
C {devices/lab_pin.sym} 1060 9720 1 0 {name=p1352 sig_type=std_logic lab=g32_40n}
N 1100 9750 1100 9750 {lab=w32_40}
C {devices/lab_pin.sym} 1100 9750 0 0 {name=p1353 sig_type=std_logic lab=w32_40}
N 1100 9720 1100 9720 {lab=vss}
C {devices/lab_pin.sym} 1100 9720 0 0 {name=p1354 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 9920 0 0 {name=xa32_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 9900 140 9900 {lab=b41}
C {devices/lab_pin.sym} 140 9900 0 0 {name=p1355 sig_type=std_logic lab=b41}
N 140 9940 140 9940 {lab=ref_32}
C {devices/lab_pin.sym} 140 9940 0 0 {name=p1356 sig_type=std_logic lab=ref_32}
N 260 9920 260 9920 {lab=s32_41}
C {devices/lab_pin.sym} 260 9920 0 0 {name=p1357 sig_type=std_logic lab=s32_41}
C {sg13g2_buf_16.sym} 400 9920 0 0 {name=xb32_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 9920 360 9920 {lab=s32_41}
C {devices/lab_pin.sym} 360 9920 0 0 {name=p1358 sig_type=std_logic lab=s32_41}
N 440 9920 440 9920 {lab=g32_41}
C {devices/lab_pin.sym} 440 9920 0 0 {name=p1359 sig_type=std_logic lab=g32_41}
C {sg13g2_inv_16.sym} 560 9920 0 0 {name=xi32_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 9920 520 9920 {lab=g32_41}
C {devices/lab_pin.sym} 520 9920 0 0 {name=p1360 sig_type=std_logic lab=g32_41}
N 600 9920 600 9920 {lab=g32_41n}
C {devices/lab_pin.sym} 600 9920 0 0 {name=p1361 sig_type=std_logic lab=g32_41n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 9920 0 0 {name=ms32_41
w=8u
l=8u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 9890 780 9890 {lab=n32_41}
C {devices/lab_pin.sym} 780 9890 0 0 {name=p1362 sig_type=std_logic lab=n32_41}
N 740 9920 740 9920 {lab=vg32}
C {devices/lab_pin.sym} 740 9920 1 0 {name=p1363 sig_type=std_logic lab=vg32}
N 780 9950 780 9950 {lab=vss}
C {devices/lab_pin.sym} 780 9950 0 0 {name=p1364 sig_type=std_logic lab=vss}
N 780 9920 780 9920 {lab=vss}
C {devices/lab_pin.sym} 780 9920 0 0 {name=p1365 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 9920 0 0 {name=mc32_41
w=8u
l=8u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 9890 940 9890 {lab=w32_41}
C {devices/lab_pin.sym} 940 9890 0 0 {name=p1366 sig_type=std_logic lab=w32_41}
N 900 9920 900 9920 {lab=vcas}
C {devices/lab_pin.sym} 900 9920 1 0 {name=p1367 sig_type=std_logic lab=vcas}
N 940 9950 940 9950 {lab=n32_41}
C {devices/lab_pin.sym} 940 9950 0 0 {name=p1368 sig_type=std_logic lab=n32_41}
N 940 9920 940 9920 {lab=vss}
C {devices/lab_pin.sym} 940 9920 0 0 {name=p1369 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9880 0 0 {name=mo32_41
w=8u
l=0.5u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9850 1100 9850 {lab=out}
C {devices/lab_pin.sym} 1100 9850 0 0 {name=p1370 sig_type=std_logic lab=out}
N 1060 9880 1060 9880 {lab=g32_41}
C {devices/lab_pin.sym} 1060 9880 1 0 {name=p1371 sig_type=std_logic lab=g32_41}
N 1100 9910 1100 9910 {lab=w32_41}
C {devices/lab_pin.sym} 1100 9910 0 0 {name=p1372 sig_type=std_logic lab=w32_41}
N 1100 9880 1100 9880 {lab=vss}
C {devices/lab_pin.sym} 1100 9880 0 0 {name=p1373 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 9960 0 0 {name=md32_41
w=8u
l=0.5u
ng=1
m=113
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 9930 1100 9930 {lab=dump}
C {devices/lab_pin.sym} 1100 9930 0 0 {name=p1374 sig_type=std_logic lab=dump}
N 1060 9960 1060 9960 {lab=g32_41n}
C {devices/lab_pin.sym} 1060 9960 1 0 {name=p1375 sig_type=std_logic lab=g32_41n}
N 1100 9990 1100 9990 {lab=w32_41}
C {devices/lab_pin.sym} 1100 9990 0 0 {name=p1376 sig_type=std_logic lab=w32_41}
N 1100 9960 1100 9960 {lab=vss}
C {devices/lab_pin.sym} 1100 9960 0 0 {name=p1377 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 10160 0 0 {name=xa32_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 10140 140 10140 {lab=b42}
C {devices/lab_pin.sym} 140 10140 0 0 {name=p1378 sig_type=std_logic lab=b42}
N 140 10180 140 10180 {lab=ref_32}
C {devices/lab_pin.sym} 140 10180 0 0 {name=p1379 sig_type=std_logic lab=ref_32}
N 260 10160 260 10160 {lab=s32_42}
C {devices/lab_pin.sym} 260 10160 0 0 {name=p1380 sig_type=std_logic lab=s32_42}
C {sg13g2_buf_16.sym} 400 10160 0 0 {name=xb32_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 10160 360 10160 {lab=s32_42}
C {devices/lab_pin.sym} 360 10160 0 0 {name=p1381 sig_type=std_logic lab=s32_42}
N 440 10160 440 10160 {lab=g32_42}
C {devices/lab_pin.sym} 440 10160 0 0 {name=p1382 sig_type=std_logic lab=g32_42}
C {sg13g2_inv_16.sym} 560 10160 0 0 {name=xi32_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 10160 520 10160 {lab=g32_42}
C {devices/lab_pin.sym} 520 10160 0 0 {name=p1383 sig_type=std_logic lab=g32_42}
N 600 10160 600 10160 {lab=g32_42n}
C {devices/lab_pin.sym} 600 10160 0 0 {name=p1384 sig_type=std_logic lab=g32_42n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 10160 0 0 {name=ms32_42
w=8u
l=8u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 10130 780 10130 {lab=n32_42}
C {devices/lab_pin.sym} 780 10130 0 0 {name=p1385 sig_type=std_logic lab=n32_42}
N 740 10160 740 10160 {lab=vg32}
C {devices/lab_pin.sym} 740 10160 1 0 {name=p1386 sig_type=std_logic lab=vg32}
N 780 10190 780 10190 {lab=vss}
C {devices/lab_pin.sym} 780 10190 0 0 {name=p1387 sig_type=std_logic lab=vss}
N 780 10160 780 10160 {lab=vss}
C {devices/lab_pin.sym} 780 10160 0 0 {name=p1388 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 10160 0 0 {name=mc32_42
w=8u
l=8u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 10130 940 10130 {lab=w32_42}
C {devices/lab_pin.sym} 940 10130 0 0 {name=p1389 sig_type=std_logic lab=w32_42}
N 900 10160 900 10160 {lab=vcas}
C {devices/lab_pin.sym} 900 10160 1 0 {name=p1390 sig_type=std_logic lab=vcas}
N 940 10190 940 10190 {lab=n32_42}
C {devices/lab_pin.sym} 940 10190 0 0 {name=p1391 sig_type=std_logic lab=n32_42}
N 940 10160 940 10160 {lab=vss}
C {devices/lab_pin.sym} 940 10160 0 0 {name=p1392 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10120 0 0 {name=mo32_42
w=8u
l=0.5u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10090 1100 10090 {lab=out}
C {devices/lab_pin.sym} 1100 10090 0 0 {name=p1393 sig_type=std_logic lab=out}
N 1060 10120 1060 10120 {lab=g32_42}
C {devices/lab_pin.sym} 1060 10120 1 0 {name=p1394 sig_type=std_logic lab=g32_42}
N 1100 10150 1100 10150 {lab=w32_42}
C {devices/lab_pin.sym} 1100 10150 0 0 {name=p1395 sig_type=std_logic lab=w32_42}
N 1100 10120 1100 10120 {lab=vss}
C {devices/lab_pin.sym} 1100 10120 0 0 {name=p1396 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10200 0 0 {name=md32_42
w=8u
l=0.5u
ng=1
m=94
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10170 1100 10170 {lab=dump}
C {devices/lab_pin.sym} 1100 10170 0 0 {name=p1397 sig_type=std_logic lab=dump}
N 1060 10200 1060 10200 {lab=g32_42n}
C {devices/lab_pin.sym} 1060 10200 1 0 {name=p1398 sig_type=std_logic lab=g32_42n}
N 1100 10230 1100 10230 {lab=w32_42}
C {devices/lab_pin.sym} 1100 10230 0 0 {name=p1399 sig_type=std_logic lab=w32_42}
N 1100 10200 1100 10200 {lab=vss}
C {devices/lab_pin.sym} 1100 10200 0 0 {name=p1400 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 10400 0 0 {name=xa32_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 10380 140 10380 {lab=b43}
C {devices/lab_pin.sym} 140 10380 0 0 {name=p1401 sig_type=std_logic lab=b43}
N 140 10420 140 10420 {lab=ref_32}
C {devices/lab_pin.sym} 140 10420 0 0 {name=p1402 sig_type=std_logic lab=ref_32}
N 260 10400 260 10400 {lab=s32_43}
C {devices/lab_pin.sym} 260 10400 0 0 {name=p1403 sig_type=std_logic lab=s32_43}
C {sg13g2_buf_16.sym} 400 10400 0 0 {name=xb32_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 10400 360 10400 {lab=s32_43}
C {devices/lab_pin.sym} 360 10400 0 0 {name=p1404 sig_type=std_logic lab=s32_43}
N 440 10400 440 10400 {lab=g32_43}
C {devices/lab_pin.sym} 440 10400 0 0 {name=p1405 sig_type=std_logic lab=g32_43}
C {sg13g2_inv_16.sym} 560 10400 0 0 {name=xi32_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 10400 520 10400 {lab=g32_43}
C {devices/lab_pin.sym} 520 10400 0 0 {name=p1406 sig_type=std_logic lab=g32_43}
N 600 10400 600 10400 {lab=g32_43n}
C {devices/lab_pin.sym} 600 10400 0 0 {name=p1407 sig_type=std_logic lab=g32_43n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 10400 0 0 {name=ms32_43
w=8u
l=8u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 10370 780 10370 {lab=n32_43}
C {devices/lab_pin.sym} 780 10370 0 0 {name=p1408 sig_type=std_logic lab=n32_43}
N 740 10400 740 10400 {lab=vg32}
C {devices/lab_pin.sym} 740 10400 1 0 {name=p1409 sig_type=std_logic lab=vg32}
N 780 10430 780 10430 {lab=vss}
C {devices/lab_pin.sym} 780 10430 0 0 {name=p1410 sig_type=std_logic lab=vss}
N 780 10400 780 10400 {lab=vss}
C {devices/lab_pin.sym} 780 10400 0 0 {name=p1411 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 10400 0 0 {name=mc32_43
w=8u
l=8u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 10370 940 10370 {lab=w32_43}
C {devices/lab_pin.sym} 940 10370 0 0 {name=p1412 sig_type=std_logic lab=w32_43}
N 900 10400 900 10400 {lab=vcas}
C {devices/lab_pin.sym} 900 10400 1 0 {name=p1413 sig_type=std_logic lab=vcas}
N 940 10430 940 10430 {lab=n32_43}
C {devices/lab_pin.sym} 940 10430 0 0 {name=p1414 sig_type=std_logic lab=n32_43}
N 940 10400 940 10400 {lab=vss}
C {devices/lab_pin.sym} 940 10400 0 0 {name=p1415 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10360 0 0 {name=mo32_43
w=8u
l=0.5u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10330 1100 10330 {lab=out}
C {devices/lab_pin.sym} 1100 10330 0 0 {name=p1416 sig_type=std_logic lab=out}
N 1060 10360 1060 10360 {lab=g32_43}
C {devices/lab_pin.sym} 1060 10360 1 0 {name=p1417 sig_type=std_logic lab=g32_43}
N 1100 10390 1100 10390 {lab=w32_43}
C {devices/lab_pin.sym} 1100 10390 0 0 {name=p1418 sig_type=std_logic lab=w32_43}
N 1100 10360 1100 10360 {lab=vss}
C {devices/lab_pin.sym} 1100 10360 0 0 {name=p1419 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10440 0 0 {name=md32_43
w=8u
l=0.5u
ng=1
m=75
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10410 1100 10410 {lab=dump}
C {devices/lab_pin.sym} 1100 10410 0 0 {name=p1420 sig_type=std_logic lab=dump}
N 1060 10440 1060 10440 {lab=g32_43n}
C {devices/lab_pin.sym} 1060 10440 1 0 {name=p1421 sig_type=std_logic lab=g32_43n}
N 1100 10470 1100 10470 {lab=w32_43}
C {devices/lab_pin.sym} 1100 10470 0 0 {name=p1422 sig_type=std_logic lab=w32_43}
N 1100 10440 1100 10440 {lab=vss}
C {devices/lab_pin.sym} 1100 10440 0 0 {name=p1423 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 10640 0 0 {name=xa32_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 10620 140 10620 {lab=b44}
C {devices/lab_pin.sym} 140 10620 0 0 {name=p1424 sig_type=std_logic lab=b44}
N 140 10660 140 10660 {lab=ref_32}
C {devices/lab_pin.sym} 140 10660 0 0 {name=p1425 sig_type=std_logic lab=ref_32}
N 260 10640 260 10640 {lab=s32_44}
C {devices/lab_pin.sym} 260 10640 0 0 {name=p1426 sig_type=std_logic lab=s32_44}
C {sg13g2_buf_16.sym} 400 10640 0 0 {name=xb32_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 10640 360 10640 {lab=s32_44}
C {devices/lab_pin.sym} 360 10640 0 0 {name=p1427 sig_type=std_logic lab=s32_44}
N 440 10640 440 10640 {lab=g32_44}
C {devices/lab_pin.sym} 440 10640 0 0 {name=p1428 sig_type=std_logic lab=g32_44}
C {sg13g2_inv_16.sym} 560 10640 0 0 {name=xi32_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 10640 520 10640 {lab=g32_44}
C {devices/lab_pin.sym} 520 10640 0 0 {name=p1429 sig_type=std_logic lab=g32_44}
N 600 10640 600 10640 {lab=g32_44n}
C {devices/lab_pin.sym} 600 10640 0 0 {name=p1430 sig_type=std_logic lab=g32_44n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 10640 0 0 {name=ms32_44
w=8u
l=8u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 10610 780 10610 {lab=n32_44}
C {devices/lab_pin.sym} 780 10610 0 0 {name=p1431 sig_type=std_logic lab=n32_44}
N 740 10640 740 10640 {lab=vg32}
C {devices/lab_pin.sym} 740 10640 1 0 {name=p1432 sig_type=std_logic lab=vg32}
N 780 10670 780 10670 {lab=vss}
C {devices/lab_pin.sym} 780 10670 0 0 {name=p1433 sig_type=std_logic lab=vss}
N 780 10640 780 10640 {lab=vss}
C {devices/lab_pin.sym} 780 10640 0 0 {name=p1434 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 10640 0 0 {name=mc32_44
w=8u
l=8u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 10610 940 10610 {lab=w32_44}
C {devices/lab_pin.sym} 940 10610 0 0 {name=p1435 sig_type=std_logic lab=w32_44}
N 900 10640 900 10640 {lab=vcas}
C {devices/lab_pin.sym} 900 10640 1 0 {name=p1436 sig_type=std_logic lab=vcas}
N 940 10670 940 10670 {lab=n32_44}
C {devices/lab_pin.sym} 940 10670 0 0 {name=p1437 sig_type=std_logic lab=n32_44}
N 940 10640 940 10640 {lab=vss}
C {devices/lab_pin.sym} 940 10640 0 0 {name=p1438 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10600 0 0 {name=mo32_44
w=8u
l=0.5u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10570 1100 10570 {lab=out}
C {devices/lab_pin.sym} 1100 10570 0 0 {name=p1439 sig_type=std_logic lab=out}
N 1060 10600 1060 10600 {lab=g32_44}
C {devices/lab_pin.sym} 1060 10600 1 0 {name=p1440 sig_type=std_logic lab=g32_44}
N 1100 10630 1100 10630 {lab=w32_44}
C {devices/lab_pin.sym} 1100 10630 0 0 {name=p1441 sig_type=std_logic lab=w32_44}
N 1100 10600 1100 10600 {lab=vss}
C {devices/lab_pin.sym} 1100 10600 0 0 {name=p1442 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10680 0 0 {name=md32_44
w=8u
l=0.5u
ng=1
m=58
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10650 1100 10650 {lab=dump}
C {devices/lab_pin.sym} 1100 10650 0 0 {name=p1443 sig_type=std_logic lab=dump}
N 1060 10680 1060 10680 {lab=g32_44n}
C {devices/lab_pin.sym} 1060 10680 1 0 {name=p1444 sig_type=std_logic lab=g32_44n}
N 1100 10710 1100 10710 {lab=w32_44}
C {devices/lab_pin.sym} 1100 10710 0 0 {name=p1445 sig_type=std_logic lab=w32_44}
N 1100 10680 1100 10680 {lab=vss}
C {devices/lab_pin.sym} 1100 10680 0 0 {name=p1446 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 10880 0 0 {name=xa32_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 10860 140 10860 {lab=b45}
C {devices/lab_pin.sym} 140 10860 0 0 {name=p1447 sig_type=std_logic lab=b45}
N 140 10900 140 10900 {lab=ref_32}
C {devices/lab_pin.sym} 140 10900 0 0 {name=p1448 sig_type=std_logic lab=ref_32}
N 260 10880 260 10880 {lab=s32_45}
C {devices/lab_pin.sym} 260 10880 0 0 {name=p1449 sig_type=std_logic lab=s32_45}
C {sg13g2_buf_16.sym} 400 10880 0 0 {name=xb32_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 10880 360 10880 {lab=s32_45}
C {devices/lab_pin.sym} 360 10880 0 0 {name=p1450 sig_type=std_logic lab=s32_45}
N 440 10880 440 10880 {lab=g32_45}
C {devices/lab_pin.sym} 440 10880 0 0 {name=p1451 sig_type=std_logic lab=g32_45}
C {sg13g2_inv_16.sym} 560 10880 0 0 {name=xi32_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 10880 520 10880 {lab=g32_45}
C {devices/lab_pin.sym} 520 10880 0 0 {name=p1452 sig_type=std_logic lab=g32_45}
N 600 10880 600 10880 {lab=g32_45n}
C {devices/lab_pin.sym} 600 10880 0 0 {name=p1453 sig_type=std_logic lab=g32_45n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 10880 0 0 {name=ms32_45
w=8u
l=8u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 10850 780 10850 {lab=n32_45}
C {devices/lab_pin.sym} 780 10850 0 0 {name=p1454 sig_type=std_logic lab=n32_45}
N 740 10880 740 10880 {lab=vg32}
C {devices/lab_pin.sym} 740 10880 1 0 {name=p1455 sig_type=std_logic lab=vg32}
N 780 10910 780 10910 {lab=vss}
C {devices/lab_pin.sym} 780 10910 0 0 {name=p1456 sig_type=std_logic lab=vss}
N 780 10880 780 10880 {lab=vss}
C {devices/lab_pin.sym} 780 10880 0 0 {name=p1457 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 10880 0 0 {name=mc32_45
w=8u
l=8u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 10850 940 10850 {lab=w32_45}
C {devices/lab_pin.sym} 940 10850 0 0 {name=p1458 sig_type=std_logic lab=w32_45}
N 900 10880 900 10880 {lab=vcas}
C {devices/lab_pin.sym} 900 10880 1 0 {name=p1459 sig_type=std_logic lab=vcas}
N 940 10910 940 10910 {lab=n32_45}
C {devices/lab_pin.sym} 940 10910 0 0 {name=p1460 sig_type=std_logic lab=n32_45}
N 940 10880 940 10880 {lab=vss}
C {devices/lab_pin.sym} 940 10880 0 0 {name=p1461 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10840 0 0 {name=mo32_45
w=8u
l=0.5u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10810 1100 10810 {lab=out}
C {devices/lab_pin.sym} 1100 10810 0 0 {name=p1462 sig_type=std_logic lab=out}
N 1060 10840 1060 10840 {lab=g32_45}
C {devices/lab_pin.sym} 1060 10840 1 0 {name=p1463 sig_type=std_logic lab=g32_45}
N 1100 10870 1100 10870 {lab=w32_45}
C {devices/lab_pin.sym} 1100 10870 0 0 {name=p1464 sig_type=std_logic lab=w32_45}
N 1100 10840 1100 10840 {lab=vss}
C {devices/lab_pin.sym} 1100 10840 0 0 {name=p1465 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 10920 0 0 {name=md32_45
w=8u
l=0.5u
ng=1
m=43
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 10890 1100 10890 {lab=dump}
C {devices/lab_pin.sym} 1100 10890 0 0 {name=p1466 sig_type=std_logic lab=dump}
N 1060 10920 1060 10920 {lab=g32_45n}
C {devices/lab_pin.sym} 1060 10920 1 0 {name=p1467 sig_type=std_logic lab=g32_45n}
N 1100 10950 1100 10950 {lab=w32_45}
C {devices/lab_pin.sym} 1100 10950 0 0 {name=p1468 sig_type=std_logic lab=w32_45}
N 1100 10920 1100 10920 {lab=vss}
C {devices/lab_pin.sym} 1100 10920 0 0 {name=p1469 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 11120 0 0 {name=xa32_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 11100 140 11100 {lab=b46}
C {devices/lab_pin.sym} 140 11100 0 0 {name=p1470 sig_type=std_logic lab=b46}
N 140 11140 140 11140 {lab=ref_32}
C {devices/lab_pin.sym} 140 11140 0 0 {name=p1471 sig_type=std_logic lab=ref_32}
N 260 11120 260 11120 {lab=s32_46}
C {devices/lab_pin.sym} 260 11120 0 0 {name=p1472 sig_type=std_logic lab=s32_46}
C {sg13g2_buf_16.sym} 400 11120 0 0 {name=xb32_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 11120 360 11120 {lab=s32_46}
C {devices/lab_pin.sym} 360 11120 0 0 {name=p1473 sig_type=std_logic lab=s32_46}
N 440 11120 440 11120 {lab=g32_46}
C {devices/lab_pin.sym} 440 11120 0 0 {name=p1474 sig_type=std_logic lab=g32_46}
C {sg13g2_inv_16.sym} 560 11120 0 0 {name=xi32_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 11120 520 11120 {lab=g32_46}
C {devices/lab_pin.sym} 520 11120 0 0 {name=p1475 sig_type=std_logic lab=g32_46}
N 600 11120 600 11120 {lab=g32_46n}
C {devices/lab_pin.sym} 600 11120 0 0 {name=p1476 sig_type=std_logic lab=g32_46n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 11120 0 0 {name=ms32_46
w=8u
l=8u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 11090 780 11090 {lab=n32_46}
C {devices/lab_pin.sym} 780 11090 0 0 {name=p1477 sig_type=std_logic lab=n32_46}
N 740 11120 740 11120 {lab=vg32}
C {devices/lab_pin.sym} 740 11120 1 0 {name=p1478 sig_type=std_logic lab=vg32}
N 780 11150 780 11150 {lab=vss}
C {devices/lab_pin.sym} 780 11150 0 0 {name=p1479 sig_type=std_logic lab=vss}
N 780 11120 780 11120 {lab=vss}
C {devices/lab_pin.sym} 780 11120 0 0 {name=p1480 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 11120 0 0 {name=mc32_46
w=8u
l=8u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 11090 940 11090 {lab=w32_46}
C {devices/lab_pin.sym} 940 11090 0 0 {name=p1481 sig_type=std_logic lab=w32_46}
N 900 11120 900 11120 {lab=vcas}
C {devices/lab_pin.sym} 900 11120 1 0 {name=p1482 sig_type=std_logic lab=vcas}
N 940 11150 940 11150 {lab=n32_46}
C {devices/lab_pin.sym} 940 11150 0 0 {name=p1483 sig_type=std_logic lab=n32_46}
N 940 11120 940 11120 {lab=vss}
C {devices/lab_pin.sym} 940 11120 0 0 {name=p1484 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11080 0 0 {name=mo32_46
w=8u
l=0.5u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11050 1100 11050 {lab=out}
C {devices/lab_pin.sym} 1100 11050 0 0 {name=p1485 sig_type=std_logic lab=out}
N 1060 11080 1060 11080 {lab=g32_46}
C {devices/lab_pin.sym} 1060 11080 1 0 {name=p1486 sig_type=std_logic lab=g32_46}
N 1100 11110 1100 11110 {lab=w32_46}
C {devices/lab_pin.sym} 1100 11110 0 0 {name=p1487 sig_type=std_logic lab=w32_46}
N 1100 11080 1100 11080 {lab=vss}
C {devices/lab_pin.sym} 1100 11080 0 0 {name=p1488 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11160 0 0 {name=md32_46
w=8u
l=0.5u
ng=1
m=30
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11130 1100 11130 {lab=dump}
C {devices/lab_pin.sym} 1100 11130 0 0 {name=p1489 sig_type=std_logic lab=dump}
N 1060 11160 1060 11160 {lab=g32_46n}
C {devices/lab_pin.sym} 1060 11160 1 0 {name=p1490 sig_type=std_logic lab=g32_46n}
N 1100 11190 1100 11190 {lab=w32_46}
C {devices/lab_pin.sym} 1100 11190 0 0 {name=p1491 sig_type=std_logic lab=w32_46}
N 1100 11160 1100 11160 {lab=vss}
C {devices/lab_pin.sym} 1100 11160 0 0 {name=p1492 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 11360 0 0 {name=xa32_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 11340 140 11340 {lab=b47}
C {devices/lab_pin.sym} 140 11340 0 0 {name=p1493 sig_type=std_logic lab=b47}
N 140 11380 140 11380 {lab=ref_32}
C {devices/lab_pin.sym} 140 11380 0 0 {name=p1494 sig_type=std_logic lab=ref_32}
N 260 11360 260 11360 {lab=s32_47}
C {devices/lab_pin.sym} 260 11360 0 0 {name=p1495 sig_type=std_logic lab=s32_47}
C {sg13g2_buf_16.sym} 400 11360 0 0 {name=xb32_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 11360 360 11360 {lab=s32_47}
C {devices/lab_pin.sym} 360 11360 0 0 {name=p1496 sig_type=std_logic lab=s32_47}
N 440 11360 440 11360 {lab=g32_47}
C {devices/lab_pin.sym} 440 11360 0 0 {name=p1497 sig_type=std_logic lab=g32_47}
C {sg13g2_inv_16.sym} 560 11360 0 0 {name=xi32_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 11360 520 11360 {lab=g32_47}
C {devices/lab_pin.sym} 520 11360 0 0 {name=p1498 sig_type=std_logic lab=g32_47}
N 600 11360 600 11360 {lab=g32_47n}
C {devices/lab_pin.sym} 600 11360 0 0 {name=p1499 sig_type=std_logic lab=g32_47n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 11360 0 0 {name=ms32_47
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 11330 780 11330 {lab=n32_47}
C {devices/lab_pin.sym} 780 11330 0 0 {name=p1500 sig_type=std_logic lab=n32_47}
N 740 11360 740 11360 {lab=vg32}
C {devices/lab_pin.sym} 740 11360 1 0 {name=p1501 sig_type=std_logic lab=vg32}
N 780 11390 780 11390 {lab=vss}
C {devices/lab_pin.sym} 780 11390 0 0 {name=p1502 sig_type=std_logic lab=vss}
N 780 11360 780 11360 {lab=vss}
C {devices/lab_pin.sym} 780 11360 0 0 {name=p1503 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 11360 0 0 {name=mc32_47
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 11330 940 11330 {lab=w32_47}
C {devices/lab_pin.sym} 940 11330 0 0 {name=p1504 sig_type=std_logic lab=w32_47}
N 900 11360 900 11360 {lab=vcas}
C {devices/lab_pin.sym} 900 11360 1 0 {name=p1505 sig_type=std_logic lab=vcas}
N 940 11390 940 11390 {lab=n32_47}
C {devices/lab_pin.sym} 940 11390 0 0 {name=p1506 sig_type=std_logic lab=n32_47}
N 940 11360 940 11360 {lab=vss}
C {devices/lab_pin.sym} 940 11360 0 0 {name=p1507 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11320 0 0 {name=mo32_47
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11290 1100 11290 {lab=out}
C {devices/lab_pin.sym} 1100 11290 0 0 {name=p1508 sig_type=std_logic lab=out}
N 1060 11320 1060 11320 {lab=g32_47}
C {devices/lab_pin.sym} 1060 11320 1 0 {name=p1509 sig_type=std_logic lab=g32_47}
N 1100 11350 1100 11350 {lab=w32_47}
C {devices/lab_pin.sym} 1100 11350 0 0 {name=p1510 sig_type=std_logic lab=w32_47}
N 1100 11320 1100 11320 {lab=vss}
C {devices/lab_pin.sym} 1100 11320 0 0 {name=p1511 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11400 0 0 {name=md32_47
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11370 1100 11370 {lab=dump}
C {devices/lab_pin.sym} 1100 11370 0 0 {name=p1512 sig_type=std_logic lab=dump}
N 1060 11400 1060 11400 {lab=g32_47n}
C {devices/lab_pin.sym} 1060 11400 1 0 {name=p1513 sig_type=std_logic lab=g32_47n}
N 1100 11430 1100 11430 {lab=w32_47}
C {devices/lab_pin.sym} 1100 11430 0 0 {name=p1514 sig_type=std_logic lab=w32_47}
N 1100 11400 1100 11400 {lab=vss}
C {devices/lab_pin.sym} 1100 11400 0 0 {name=p1515 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 11600 0 0 {name=xa32_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 11580 140 11580 {lab=b48}
C {devices/lab_pin.sym} 140 11580 0 0 {name=p1516 sig_type=std_logic lab=b48}
N 140 11620 140 11620 {lab=ref_32}
C {devices/lab_pin.sym} 140 11620 0 0 {name=p1517 sig_type=std_logic lab=ref_32}
N 260 11600 260 11600 {lab=s32_48}
C {devices/lab_pin.sym} 260 11600 0 0 {name=p1518 sig_type=std_logic lab=s32_48}
C {sg13g2_buf_16.sym} 400 11600 0 0 {name=xb32_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 11600 360 11600 {lab=s32_48}
C {devices/lab_pin.sym} 360 11600 0 0 {name=p1519 sig_type=std_logic lab=s32_48}
N 440 11600 440 11600 {lab=g32_48}
C {devices/lab_pin.sym} 440 11600 0 0 {name=p1520 sig_type=std_logic lab=g32_48}
C {sg13g2_inv_16.sym} 560 11600 0 0 {name=xi32_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 11600 520 11600 {lab=g32_48}
C {devices/lab_pin.sym} 520 11600 0 0 {name=p1521 sig_type=std_logic lab=g32_48}
N 600 11600 600 11600 {lab=g32_48n}
C {devices/lab_pin.sym} 600 11600 0 0 {name=p1522 sig_type=std_logic lab=g32_48n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 11600 0 0 {name=ms32_48
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 11570 780 11570 {lab=n32_48}
C {devices/lab_pin.sym} 780 11570 0 0 {name=p1523 sig_type=std_logic lab=n32_48}
N 740 11600 740 11600 {lab=vg32}
C {devices/lab_pin.sym} 740 11600 1 0 {name=p1524 sig_type=std_logic lab=vg32}
N 780 11630 780 11630 {lab=vss}
C {devices/lab_pin.sym} 780 11630 0 0 {name=p1525 sig_type=std_logic lab=vss}
N 780 11600 780 11600 {lab=vss}
C {devices/lab_pin.sym} 780 11600 0 0 {name=p1526 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 11600 0 0 {name=mc32_48
w=8u
l=8u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 11570 940 11570 {lab=w32_48}
C {devices/lab_pin.sym} 940 11570 0 0 {name=p1527 sig_type=std_logic lab=w32_48}
N 900 11600 900 11600 {lab=vcas}
C {devices/lab_pin.sym} 900 11600 1 0 {name=p1528 sig_type=std_logic lab=vcas}
N 940 11630 940 11630 {lab=n32_48}
C {devices/lab_pin.sym} 940 11630 0 0 {name=p1529 sig_type=std_logic lab=n32_48}
N 940 11600 940 11600 {lab=vss}
C {devices/lab_pin.sym} 940 11600 0 0 {name=p1530 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11560 0 0 {name=mo32_48
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11530 1100 11530 {lab=out}
C {devices/lab_pin.sym} 1100 11530 0 0 {name=p1531 sig_type=std_logic lab=out}
N 1060 11560 1060 11560 {lab=g32_48}
C {devices/lab_pin.sym} 1060 11560 1 0 {name=p1532 sig_type=std_logic lab=g32_48}
N 1100 11590 1100 11590 {lab=w32_48}
C {devices/lab_pin.sym} 1100 11590 0 0 {name=p1533 sig_type=std_logic lab=w32_48}
N 1100 11560 1100 11560 {lab=vss}
C {devices/lab_pin.sym} 1100 11560 0 0 {name=p1534 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11640 0 0 {name=md32_48
w=8u
l=0.5u
ng=1
m=10
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11610 1100 11610 {lab=dump}
C {devices/lab_pin.sym} 1100 11610 0 0 {name=p1535 sig_type=std_logic lab=dump}
N 1060 11640 1060 11640 {lab=g32_48n}
C {devices/lab_pin.sym} 1060 11640 1 0 {name=p1536 sig_type=std_logic lab=g32_48n}
N 1100 11670 1100 11670 {lab=w32_48}
C {devices/lab_pin.sym} 1100 11670 0 0 {name=p1537 sig_type=std_logic lab=w32_48}
N 1100 11640 1100 11640 {lab=vss}
C {devices/lab_pin.sym} 1100 11640 0 0 {name=p1538 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 11840 0 0 {name=xa32_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 11820 140 11820 {lab=b49}
C {devices/lab_pin.sym} 140 11820 0 0 {name=p1539 sig_type=std_logic lab=b49}
N 140 11860 140 11860 {lab=ref_32}
C {devices/lab_pin.sym} 140 11860 0 0 {name=p1540 sig_type=std_logic lab=ref_32}
N 260 11840 260 11840 {lab=s32_49}
C {devices/lab_pin.sym} 260 11840 0 0 {name=p1541 sig_type=std_logic lab=s32_49}
C {sg13g2_buf_16.sym} 400 11840 0 0 {name=xb32_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 11840 360 11840 {lab=s32_49}
C {devices/lab_pin.sym} 360 11840 0 0 {name=p1542 sig_type=std_logic lab=s32_49}
N 440 11840 440 11840 {lab=g32_49}
C {devices/lab_pin.sym} 440 11840 0 0 {name=p1543 sig_type=std_logic lab=g32_49}
C {sg13g2_inv_16.sym} 560 11840 0 0 {name=xi32_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 11840 520 11840 {lab=g32_49}
C {devices/lab_pin.sym} 520 11840 0 0 {name=p1544 sig_type=std_logic lab=g32_49}
N 600 11840 600 11840 {lab=g32_49n}
C {devices/lab_pin.sym} 600 11840 0 0 {name=p1545 sig_type=std_logic lab=g32_49n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 11840 0 0 {name=ms32_49
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 11810 780 11810 {lab=n32_49}
C {devices/lab_pin.sym} 780 11810 0 0 {name=p1546 sig_type=std_logic lab=n32_49}
N 740 11840 740 11840 {lab=vg32}
C {devices/lab_pin.sym} 740 11840 1 0 {name=p1547 sig_type=std_logic lab=vg32}
N 780 11870 780 11870 {lab=vss}
C {devices/lab_pin.sym} 780 11870 0 0 {name=p1548 sig_type=std_logic lab=vss}
N 780 11840 780 11840 {lab=vss}
C {devices/lab_pin.sym} 780 11840 0 0 {name=p1549 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 11840 0 0 {name=mc32_49
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 11810 940 11810 {lab=w32_49}
C {devices/lab_pin.sym} 940 11810 0 0 {name=p1550 sig_type=std_logic lab=w32_49}
N 900 11840 900 11840 {lab=vcas}
C {devices/lab_pin.sym} 900 11840 1 0 {name=p1551 sig_type=std_logic lab=vcas}
N 940 11870 940 11870 {lab=n32_49}
C {devices/lab_pin.sym} 940 11870 0 0 {name=p1552 sig_type=std_logic lab=n32_49}
N 940 11840 940 11840 {lab=vss}
C {devices/lab_pin.sym} 940 11840 0 0 {name=p1553 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11800 0 0 {name=mo32_49
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11770 1100 11770 {lab=out}
C {devices/lab_pin.sym} 1100 11770 0 0 {name=p1554 sig_type=std_logic lab=out}
N 1060 11800 1060 11800 {lab=g32_49}
C {devices/lab_pin.sym} 1060 11800 1 0 {name=p1555 sig_type=std_logic lab=g32_49}
N 1100 11830 1100 11830 {lab=w32_49}
C {devices/lab_pin.sym} 1100 11830 0 0 {name=p1556 sig_type=std_logic lab=w32_49}
N 1100 11800 1100 11800 {lab=vss}
C {devices/lab_pin.sym} 1100 11800 0 0 {name=p1557 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 11880 0 0 {name=md32_49
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 11850 1100 11850 {lab=dump}
C {devices/lab_pin.sym} 1100 11850 0 0 {name=p1558 sig_type=std_logic lab=dump}
N 1060 11880 1060 11880 {lab=g32_49n}
C {devices/lab_pin.sym} 1060 11880 1 0 {name=p1559 sig_type=std_logic lab=g32_49n}
N 1100 11910 1100 11910 {lab=w32_49}
C {devices/lab_pin.sym} 1100 11910 0 0 {name=p1560 sig_type=std_logic lab=w32_49}
N 1100 11880 1100 11880 {lab=vss}
C {devices/lab_pin.sym} 1100 11880 0 0 {name=p1561 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 12080 0 0 {name=xa32_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 12060 140 12060 {lab=b50n}
C {devices/lab_pin.sym} 140 12060 0 0 {name=p1562 sig_type=std_logic lab=b50n}
N 140 12100 140 12100 {lab=ref_32}
C {devices/lab_pin.sym} 140 12100 0 0 {name=p1563 sig_type=std_logic lab=ref_32}
N 260 12080 260 12080 {lab=s32_50}
C {devices/lab_pin.sym} 260 12080 0 0 {name=p1564 sig_type=std_logic lab=s32_50}
C {sg13g2_buf_16.sym} 400 12080 0 0 {name=xb32_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 12080 360 12080 {lab=s32_50}
C {devices/lab_pin.sym} 360 12080 0 0 {name=p1565 sig_type=std_logic lab=s32_50}
N 440 12080 440 12080 {lab=g32_50}
C {devices/lab_pin.sym} 440 12080 0 0 {name=p1566 sig_type=std_logic lab=g32_50}
C {sg13g2_inv_16.sym} 560 12080 0 0 {name=xi32_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 12080 520 12080 {lab=g32_50}
C {devices/lab_pin.sym} 520 12080 0 0 {name=p1567 sig_type=std_logic lab=g32_50}
N 600 12080 600 12080 {lab=g32_50n}
C {devices/lab_pin.sym} 600 12080 0 0 {name=p1568 sig_type=std_logic lab=g32_50n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 12080 0 0 {name=ms32_50
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 12050 780 12050 {lab=n32_50}
C {devices/lab_pin.sym} 780 12050 0 0 {name=p1569 sig_type=std_logic lab=n32_50}
N 740 12080 740 12080 {lab=vg32}
C {devices/lab_pin.sym} 740 12080 1 0 {name=p1570 sig_type=std_logic lab=vg32}
N 780 12110 780 12110 {lab=vss}
C {devices/lab_pin.sym} 780 12110 0 0 {name=p1571 sig_type=std_logic lab=vss}
N 780 12080 780 12080 {lab=vss}
C {devices/lab_pin.sym} 780 12080 0 0 {name=p1572 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 12080 0 0 {name=mc32_50
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 12050 940 12050 {lab=w32_50}
C {devices/lab_pin.sym} 940 12050 0 0 {name=p1573 sig_type=std_logic lab=w32_50}
N 900 12080 900 12080 {lab=vcas}
C {devices/lab_pin.sym} 900 12080 1 0 {name=p1574 sig_type=std_logic lab=vcas}
N 940 12110 940 12110 {lab=n32_50}
C {devices/lab_pin.sym} 940 12110 0 0 {name=p1575 sig_type=std_logic lab=n32_50}
N 940 12080 940 12080 {lab=vss}
C {devices/lab_pin.sym} 940 12080 0 0 {name=p1576 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12040 0 0 {name=mo32_50
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12010 1100 12010 {lab=out}
C {devices/lab_pin.sym} 1100 12010 0 0 {name=p1577 sig_type=std_logic lab=out}
N 1060 12040 1060 12040 {lab=g32_50}
C {devices/lab_pin.sym} 1060 12040 1 0 {name=p1578 sig_type=std_logic lab=g32_50}
N 1100 12070 1100 12070 {lab=w32_50}
C {devices/lab_pin.sym} 1100 12070 0 0 {name=p1579 sig_type=std_logic lab=w32_50}
N 1100 12040 1100 12040 {lab=vss}
C {devices/lab_pin.sym} 1100 12040 0 0 {name=p1580 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12120 0 0 {name=md32_50
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12090 1100 12090 {lab=dump}
C {devices/lab_pin.sym} 1100 12090 0 0 {name=p1581 sig_type=std_logic lab=dump}
N 1060 12120 1060 12120 {lab=g32_50n}
C {devices/lab_pin.sym} 1060 12120 1 0 {name=p1582 sig_type=std_logic lab=g32_50n}
N 1100 12150 1100 12150 {lab=w32_50}
C {devices/lab_pin.sym} 1100 12150 0 0 {name=p1583 sig_type=std_logic lab=w32_50}
N 1100 12120 1100 12120 {lab=vss}
C {devices/lab_pin.sym} 1100 12120 0 0 {name=p1584 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 12320 0 0 {name=xa32_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 12300 140 12300 {lab=b51n}
C {devices/lab_pin.sym} 140 12300 0 0 {name=p1585 sig_type=std_logic lab=b51n}
N 140 12340 140 12340 {lab=ref_32}
C {devices/lab_pin.sym} 140 12340 0 0 {name=p1586 sig_type=std_logic lab=ref_32}
N 260 12320 260 12320 {lab=s32_51}
C {devices/lab_pin.sym} 260 12320 0 0 {name=p1587 sig_type=std_logic lab=s32_51}
C {sg13g2_buf_16.sym} 400 12320 0 0 {name=xb32_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 12320 360 12320 {lab=s32_51}
C {devices/lab_pin.sym} 360 12320 0 0 {name=p1588 sig_type=std_logic lab=s32_51}
N 440 12320 440 12320 {lab=g32_51}
C {devices/lab_pin.sym} 440 12320 0 0 {name=p1589 sig_type=std_logic lab=g32_51}
C {sg13g2_inv_16.sym} 560 12320 0 0 {name=xi32_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 12320 520 12320 {lab=g32_51}
C {devices/lab_pin.sym} 520 12320 0 0 {name=p1590 sig_type=std_logic lab=g32_51}
N 600 12320 600 12320 {lab=g32_51n}
C {devices/lab_pin.sym} 600 12320 0 0 {name=p1591 sig_type=std_logic lab=g32_51n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 12320 0 0 {name=ms32_51
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 12290 780 12290 {lab=n32_51}
C {devices/lab_pin.sym} 780 12290 0 0 {name=p1592 sig_type=std_logic lab=n32_51}
N 740 12320 740 12320 {lab=vg32}
C {devices/lab_pin.sym} 740 12320 1 0 {name=p1593 sig_type=std_logic lab=vg32}
N 780 12350 780 12350 {lab=vss}
C {devices/lab_pin.sym} 780 12350 0 0 {name=p1594 sig_type=std_logic lab=vss}
N 780 12320 780 12320 {lab=vss}
C {devices/lab_pin.sym} 780 12320 0 0 {name=p1595 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 12320 0 0 {name=mc32_51
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 12290 940 12290 {lab=w32_51}
C {devices/lab_pin.sym} 940 12290 0 0 {name=p1596 sig_type=std_logic lab=w32_51}
N 900 12320 900 12320 {lab=vcas}
C {devices/lab_pin.sym} 900 12320 1 0 {name=p1597 sig_type=std_logic lab=vcas}
N 940 12350 940 12350 {lab=n32_51}
C {devices/lab_pin.sym} 940 12350 0 0 {name=p1598 sig_type=std_logic lab=n32_51}
N 940 12320 940 12320 {lab=vss}
C {devices/lab_pin.sym} 940 12320 0 0 {name=p1599 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12280 0 0 {name=mo32_51
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12250 1100 12250 {lab=out}
C {devices/lab_pin.sym} 1100 12250 0 0 {name=p1600 sig_type=std_logic lab=out}
N 1060 12280 1060 12280 {lab=g32_51}
C {devices/lab_pin.sym} 1060 12280 1 0 {name=p1601 sig_type=std_logic lab=g32_51}
N 1100 12310 1100 12310 {lab=w32_51}
C {devices/lab_pin.sym} 1100 12310 0 0 {name=p1602 sig_type=std_logic lab=w32_51}
N 1100 12280 1100 12280 {lab=vss}
C {devices/lab_pin.sym} 1100 12280 0 0 {name=p1603 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12360 0 0 {name=md32_51
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12330 1100 12330 {lab=dump}
C {devices/lab_pin.sym} 1100 12330 0 0 {name=p1604 sig_type=std_logic lab=dump}
N 1060 12360 1060 12360 {lab=g32_51n}
C {devices/lab_pin.sym} 1060 12360 1 0 {name=p1605 sig_type=std_logic lab=g32_51n}
N 1100 12390 1100 12390 {lab=w32_51}
C {devices/lab_pin.sym} 1100 12390 0 0 {name=p1606 sig_type=std_logic lab=w32_51}
N 1100 12360 1100 12360 {lab=vss}
C {devices/lab_pin.sym} 1100 12360 0 0 {name=p1607 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 12560 0 0 {name=xa32_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 12540 140 12540 {lab=b52n}
C {devices/lab_pin.sym} 140 12540 0 0 {name=p1608 sig_type=std_logic lab=b52n}
N 140 12580 140 12580 {lab=ref_32}
C {devices/lab_pin.sym} 140 12580 0 0 {name=p1609 sig_type=std_logic lab=ref_32}
N 260 12560 260 12560 {lab=s32_52}
C {devices/lab_pin.sym} 260 12560 0 0 {name=p1610 sig_type=std_logic lab=s32_52}
C {sg13g2_buf_16.sym} 400 12560 0 0 {name=xb32_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 12560 360 12560 {lab=s32_52}
C {devices/lab_pin.sym} 360 12560 0 0 {name=p1611 sig_type=std_logic lab=s32_52}
N 440 12560 440 12560 {lab=g32_52}
C {devices/lab_pin.sym} 440 12560 0 0 {name=p1612 sig_type=std_logic lab=g32_52}
C {sg13g2_inv_16.sym} 560 12560 0 0 {name=xi32_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 12560 520 12560 {lab=g32_52}
C {devices/lab_pin.sym} 520 12560 0 0 {name=p1613 sig_type=std_logic lab=g32_52}
N 600 12560 600 12560 {lab=g32_52n}
C {devices/lab_pin.sym} 600 12560 0 0 {name=p1614 sig_type=std_logic lab=g32_52n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 12560 0 0 {name=ms32_52
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 12530 780 12530 {lab=n32_52}
C {devices/lab_pin.sym} 780 12530 0 0 {name=p1615 sig_type=std_logic lab=n32_52}
N 740 12560 740 12560 {lab=vg32}
C {devices/lab_pin.sym} 740 12560 1 0 {name=p1616 sig_type=std_logic lab=vg32}
N 780 12590 780 12590 {lab=vss}
C {devices/lab_pin.sym} 780 12590 0 0 {name=p1617 sig_type=std_logic lab=vss}
N 780 12560 780 12560 {lab=vss}
C {devices/lab_pin.sym} 780 12560 0 0 {name=p1618 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 12560 0 0 {name=mc32_52
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 12530 940 12530 {lab=w32_52}
C {devices/lab_pin.sym} 940 12530 0 0 {name=p1619 sig_type=std_logic lab=w32_52}
N 900 12560 900 12560 {lab=vcas}
C {devices/lab_pin.sym} 900 12560 1 0 {name=p1620 sig_type=std_logic lab=vcas}
N 940 12590 940 12590 {lab=n32_52}
C {devices/lab_pin.sym} 940 12590 0 0 {name=p1621 sig_type=std_logic lab=n32_52}
N 940 12560 940 12560 {lab=vss}
C {devices/lab_pin.sym} 940 12560 0 0 {name=p1622 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12520 0 0 {name=mo32_52
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12490 1100 12490 {lab=out}
C {devices/lab_pin.sym} 1100 12490 0 0 {name=p1623 sig_type=std_logic lab=out}
N 1060 12520 1060 12520 {lab=g32_52}
C {devices/lab_pin.sym} 1060 12520 1 0 {name=p1624 sig_type=std_logic lab=g32_52}
N 1100 12550 1100 12550 {lab=w32_52}
C {devices/lab_pin.sym} 1100 12550 0 0 {name=p1625 sig_type=std_logic lab=w32_52}
N 1100 12520 1100 12520 {lab=vss}
C {devices/lab_pin.sym} 1100 12520 0 0 {name=p1626 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12600 0 0 {name=md32_52
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12570 1100 12570 {lab=dump}
C {devices/lab_pin.sym} 1100 12570 0 0 {name=p1627 sig_type=std_logic lab=dump}
N 1060 12600 1060 12600 {lab=g32_52n}
C {devices/lab_pin.sym} 1060 12600 1 0 {name=p1628 sig_type=std_logic lab=g32_52n}
N 1100 12630 1100 12630 {lab=w32_52}
C {devices/lab_pin.sym} 1100 12630 0 0 {name=p1629 sig_type=std_logic lab=w32_52}
N 1100 12600 1100 12600 {lab=vss}
C {devices/lab_pin.sym} 1100 12600 0 0 {name=p1630 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 12800 0 0 {name=xa32_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 12780 140 12780 {lab=b53n}
C {devices/lab_pin.sym} 140 12780 0 0 {name=p1631 sig_type=std_logic lab=b53n}
N 140 12820 140 12820 {lab=ref_32}
C {devices/lab_pin.sym} 140 12820 0 0 {name=p1632 sig_type=std_logic lab=ref_32}
N 260 12800 260 12800 {lab=s32_53}
C {devices/lab_pin.sym} 260 12800 0 0 {name=p1633 sig_type=std_logic lab=s32_53}
C {sg13g2_buf_16.sym} 400 12800 0 0 {name=xb32_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 12800 360 12800 {lab=s32_53}
C {devices/lab_pin.sym} 360 12800 0 0 {name=p1634 sig_type=std_logic lab=s32_53}
N 440 12800 440 12800 {lab=g32_53}
C {devices/lab_pin.sym} 440 12800 0 0 {name=p1635 sig_type=std_logic lab=g32_53}
C {sg13g2_inv_16.sym} 560 12800 0 0 {name=xi32_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 12800 520 12800 {lab=g32_53}
C {devices/lab_pin.sym} 520 12800 0 0 {name=p1636 sig_type=std_logic lab=g32_53}
N 600 12800 600 12800 {lab=g32_53n}
C {devices/lab_pin.sym} 600 12800 0 0 {name=p1637 sig_type=std_logic lab=g32_53n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 12800 0 0 {name=ms32_53
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 12770 780 12770 {lab=n32_53}
C {devices/lab_pin.sym} 780 12770 0 0 {name=p1638 sig_type=std_logic lab=n32_53}
N 740 12800 740 12800 {lab=vg32}
C {devices/lab_pin.sym} 740 12800 1 0 {name=p1639 sig_type=std_logic lab=vg32}
N 780 12830 780 12830 {lab=vss}
C {devices/lab_pin.sym} 780 12830 0 0 {name=p1640 sig_type=std_logic lab=vss}
N 780 12800 780 12800 {lab=vss}
C {devices/lab_pin.sym} 780 12800 0 0 {name=p1641 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 12800 0 0 {name=mc32_53
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 12770 940 12770 {lab=w32_53}
C {devices/lab_pin.sym} 940 12770 0 0 {name=p1642 sig_type=std_logic lab=w32_53}
N 900 12800 900 12800 {lab=vcas}
C {devices/lab_pin.sym} 900 12800 1 0 {name=p1643 sig_type=std_logic lab=vcas}
N 940 12830 940 12830 {lab=n32_53}
C {devices/lab_pin.sym} 940 12830 0 0 {name=p1644 sig_type=std_logic lab=n32_53}
N 940 12800 940 12800 {lab=vss}
C {devices/lab_pin.sym} 940 12800 0 0 {name=p1645 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12760 0 0 {name=mo32_53
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12730 1100 12730 {lab=out}
C {devices/lab_pin.sym} 1100 12730 0 0 {name=p1646 sig_type=std_logic lab=out}
N 1060 12760 1060 12760 {lab=g32_53}
C {devices/lab_pin.sym} 1060 12760 1 0 {name=p1647 sig_type=std_logic lab=g32_53}
N 1100 12790 1100 12790 {lab=w32_53}
C {devices/lab_pin.sym} 1100 12790 0 0 {name=p1648 sig_type=std_logic lab=w32_53}
N 1100 12760 1100 12760 {lab=vss}
C {devices/lab_pin.sym} 1100 12760 0 0 {name=p1649 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 12840 0 0 {name=md32_53
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12810 1100 12810 {lab=dump}
C {devices/lab_pin.sym} 1100 12810 0 0 {name=p1650 sig_type=std_logic lab=dump}
N 1060 12840 1060 12840 {lab=g32_53n}
C {devices/lab_pin.sym} 1060 12840 1 0 {name=p1651 sig_type=std_logic lab=g32_53n}
N 1100 12870 1100 12870 {lab=w32_53}
C {devices/lab_pin.sym} 1100 12870 0 0 {name=p1652 sig_type=std_logic lab=w32_53}
N 1100 12840 1100 12840 {lab=vss}
C {devices/lab_pin.sym} 1100 12840 0 0 {name=p1653 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 13040 0 0 {name=xa32_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 13020 140 13020 {lab=b54n}
C {devices/lab_pin.sym} 140 13020 0 0 {name=p1654 sig_type=std_logic lab=b54n}
N 140 13060 140 13060 {lab=ref_32}
C {devices/lab_pin.sym} 140 13060 0 0 {name=p1655 sig_type=std_logic lab=ref_32}
N 260 13040 260 13040 {lab=s32_54}
C {devices/lab_pin.sym} 260 13040 0 0 {name=p1656 sig_type=std_logic lab=s32_54}
C {sg13g2_buf_16.sym} 400 13040 0 0 {name=xb32_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 13040 360 13040 {lab=s32_54}
C {devices/lab_pin.sym} 360 13040 0 0 {name=p1657 sig_type=std_logic lab=s32_54}
N 440 13040 440 13040 {lab=g32_54}
C {devices/lab_pin.sym} 440 13040 0 0 {name=p1658 sig_type=std_logic lab=g32_54}
C {sg13g2_inv_16.sym} 560 13040 0 0 {name=xi32_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 13040 520 13040 {lab=g32_54}
C {devices/lab_pin.sym} 520 13040 0 0 {name=p1659 sig_type=std_logic lab=g32_54}
N 600 13040 600 13040 {lab=g32_54n}
C {devices/lab_pin.sym} 600 13040 0 0 {name=p1660 sig_type=std_logic lab=g32_54n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 13040 0 0 {name=ms32_54
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 13010 780 13010 {lab=n32_54}
C {devices/lab_pin.sym} 780 13010 0 0 {name=p1661 sig_type=std_logic lab=n32_54}
N 740 13040 740 13040 {lab=vg32}
C {devices/lab_pin.sym} 740 13040 1 0 {name=p1662 sig_type=std_logic lab=vg32}
N 780 13070 780 13070 {lab=vss}
C {devices/lab_pin.sym} 780 13070 0 0 {name=p1663 sig_type=std_logic lab=vss}
N 780 13040 780 13040 {lab=vss}
C {devices/lab_pin.sym} 780 13040 0 0 {name=p1664 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 13040 0 0 {name=mc32_54
w=8u
l=8u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 13010 940 13010 {lab=w32_54}
C {devices/lab_pin.sym} 940 13010 0 0 {name=p1665 sig_type=std_logic lab=w32_54}
N 900 13040 900 13040 {lab=vcas}
C {devices/lab_pin.sym} 900 13040 1 0 {name=p1666 sig_type=std_logic lab=vcas}
N 940 13070 940 13070 {lab=n32_54}
C {devices/lab_pin.sym} 940 13070 0 0 {name=p1667 sig_type=std_logic lab=n32_54}
N 940 13040 940 13040 {lab=vss}
C {devices/lab_pin.sym} 940 13040 0 0 {name=p1668 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13000 0 0 {name=mo32_54
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 12970 1100 12970 {lab=out}
C {devices/lab_pin.sym} 1100 12970 0 0 {name=p1669 sig_type=std_logic lab=out}
N 1060 13000 1060 13000 {lab=g32_54}
C {devices/lab_pin.sym} 1060 13000 1 0 {name=p1670 sig_type=std_logic lab=g32_54}
N 1100 13030 1100 13030 {lab=w32_54}
C {devices/lab_pin.sym} 1100 13030 0 0 {name=p1671 sig_type=std_logic lab=w32_54}
N 1100 13000 1100 13000 {lab=vss}
C {devices/lab_pin.sym} 1100 13000 0 0 {name=p1672 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13080 0 0 {name=md32_54
w=8u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13050 1100 13050 {lab=dump}
C {devices/lab_pin.sym} 1100 13050 0 0 {name=p1673 sig_type=std_logic lab=dump}
N 1060 13080 1060 13080 {lab=g32_54n}
C {devices/lab_pin.sym} 1060 13080 1 0 {name=p1674 sig_type=std_logic lab=g32_54n}
N 1100 13110 1100 13110 {lab=w32_54}
C {devices/lab_pin.sym} 1100 13110 0 0 {name=p1675 sig_type=std_logic lab=w32_54}
N 1100 13080 1100 13080 {lab=vss}
C {devices/lab_pin.sym} 1100 13080 0 0 {name=p1676 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 13280 0 0 {name=xa32_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 13260 140 13260 {lab=b55n}
C {devices/lab_pin.sym} 140 13260 0 0 {name=p1677 sig_type=std_logic lab=b55n}
N 140 13300 140 13300 {lab=ref_32}
C {devices/lab_pin.sym} 140 13300 0 0 {name=p1678 sig_type=std_logic lab=ref_32}
N 260 13280 260 13280 {lab=s32_55}
C {devices/lab_pin.sym} 260 13280 0 0 {name=p1679 sig_type=std_logic lab=s32_55}
C {sg13g2_buf_16.sym} 400 13280 0 0 {name=xb32_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 13280 360 13280 {lab=s32_55}
C {devices/lab_pin.sym} 360 13280 0 0 {name=p1680 sig_type=std_logic lab=s32_55}
N 440 13280 440 13280 {lab=g32_55}
C {devices/lab_pin.sym} 440 13280 0 0 {name=p1681 sig_type=std_logic lab=g32_55}
C {sg13g2_inv_16.sym} 560 13280 0 0 {name=xi32_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 13280 520 13280 {lab=g32_55}
C {devices/lab_pin.sym} 520 13280 0 0 {name=p1682 sig_type=std_logic lab=g32_55}
N 600 13280 600 13280 {lab=g32_55n}
C {devices/lab_pin.sym} 600 13280 0 0 {name=p1683 sig_type=std_logic lab=g32_55n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 13280 0 0 {name=ms32_55
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 13250 780 13250 {lab=n32_55}
C {devices/lab_pin.sym} 780 13250 0 0 {name=p1684 sig_type=std_logic lab=n32_55}
N 740 13280 740 13280 {lab=vg32}
C {devices/lab_pin.sym} 740 13280 1 0 {name=p1685 sig_type=std_logic lab=vg32}
N 780 13310 780 13310 {lab=vss}
C {devices/lab_pin.sym} 780 13310 0 0 {name=p1686 sig_type=std_logic lab=vss}
N 780 13280 780 13280 {lab=vss}
C {devices/lab_pin.sym} 780 13280 0 0 {name=p1687 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 13280 0 0 {name=mc32_55
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 13250 940 13250 {lab=w32_55}
C {devices/lab_pin.sym} 940 13250 0 0 {name=p1688 sig_type=std_logic lab=w32_55}
N 900 13280 900 13280 {lab=vcas}
C {devices/lab_pin.sym} 900 13280 1 0 {name=p1689 sig_type=std_logic lab=vcas}
N 940 13310 940 13310 {lab=n32_55}
C {devices/lab_pin.sym} 940 13310 0 0 {name=p1690 sig_type=std_logic lab=n32_55}
N 940 13280 940 13280 {lab=vss}
C {devices/lab_pin.sym} 940 13280 0 0 {name=p1691 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13240 0 0 {name=mo32_55
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13210 1100 13210 {lab=out}
C {devices/lab_pin.sym} 1100 13210 0 0 {name=p1692 sig_type=std_logic lab=out}
N 1060 13240 1060 13240 {lab=g32_55}
C {devices/lab_pin.sym} 1060 13240 1 0 {name=p1693 sig_type=std_logic lab=g32_55}
N 1100 13270 1100 13270 {lab=w32_55}
C {devices/lab_pin.sym} 1100 13270 0 0 {name=p1694 sig_type=std_logic lab=w32_55}
N 1100 13240 1100 13240 {lab=vss}
C {devices/lab_pin.sym} 1100 13240 0 0 {name=p1695 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13320 0 0 {name=md32_55
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13290 1100 13290 {lab=dump}
C {devices/lab_pin.sym} 1100 13290 0 0 {name=p1696 sig_type=std_logic lab=dump}
N 1060 13320 1060 13320 {lab=g32_55n}
C {devices/lab_pin.sym} 1060 13320 1 0 {name=p1697 sig_type=std_logic lab=g32_55n}
N 1100 13350 1100 13350 {lab=w32_55}
C {devices/lab_pin.sym} 1100 13350 0 0 {name=p1698 sig_type=std_logic lab=w32_55}
N 1100 13320 1100 13320 {lab=vss}
C {devices/lab_pin.sym} 1100 13320 0 0 {name=p1699 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 13520 0 0 {name=xa32_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 13500 140 13500 {lab=b56n}
C {devices/lab_pin.sym} 140 13500 0 0 {name=p1700 sig_type=std_logic lab=b56n}
N 140 13540 140 13540 {lab=ref_32}
C {devices/lab_pin.sym} 140 13540 0 0 {name=p1701 sig_type=std_logic lab=ref_32}
N 260 13520 260 13520 {lab=s32_56}
C {devices/lab_pin.sym} 260 13520 0 0 {name=p1702 sig_type=std_logic lab=s32_56}
C {sg13g2_buf_16.sym} 400 13520 0 0 {name=xb32_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 13520 360 13520 {lab=s32_56}
C {devices/lab_pin.sym} 360 13520 0 0 {name=p1703 sig_type=std_logic lab=s32_56}
N 440 13520 440 13520 {lab=g32_56}
C {devices/lab_pin.sym} 440 13520 0 0 {name=p1704 sig_type=std_logic lab=g32_56}
C {sg13g2_inv_16.sym} 560 13520 0 0 {name=xi32_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 13520 520 13520 {lab=g32_56}
C {devices/lab_pin.sym} 520 13520 0 0 {name=p1705 sig_type=std_logic lab=g32_56}
N 600 13520 600 13520 {lab=g32_56n}
C {devices/lab_pin.sym} 600 13520 0 0 {name=p1706 sig_type=std_logic lab=g32_56n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 13520 0 0 {name=ms32_56
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 13490 780 13490 {lab=n32_56}
C {devices/lab_pin.sym} 780 13490 0 0 {name=p1707 sig_type=std_logic lab=n32_56}
N 740 13520 740 13520 {lab=vg32}
C {devices/lab_pin.sym} 740 13520 1 0 {name=p1708 sig_type=std_logic lab=vg32}
N 780 13550 780 13550 {lab=vss}
C {devices/lab_pin.sym} 780 13550 0 0 {name=p1709 sig_type=std_logic lab=vss}
N 780 13520 780 13520 {lab=vss}
C {devices/lab_pin.sym} 780 13520 0 0 {name=p1710 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 13520 0 0 {name=mc32_56
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 13490 940 13490 {lab=w32_56}
C {devices/lab_pin.sym} 940 13490 0 0 {name=p1711 sig_type=std_logic lab=w32_56}
N 900 13520 900 13520 {lab=vcas}
C {devices/lab_pin.sym} 900 13520 1 0 {name=p1712 sig_type=std_logic lab=vcas}
N 940 13550 940 13550 {lab=n32_56}
C {devices/lab_pin.sym} 940 13550 0 0 {name=p1713 sig_type=std_logic lab=n32_56}
N 940 13520 940 13520 {lab=vss}
C {devices/lab_pin.sym} 940 13520 0 0 {name=p1714 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13480 0 0 {name=mo32_56
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13450 1100 13450 {lab=out}
C {devices/lab_pin.sym} 1100 13450 0 0 {name=p1715 sig_type=std_logic lab=out}
N 1060 13480 1060 13480 {lab=g32_56}
C {devices/lab_pin.sym} 1060 13480 1 0 {name=p1716 sig_type=std_logic lab=g32_56}
N 1100 13510 1100 13510 {lab=w32_56}
C {devices/lab_pin.sym} 1100 13510 0 0 {name=p1717 sig_type=std_logic lab=w32_56}
N 1100 13480 1100 13480 {lab=vss}
C {devices/lab_pin.sym} 1100 13480 0 0 {name=p1718 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13560 0 0 {name=md32_56
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13530 1100 13530 {lab=dump}
C {devices/lab_pin.sym} 1100 13530 0 0 {name=p1719 sig_type=std_logic lab=dump}
N 1060 13560 1060 13560 {lab=g32_56n}
C {devices/lab_pin.sym} 1060 13560 1 0 {name=p1720 sig_type=std_logic lab=g32_56n}
N 1100 13590 1100 13590 {lab=w32_56}
C {devices/lab_pin.sym} 1100 13590 0 0 {name=p1721 sig_type=std_logic lab=w32_56}
N 1100 13560 1100 13560 {lab=vss}
C {devices/lab_pin.sym} 1100 13560 0 0 {name=p1722 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 13760 0 0 {name=xa32_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 13740 140 13740 {lab=b57n}
C {devices/lab_pin.sym} 140 13740 0 0 {name=p1723 sig_type=std_logic lab=b57n}
N 140 13780 140 13780 {lab=ref_32}
C {devices/lab_pin.sym} 140 13780 0 0 {name=p1724 sig_type=std_logic lab=ref_32}
N 260 13760 260 13760 {lab=s32_57}
C {devices/lab_pin.sym} 260 13760 0 0 {name=p1725 sig_type=std_logic lab=s32_57}
C {sg13g2_buf_16.sym} 400 13760 0 0 {name=xb32_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 13760 360 13760 {lab=s32_57}
C {devices/lab_pin.sym} 360 13760 0 0 {name=p1726 sig_type=std_logic lab=s32_57}
N 440 13760 440 13760 {lab=g32_57}
C {devices/lab_pin.sym} 440 13760 0 0 {name=p1727 sig_type=std_logic lab=g32_57}
C {sg13g2_inv_16.sym} 560 13760 0 0 {name=xi32_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 13760 520 13760 {lab=g32_57}
C {devices/lab_pin.sym} 520 13760 0 0 {name=p1728 sig_type=std_logic lab=g32_57}
N 600 13760 600 13760 {lab=g32_57n}
C {devices/lab_pin.sym} 600 13760 0 0 {name=p1729 sig_type=std_logic lab=g32_57n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 13760 0 0 {name=ms32_57
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 13730 780 13730 {lab=n32_57}
C {devices/lab_pin.sym} 780 13730 0 0 {name=p1730 sig_type=std_logic lab=n32_57}
N 740 13760 740 13760 {lab=vg32}
C {devices/lab_pin.sym} 740 13760 1 0 {name=p1731 sig_type=std_logic lab=vg32}
N 780 13790 780 13790 {lab=vss}
C {devices/lab_pin.sym} 780 13790 0 0 {name=p1732 sig_type=std_logic lab=vss}
N 780 13760 780 13760 {lab=vss}
C {devices/lab_pin.sym} 780 13760 0 0 {name=p1733 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 13760 0 0 {name=mc32_57
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 13730 940 13730 {lab=w32_57}
C {devices/lab_pin.sym} 940 13730 0 0 {name=p1734 sig_type=std_logic lab=w32_57}
N 900 13760 900 13760 {lab=vcas}
C {devices/lab_pin.sym} 900 13760 1 0 {name=p1735 sig_type=std_logic lab=vcas}
N 940 13790 940 13790 {lab=n32_57}
C {devices/lab_pin.sym} 940 13790 0 0 {name=p1736 sig_type=std_logic lab=n32_57}
N 940 13760 940 13760 {lab=vss}
C {devices/lab_pin.sym} 940 13760 0 0 {name=p1737 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13720 0 0 {name=mo32_57
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13690 1100 13690 {lab=out}
C {devices/lab_pin.sym} 1100 13690 0 0 {name=p1738 sig_type=std_logic lab=out}
N 1060 13720 1060 13720 {lab=g32_57}
C {devices/lab_pin.sym} 1060 13720 1 0 {name=p1739 sig_type=std_logic lab=g32_57}
N 1100 13750 1100 13750 {lab=w32_57}
C {devices/lab_pin.sym} 1100 13750 0 0 {name=p1740 sig_type=std_logic lab=w32_57}
N 1100 13720 1100 13720 {lab=vss}
C {devices/lab_pin.sym} 1100 13720 0 0 {name=p1741 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13800 0 0 {name=md32_57
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13770 1100 13770 {lab=dump}
C {devices/lab_pin.sym} 1100 13770 0 0 {name=p1742 sig_type=std_logic lab=dump}
N 1060 13800 1060 13800 {lab=g32_57n}
C {devices/lab_pin.sym} 1060 13800 1 0 {name=p1743 sig_type=std_logic lab=g32_57n}
N 1100 13830 1100 13830 {lab=w32_57}
C {devices/lab_pin.sym} 1100 13830 0 0 {name=p1744 sig_type=std_logic lab=w32_57}
N 1100 13800 1100 13800 {lab=vss}
C {devices/lab_pin.sym} 1100 13800 0 0 {name=p1745 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 14000 0 0 {name=xa32_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 13980 140 13980 {lab=b58n}
C {devices/lab_pin.sym} 140 13980 0 0 {name=p1746 sig_type=std_logic lab=b58n}
N 140 14020 140 14020 {lab=ref_32}
C {devices/lab_pin.sym} 140 14020 0 0 {name=p1747 sig_type=std_logic lab=ref_32}
N 260 14000 260 14000 {lab=s32_58}
C {devices/lab_pin.sym} 260 14000 0 0 {name=p1748 sig_type=std_logic lab=s32_58}
C {sg13g2_buf_16.sym} 400 14000 0 0 {name=xb32_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 14000 360 14000 {lab=s32_58}
C {devices/lab_pin.sym} 360 14000 0 0 {name=p1749 sig_type=std_logic lab=s32_58}
N 440 14000 440 14000 {lab=g32_58}
C {devices/lab_pin.sym} 440 14000 0 0 {name=p1750 sig_type=std_logic lab=g32_58}
C {sg13g2_inv_16.sym} 560 14000 0 0 {name=xi32_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 14000 520 14000 {lab=g32_58}
C {devices/lab_pin.sym} 520 14000 0 0 {name=p1751 sig_type=std_logic lab=g32_58}
N 600 14000 600 14000 {lab=g32_58n}
C {devices/lab_pin.sym} 600 14000 0 0 {name=p1752 sig_type=std_logic lab=g32_58n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 14000 0 0 {name=ms32_58
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 13970 780 13970 {lab=n32_58}
C {devices/lab_pin.sym} 780 13970 0 0 {name=p1753 sig_type=std_logic lab=n32_58}
N 740 14000 740 14000 {lab=vg32}
C {devices/lab_pin.sym} 740 14000 1 0 {name=p1754 sig_type=std_logic lab=vg32}
N 780 14030 780 14030 {lab=vss}
C {devices/lab_pin.sym} 780 14030 0 0 {name=p1755 sig_type=std_logic lab=vss}
N 780 14000 780 14000 {lab=vss}
C {devices/lab_pin.sym} 780 14000 0 0 {name=p1756 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 14000 0 0 {name=mc32_58
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 13970 940 13970 {lab=w32_58}
C {devices/lab_pin.sym} 940 13970 0 0 {name=p1757 sig_type=std_logic lab=w32_58}
N 900 14000 900 14000 {lab=vcas}
C {devices/lab_pin.sym} 900 14000 1 0 {name=p1758 sig_type=std_logic lab=vcas}
N 940 14030 940 14030 {lab=n32_58}
C {devices/lab_pin.sym} 940 14030 0 0 {name=p1759 sig_type=std_logic lab=n32_58}
N 940 14000 940 14000 {lab=vss}
C {devices/lab_pin.sym} 940 14000 0 0 {name=p1760 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 13960 0 0 {name=mo32_58
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 13930 1100 13930 {lab=out}
C {devices/lab_pin.sym} 1100 13930 0 0 {name=p1761 sig_type=std_logic lab=out}
N 1060 13960 1060 13960 {lab=g32_58}
C {devices/lab_pin.sym} 1060 13960 1 0 {name=p1762 sig_type=std_logic lab=g32_58}
N 1100 13990 1100 13990 {lab=w32_58}
C {devices/lab_pin.sym} 1100 13990 0 0 {name=p1763 sig_type=std_logic lab=w32_58}
N 1100 13960 1100 13960 {lab=vss}
C {devices/lab_pin.sym} 1100 13960 0 0 {name=p1764 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14040 0 0 {name=md32_58
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14010 1100 14010 {lab=dump}
C {devices/lab_pin.sym} 1100 14010 0 0 {name=p1765 sig_type=std_logic lab=dump}
N 1060 14040 1060 14040 {lab=g32_58n}
C {devices/lab_pin.sym} 1060 14040 1 0 {name=p1766 sig_type=std_logic lab=g32_58n}
N 1100 14070 1100 14070 {lab=w32_58}
C {devices/lab_pin.sym} 1100 14070 0 0 {name=p1767 sig_type=std_logic lab=w32_58}
N 1100 14040 1100 14040 {lab=vss}
C {devices/lab_pin.sym} 1100 14040 0 0 {name=p1768 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 14240 0 0 {name=xa32_59 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 14220 140 14220 {lab=b59n}
C {devices/lab_pin.sym} 140 14220 0 0 {name=p1769 sig_type=std_logic lab=b59n}
N 140 14260 140 14260 {lab=ref_32}
C {devices/lab_pin.sym} 140 14260 0 0 {name=p1770 sig_type=std_logic lab=ref_32}
N 260 14240 260 14240 {lab=s32_59}
C {devices/lab_pin.sym} 260 14240 0 0 {name=p1771 sig_type=std_logic lab=s32_59}
C {sg13g2_buf_16.sym} 400 14240 0 0 {name=xb32_59 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 14240 360 14240 {lab=s32_59}
C {devices/lab_pin.sym} 360 14240 0 0 {name=p1772 sig_type=std_logic lab=s32_59}
N 440 14240 440 14240 {lab=g32_59}
C {devices/lab_pin.sym} 440 14240 0 0 {name=p1773 sig_type=std_logic lab=g32_59}
C {sg13g2_inv_16.sym} 560 14240 0 0 {name=xi32_59 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 14240 520 14240 {lab=g32_59}
C {devices/lab_pin.sym} 520 14240 0 0 {name=p1774 sig_type=std_logic lab=g32_59}
N 600 14240 600 14240 {lab=g32_59n}
C {devices/lab_pin.sym} 600 14240 0 0 {name=p1775 sig_type=std_logic lab=g32_59n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 14240 0 0 {name=ms32_59
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 14210 780 14210 {lab=n32_59}
C {devices/lab_pin.sym} 780 14210 0 0 {name=p1776 sig_type=std_logic lab=n32_59}
N 740 14240 740 14240 {lab=vg32}
C {devices/lab_pin.sym} 740 14240 1 0 {name=p1777 sig_type=std_logic lab=vg32}
N 780 14270 780 14270 {lab=vss}
C {devices/lab_pin.sym} 780 14270 0 0 {name=p1778 sig_type=std_logic lab=vss}
N 780 14240 780 14240 {lab=vss}
C {devices/lab_pin.sym} 780 14240 0 0 {name=p1779 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 14240 0 0 {name=mc32_59
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 14210 940 14210 {lab=w32_59}
C {devices/lab_pin.sym} 940 14210 0 0 {name=p1780 sig_type=std_logic lab=w32_59}
N 900 14240 900 14240 {lab=vcas}
C {devices/lab_pin.sym} 900 14240 1 0 {name=p1781 sig_type=std_logic lab=vcas}
N 940 14270 940 14270 {lab=n32_59}
C {devices/lab_pin.sym} 940 14270 0 0 {name=p1782 sig_type=std_logic lab=n32_59}
N 940 14240 940 14240 {lab=vss}
C {devices/lab_pin.sym} 940 14240 0 0 {name=p1783 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14200 0 0 {name=mo32_59
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14170 1100 14170 {lab=out}
C {devices/lab_pin.sym} 1100 14170 0 0 {name=p1784 sig_type=std_logic lab=out}
N 1060 14200 1060 14200 {lab=g32_59}
C {devices/lab_pin.sym} 1060 14200 1 0 {name=p1785 sig_type=std_logic lab=g32_59}
N 1100 14230 1100 14230 {lab=w32_59}
C {devices/lab_pin.sym} 1100 14230 0 0 {name=p1786 sig_type=std_logic lab=w32_59}
N 1100 14200 1100 14200 {lab=vss}
C {devices/lab_pin.sym} 1100 14200 0 0 {name=p1787 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14280 0 0 {name=md32_59
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14250 1100 14250 {lab=dump}
C {devices/lab_pin.sym} 1100 14250 0 0 {name=p1788 sig_type=std_logic lab=dump}
N 1060 14280 1060 14280 {lab=g32_59n}
C {devices/lab_pin.sym} 1060 14280 1 0 {name=p1789 sig_type=std_logic lab=g32_59n}
N 1100 14310 1100 14310 {lab=w32_59}
C {devices/lab_pin.sym} 1100 14310 0 0 {name=p1790 sig_type=std_logic lab=w32_59}
N 1100 14280 1100 14280 {lab=vss}
C {devices/lab_pin.sym} 1100 14280 0 0 {name=p1791 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 14480 0 0 {name=xa32_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 14460 140 14460 {lab=b60n}
C {devices/lab_pin.sym} 140 14460 0 0 {name=p1792 sig_type=std_logic lab=b60n}
N 140 14500 140 14500 {lab=ref_32}
C {devices/lab_pin.sym} 140 14500 0 0 {name=p1793 sig_type=std_logic lab=ref_32}
N 260 14480 260 14480 {lab=s32_60}
C {devices/lab_pin.sym} 260 14480 0 0 {name=p1794 sig_type=std_logic lab=s32_60}
C {sg13g2_buf_16.sym} 400 14480 0 0 {name=xb32_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 14480 360 14480 {lab=s32_60}
C {devices/lab_pin.sym} 360 14480 0 0 {name=p1795 sig_type=std_logic lab=s32_60}
N 440 14480 440 14480 {lab=g32_60}
C {devices/lab_pin.sym} 440 14480 0 0 {name=p1796 sig_type=std_logic lab=g32_60}
C {sg13g2_inv_16.sym} 560 14480 0 0 {name=xi32_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 14480 520 14480 {lab=g32_60}
C {devices/lab_pin.sym} 520 14480 0 0 {name=p1797 sig_type=std_logic lab=g32_60}
N 600 14480 600 14480 {lab=g32_60n}
C {devices/lab_pin.sym} 600 14480 0 0 {name=p1798 sig_type=std_logic lab=g32_60n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 14480 0 0 {name=ms32_60
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 14450 780 14450 {lab=n32_60}
C {devices/lab_pin.sym} 780 14450 0 0 {name=p1799 sig_type=std_logic lab=n32_60}
N 740 14480 740 14480 {lab=vg32}
C {devices/lab_pin.sym} 740 14480 1 0 {name=p1800 sig_type=std_logic lab=vg32}
N 780 14510 780 14510 {lab=vss}
C {devices/lab_pin.sym} 780 14510 0 0 {name=p1801 sig_type=std_logic lab=vss}
N 780 14480 780 14480 {lab=vss}
C {devices/lab_pin.sym} 780 14480 0 0 {name=p1802 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 14480 0 0 {name=mc32_60
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 14450 940 14450 {lab=w32_60}
C {devices/lab_pin.sym} 940 14450 0 0 {name=p1803 sig_type=std_logic lab=w32_60}
N 900 14480 900 14480 {lab=vcas}
C {devices/lab_pin.sym} 900 14480 1 0 {name=p1804 sig_type=std_logic lab=vcas}
N 940 14510 940 14510 {lab=n32_60}
C {devices/lab_pin.sym} 940 14510 0 0 {name=p1805 sig_type=std_logic lab=n32_60}
N 940 14480 940 14480 {lab=vss}
C {devices/lab_pin.sym} 940 14480 0 0 {name=p1806 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14440 0 0 {name=mo32_60
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14410 1100 14410 {lab=out}
C {devices/lab_pin.sym} 1100 14410 0 0 {name=p1807 sig_type=std_logic lab=out}
N 1060 14440 1060 14440 {lab=g32_60}
C {devices/lab_pin.sym} 1060 14440 1 0 {name=p1808 sig_type=std_logic lab=g32_60}
N 1100 14470 1100 14470 {lab=w32_60}
C {devices/lab_pin.sym} 1100 14470 0 0 {name=p1809 sig_type=std_logic lab=w32_60}
N 1100 14440 1100 14440 {lab=vss}
C {devices/lab_pin.sym} 1100 14440 0 0 {name=p1810 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14520 0 0 {name=md32_60
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14490 1100 14490 {lab=dump}
C {devices/lab_pin.sym} 1100 14490 0 0 {name=p1811 sig_type=std_logic lab=dump}
N 1060 14520 1060 14520 {lab=g32_60n}
C {devices/lab_pin.sym} 1060 14520 1 0 {name=p1812 sig_type=std_logic lab=g32_60n}
N 1100 14550 1100 14550 {lab=w32_60}
C {devices/lab_pin.sym} 1100 14550 0 0 {name=p1813 sig_type=std_logic lab=w32_60}
N 1100 14520 1100 14520 {lab=vss}
C {devices/lab_pin.sym} 1100 14520 0 0 {name=p1814 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 14720 0 0 {name=xa32_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 14700 140 14700 {lab=b61n}
C {devices/lab_pin.sym} 140 14700 0 0 {name=p1815 sig_type=std_logic lab=b61n}
N 140 14740 140 14740 {lab=ref_32}
C {devices/lab_pin.sym} 140 14740 0 0 {name=p1816 sig_type=std_logic lab=ref_32}
N 260 14720 260 14720 {lab=s32_61}
C {devices/lab_pin.sym} 260 14720 0 0 {name=p1817 sig_type=std_logic lab=s32_61}
C {sg13g2_buf_16.sym} 400 14720 0 0 {name=xb32_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 14720 360 14720 {lab=s32_61}
C {devices/lab_pin.sym} 360 14720 0 0 {name=p1818 sig_type=std_logic lab=s32_61}
N 440 14720 440 14720 {lab=g32_61}
C {devices/lab_pin.sym} 440 14720 0 0 {name=p1819 sig_type=std_logic lab=g32_61}
C {sg13g2_inv_16.sym} 560 14720 0 0 {name=xi32_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 14720 520 14720 {lab=g32_61}
C {devices/lab_pin.sym} 520 14720 0 0 {name=p1820 sig_type=std_logic lab=g32_61}
N 600 14720 600 14720 {lab=g32_61n}
C {devices/lab_pin.sym} 600 14720 0 0 {name=p1821 sig_type=std_logic lab=g32_61n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 14720 0 0 {name=ms32_61
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 14690 780 14690 {lab=n32_61}
C {devices/lab_pin.sym} 780 14690 0 0 {name=p1822 sig_type=std_logic lab=n32_61}
N 740 14720 740 14720 {lab=vg32}
C {devices/lab_pin.sym} 740 14720 1 0 {name=p1823 sig_type=std_logic lab=vg32}
N 780 14750 780 14750 {lab=vss}
C {devices/lab_pin.sym} 780 14750 0 0 {name=p1824 sig_type=std_logic lab=vss}
N 780 14720 780 14720 {lab=vss}
C {devices/lab_pin.sym} 780 14720 0 0 {name=p1825 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 14720 0 0 {name=mc32_61
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 14690 940 14690 {lab=w32_61}
C {devices/lab_pin.sym} 940 14690 0 0 {name=p1826 sig_type=std_logic lab=w32_61}
N 900 14720 900 14720 {lab=vcas}
C {devices/lab_pin.sym} 900 14720 1 0 {name=p1827 sig_type=std_logic lab=vcas}
N 940 14750 940 14750 {lab=n32_61}
C {devices/lab_pin.sym} 940 14750 0 0 {name=p1828 sig_type=std_logic lab=n32_61}
N 940 14720 940 14720 {lab=vss}
C {devices/lab_pin.sym} 940 14720 0 0 {name=p1829 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14680 0 0 {name=mo32_61
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14650 1100 14650 {lab=out}
C {devices/lab_pin.sym} 1100 14650 0 0 {name=p1830 sig_type=std_logic lab=out}
N 1060 14680 1060 14680 {lab=g32_61}
C {devices/lab_pin.sym} 1060 14680 1 0 {name=p1831 sig_type=std_logic lab=g32_61}
N 1100 14710 1100 14710 {lab=w32_61}
C {devices/lab_pin.sym} 1100 14710 0 0 {name=p1832 sig_type=std_logic lab=w32_61}
N 1100 14680 1100 14680 {lab=vss}
C {devices/lab_pin.sym} 1100 14680 0 0 {name=p1833 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14760 0 0 {name=md32_61
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14730 1100 14730 {lab=dump}
C {devices/lab_pin.sym} 1100 14730 0 0 {name=p1834 sig_type=std_logic lab=dump}
N 1060 14760 1060 14760 {lab=g32_61n}
C {devices/lab_pin.sym} 1060 14760 1 0 {name=p1835 sig_type=std_logic lab=g32_61n}
N 1100 14790 1100 14790 {lab=w32_61}
C {devices/lab_pin.sym} 1100 14790 0 0 {name=p1836 sig_type=std_logic lab=w32_61}
N 1100 14760 1100 14760 {lab=vss}
C {devices/lab_pin.sym} 1100 14760 0 0 {name=p1837 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 200 14960 0 0 {name=xa32_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 14940 140 14940 {lab=b62n}
C {devices/lab_pin.sym} 140 14940 0 0 {name=p1838 sig_type=std_logic lab=b62n}
N 140 14980 140 14980 {lab=ref_32}
C {devices/lab_pin.sym} 140 14980 0 0 {name=p1839 sig_type=std_logic lab=ref_32}
N 260 14960 260 14960 {lab=s32_62}
C {devices/lab_pin.sym} 260 14960 0 0 {name=p1840 sig_type=std_logic lab=s32_62}
C {sg13g2_buf_16.sym} 400 14960 0 0 {name=xb32_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 14960 360 14960 {lab=s32_62}
C {devices/lab_pin.sym} 360 14960 0 0 {name=p1841 sig_type=std_logic lab=s32_62}
N 440 14960 440 14960 {lab=g32_62}
C {devices/lab_pin.sym} 440 14960 0 0 {name=p1842 sig_type=std_logic lab=g32_62}
C {sg13g2_inv_16.sym} 560 14960 0 0 {name=xi32_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 14960 520 14960 {lab=g32_62}
C {devices/lab_pin.sym} 520 14960 0 0 {name=p1843 sig_type=std_logic lab=g32_62}
N 600 14960 600 14960 {lab=g32_62n}
C {devices/lab_pin.sym} 600 14960 0 0 {name=p1844 sig_type=std_logic lab=g32_62n}
C {sg13g2_pr/sg13_lv_nmos.sym} 760 14960 0 0 {name=ms32_62
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 780 14930 780 14930 {lab=n32_62}
C {devices/lab_pin.sym} 780 14930 0 0 {name=p1845 sig_type=std_logic lab=n32_62}
N 740 14960 740 14960 {lab=vg32}
C {devices/lab_pin.sym} 740 14960 1 0 {name=p1846 sig_type=std_logic lab=vg32}
N 780 14990 780 14990 {lab=vss}
C {devices/lab_pin.sym} 780 14990 0 0 {name=p1847 sig_type=std_logic lab=vss}
N 780 14960 780 14960 {lab=vss}
C {devices/lab_pin.sym} 780 14960 0 0 {name=p1848 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 920 14960 0 0 {name=mc32_62
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 940 14930 940 14930 {lab=w32_62}
C {devices/lab_pin.sym} 940 14930 0 0 {name=p1849 sig_type=std_logic lab=w32_62}
N 900 14960 900 14960 {lab=vcas}
C {devices/lab_pin.sym} 900 14960 1 0 {name=p1850 sig_type=std_logic lab=vcas}
N 940 14990 940 14990 {lab=n32_62}
C {devices/lab_pin.sym} 940 14990 0 0 {name=p1851 sig_type=std_logic lab=n32_62}
N 940 14960 940 14960 {lab=vss}
C {devices/lab_pin.sym} 940 14960 0 0 {name=p1852 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 14920 0 0 {name=mo32_62
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14890 1100 14890 {lab=out}
C {devices/lab_pin.sym} 1100 14890 0 0 {name=p1853 sig_type=std_logic lab=out}
N 1060 14920 1060 14920 {lab=g32_62}
C {devices/lab_pin.sym} 1060 14920 1 0 {name=p1854 sig_type=std_logic lab=g32_62}
N 1100 14950 1100 14950 {lab=w32_62}
C {devices/lab_pin.sym} 1100 14950 0 0 {name=p1855 sig_type=std_logic lab=w32_62}
N 1100 14920 1100 14920 {lab=vss}
C {devices/lab_pin.sym} 1100 14920 0 0 {name=p1856 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1080 15000 0 0 {name=md32_62
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1100 14970 1100 14970 {lab=dump}
C {devices/lab_pin.sym} 1100 14970 0 0 {name=p1857 sig_type=std_logic lab=dump}
N 1060 15000 1060 15000 {lab=g32_62n}
C {devices/lab_pin.sym} 1060 15000 1 0 {name=p1858 sig_type=std_logic lab=g32_62n}
N 1100 15030 1100 15030 {lab=w32_62}
C {devices/lab_pin.sym} 1100 15030 0 0 {name=p1859 sig_type=std_logic lab=w32_62}
N 1100 15000 1100 15000 {lab=vss}
C {devices/lab_pin.sym} 1100 15000 0 0 {name=p1860 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 80 0 0 {name=xa36_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 60 1340 60 {lab=b0n}
C {devices/lab_pin.sym} 1340 60 0 0 {name=p1861 sig_type=std_logic lab=b0n}
N 1340 100 1340 100 {lab=ref_36}
C {devices/lab_pin.sym} 1340 100 0 0 {name=p1862 sig_type=std_logic lab=ref_36}
N 1460 80 1460 80 {lab=s36_0}
C {devices/lab_pin.sym} 1460 80 0 0 {name=p1863 sig_type=std_logic lab=s36_0}
C {sg13g2_buf_16.sym} 1600 80 0 0 {name=xb36_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 80 1560 80 {lab=s36_0}
C {devices/lab_pin.sym} 1560 80 0 0 {name=p1864 sig_type=std_logic lab=s36_0}
N 1640 80 1640 80 {lab=g36_0}
C {devices/lab_pin.sym} 1640 80 0 0 {name=p1865 sig_type=std_logic lab=g36_0}
C {sg13g2_inv_16.sym} 1760 80 0 0 {name=xi36_0 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 80 1720 80 {lab=g36_0}
C {devices/lab_pin.sym} 1720 80 0 0 {name=p1866 sig_type=std_logic lab=g36_0}
N 1800 80 1800 80 {lab=g36_0n}
C {devices/lab_pin.sym} 1800 80 0 0 {name=p1867 sig_type=std_logic lab=g36_0n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 80 0 0 {name=ms36_0
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 50 1980 50 {lab=n36_0}
C {devices/lab_pin.sym} 1980 50 0 0 {name=p1868 sig_type=std_logic lab=n36_0}
N 1940 80 1940 80 {lab=vg36}
C {devices/lab_pin.sym} 1940 80 1 0 {name=p1869 sig_type=std_logic lab=vg36}
N 1980 110 1980 110 {lab=vss}
C {devices/lab_pin.sym} 1980 110 0 0 {name=p1870 sig_type=std_logic lab=vss}
N 1980 80 1980 80 {lab=vss}
C {devices/lab_pin.sym} 1980 80 0 0 {name=p1871 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 80 0 0 {name=mc36_0
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 50 2140 50 {lab=w36_0}
C {devices/lab_pin.sym} 2140 50 0 0 {name=p1872 sig_type=std_logic lab=w36_0}
N 2100 80 2100 80 {lab=vcas}
C {devices/lab_pin.sym} 2100 80 1 0 {name=p1873 sig_type=std_logic lab=vcas}
N 2140 110 2140 110 {lab=n36_0}
C {devices/lab_pin.sym} 2140 110 0 0 {name=p1874 sig_type=std_logic lab=n36_0}
N 2140 80 2140 80 {lab=vss}
C {devices/lab_pin.sym} 2140 80 0 0 {name=p1875 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 40 0 0 {name=mo36_0
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10 2300 10 {lab=out}
C {devices/lab_pin.sym} 2300 10 0 0 {name=p1876 sig_type=std_logic lab=out}
N 2260 40 2260 40 {lab=g36_0}
C {devices/lab_pin.sym} 2260 40 1 0 {name=p1877 sig_type=std_logic lab=g36_0}
N 2300 70 2300 70 {lab=w36_0}
C {devices/lab_pin.sym} 2300 70 0 0 {name=p1878 sig_type=std_logic lab=w36_0}
N 2300 40 2300 40 {lab=vss}
C {devices/lab_pin.sym} 2300 40 0 0 {name=p1879 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 120 0 0 {name=md36_0
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 90 2300 90 {lab=dump}
C {devices/lab_pin.sym} 2300 90 0 0 {name=p1880 sig_type=std_logic lab=dump}
N 2260 120 2260 120 {lab=g36_0n}
C {devices/lab_pin.sym} 2260 120 1 0 {name=p1881 sig_type=std_logic lab=g36_0n}
N 2300 150 2300 150 {lab=w36_0}
C {devices/lab_pin.sym} 2300 150 0 0 {name=p1882 sig_type=std_logic lab=w36_0}
N 2300 120 2300 120 {lab=vss}
C {devices/lab_pin.sym} 2300 120 0 0 {name=p1883 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 320 0 0 {name=xa36_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 300 1340 300 {lab=b1n}
C {devices/lab_pin.sym} 1340 300 0 0 {name=p1884 sig_type=std_logic lab=b1n}
N 1340 340 1340 340 {lab=ref_36}
C {devices/lab_pin.sym} 1340 340 0 0 {name=p1885 sig_type=std_logic lab=ref_36}
N 1460 320 1460 320 {lab=s36_1}
C {devices/lab_pin.sym} 1460 320 0 0 {name=p1886 sig_type=std_logic lab=s36_1}
C {sg13g2_buf_16.sym} 1600 320 0 0 {name=xb36_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 320 1560 320 {lab=s36_1}
C {devices/lab_pin.sym} 1560 320 0 0 {name=p1887 sig_type=std_logic lab=s36_1}
N 1640 320 1640 320 {lab=g36_1}
C {devices/lab_pin.sym} 1640 320 0 0 {name=p1888 sig_type=std_logic lab=g36_1}
C {sg13g2_inv_16.sym} 1760 320 0 0 {name=xi36_1 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 320 1720 320 {lab=g36_1}
C {devices/lab_pin.sym} 1720 320 0 0 {name=p1889 sig_type=std_logic lab=g36_1}
N 1800 320 1800 320 {lab=g36_1n}
C {devices/lab_pin.sym} 1800 320 0 0 {name=p1890 sig_type=std_logic lab=g36_1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 320 0 0 {name=ms36_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 290 1980 290 {lab=n36_1}
C {devices/lab_pin.sym} 1980 290 0 0 {name=p1891 sig_type=std_logic lab=n36_1}
N 1940 320 1940 320 {lab=vg36}
C {devices/lab_pin.sym} 1940 320 1 0 {name=p1892 sig_type=std_logic lab=vg36}
N 1980 350 1980 350 {lab=vss}
C {devices/lab_pin.sym} 1980 350 0 0 {name=p1893 sig_type=std_logic lab=vss}
N 1980 320 1980 320 {lab=vss}
C {devices/lab_pin.sym} 1980 320 0 0 {name=p1894 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 320 0 0 {name=mc36_1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 290 2140 290 {lab=w36_1}
C {devices/lab_pin.sym} 2140 290 0 0 {name=p1895 sig_type=std_logic lab=w36_1}
N 2100 320 2100 320 {lab=vcas}
C {devices/lab_pin.sym} 2100 320 1 0 {name=p1896 sig_type=std_logic lab=vcas}
N 2140 350 2140 350 {lab=n36_1}
C {devices/lab_pin.sym} 2140 350 0 0 {name=p1897 sig_type=std_logic lab=n36_1}
N 2140 320 2140 320 {lab=vss}
C {devices/lab_pin.sym} 2140 320 0 0 {name=p1898 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 280 0 0 {name=mo36_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 250 2300 250 {lab=out}
C {devices/lab_pin.sym} 2300 250 0 0 {name=p1899 sig_type=std_logic lab=out}
N 2260 280 2260 280 {lab=g36_1}
C {devices/lab_pin.sym} 2260 280 1 0 {name=p1900 sig_type=std_logic lab=g36_1}
N 2300 310 2300 310 {lab=w36_1}
C {devices/lab_pin.sym} 2300 310 0 0 {name=p1901 sig_type=std_logic lab=w36_1}
N 2300 280 2300 280 {lab=vss}
C {devices/lab_pin.sym} 2300 280 0 0 {name=p1902 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 360 0 0 {name=md36_1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 330 2300 330 {lab=dump}
C {devices/lab_pin.sym} 2300 330 0 0 {name=p1903 sig_type=std_logic lab=dump}
N 2260 360 2260 360 {lab=g36_1n}
C {devices/lab_pin.sym} 2260 360 1 0 {name=p1904 sig_type=std_logic lab=g36_1n}
N 2300 390 2300 390 {lab=w36_1}
C {devices/lab_pin.sym} 2300 390 0 0 {name=p1905 sig_type=std_logic lab=w36_1}
N 2300 360 2300 360 {lab=vss}
C {devices/lab_pin.sym} 2300 360 0 0 {name=p1906 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 560 0 0 {name=xa36_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 540 1340 540 {lab=b2n}
C {devices/lab_pin.sym} 1340 540 0 0 {name=p1907 sig_type=std_logic lab=b2n}
N 1340 580 1340 580 {lab=ref_36}
C {devices/lab_pin.sym} 1340 580 0 0 {name=p1908 sig_type=std_logic lab=ref_36}
N 1460 560 1460 560 {lab=s36_2}
C {devices/lab_pin.sym} 1460 560 0 0 {name=p1909 sig_type=std_logic lab=s36_2}
C {sg13g2_buf_16.sym} 1600 560 0 0 {name=xb36_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 560 1560 560 {lab=s36_2}
C {devices/lab_pin.sym} 1560 560 0 0 {name=p1910 sig_type=std_logic lab=s36_2}
N 1640 560 1640 560 {lab=g36_2}
C {devices/lab_pin.sym} 1640 560 0 0 {name=p1911 sig_type=std_logic lab=g36_2}
C {sg13g2_inv_16.sym} 1760 560 0 0 {name=xi36_2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 560 1720 560 {lab=g36_2}
C {devices/lab_pin.sym} 1720 560 0 0 {name=p1912 sig_type=std_logic lab=g36_2}
N 1800 560 1800 560 {lab=g36_2n}
C {devices/lab_pin.sym} 1800 560 0 0 {name=p1913 sig_type=std_logic lab=g36_2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 560 0 0 {name=ms36_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 530 1980 530 {lab=n36_2}
C {devices/lab_pin.sym} 1980 530 0 0 {name=p1914 sig_type=std_logic lab=n36_2}
N 1940 560 1940 560 {lab=vg36}
C {devices/lab_pin.sym} 1940 560 1 0 {name=p1915 sig_type=std_logic lab=vg36}
N 1980 590 1980 590 {lab=vss}
C {devices/lab_pin.sym} 1980 590 0 0 {name=p1916 sig_type=std_logic lab=vss}
N 1980 560 1980 560 {lab=vss}
C {devices/lab_pin.sym} 1980 560 0 0 {name=p1917 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 560 0 0 {name=mc36_2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 530 2140 530 {lab=w36_2}
C {devices/lab_pin.sym} 2140 530 0 0 {name=p1918 sig_type=std_logic lab=w36_2}
N 2100 560 2100 560 {lab=vcas}
C {devices/lab_pin.sym} 2100 560 1 0 {name=p1919 sig_type=std_logic lab=vcas}
N 2140 590 2140 590 {lab=n36_2}
C {devices/lab_pin.sym} 2140 590 0 0 {name=p1920 sig_type=std_logic lab=n36_2}
N 2140 560 2140 560 {lab=vss}
C {devices/lab_pin.sym} 2140 560 0 0 {name=p1921 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 520 0 0 {name=mo36_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 490 2300 490 {lab=out}
C {devices/lab_pin.sym} 2300 490 0 0 {name=p1922 sig_type=std_logic lab=out}
N 2260 520 2260 520 {lab=g36_2}
C {devices/lab_pin.sym} 2260 520 1 0 {name=p1923 sig_type=std_logic lab=g36_2}
N 2300 550 2300 550 {lab=w36_2}
C {devices/lab_pin.sym} 2300 550 0 0 {name=p1924 sig_type=std_logic lab=w36_2}
N 2300 520 2300 520 {lab=vss}
C {devices/lab_pin.sym} 2300 520 0 0 {name=p1925 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 600 0 0 {name=md36_2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 570 2300 570 {lab=dump}
C {devices/lab_pin.sym} 2300 570 0 0 {name=p1926 sig_type=std_logic lab=dump}
N 2260 600 2260 600 {lab=g36_2n}
C {devices/lab_pin.sym} 2260 600 1 0 {name=p1927 sig_type=std_logic lab=g36_2n}
N 2300 630 2300 630 {lab=w36_2}
C {devices/lab_pin.sym} 2300 630 0 0 {name=p1928 sig_type=std_logic lab=w36_2}
N 2300 600 2300 600 {lab=vss}
C {devices/lab_pin.sym} 2300 600 0 0 {name=p1929 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 800 0 0 {name=xa36_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 780 1340 780 {lab=b3n}
C {devices/lab_pin.sym} 1340 780 0 0 {name=p1930 sig_type=std_logic lab=b3n}
N 1340 820 1340 820 {lab=ref_36}
C {devices/lab_pin.sym} 1340 820 0 0 {name=p1931 sig_type=std_logic lab=ref_36}
N 1460 800 1460 800 {lab=s36_3}
C {devices/lab_pin.sym} 1460 800 0 0 {name=p1932 sig_type=std_logic lab=s36_3}
C {sg13g2_buf_16.sym} 1600 800 0 0 {name=xb36_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 800 1560 800 {lab=s36_3}
C {devices/lab_pin.sym} 1560 800 0 0 {name=p1933 sig_type=std_logic lab=s36_3}
N 1640 800 1640 800 {lab=g36_3}
C {devices/lab_pin.sym} 1640 800 0 0 {name=p1934 sig_type=std_logic lab=g36_3}
C {sg13g2_inv_16.sym} 1760 800 0 0 {name=xi36_3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 800 1720 800 {lab=g36_3}
C {devices/lab_pin.sym} 1720 800 0 0 {name=p1935 sig_type=std_logic lab=g36_3}
N 1800 800 1800 800 {lab=g36_3n}
C {devices/lab_pin.sym} 1800 800 0 0 {name=p1936 sig_type=std_logic lab=g36_3n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 800 0 0 {name=ms36_3
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 770 1980 770 {lab=n36_3}
C {devices/lab_pin.sym} 1980 770 0 0 {name=p1937 sig_type=std_logic lab=n36_3}
N 1940 800 1940 800 {lab=vg36}
C {devices/lab_pin.sym} 1940 800 1 0 {name=p1938 sig_type=std_logic lab=vg36}
N 1980 830 1980 830 {lab=vss}
C {devices/lab_pin.sym} 1980 830 0 0 {name=p1939 sig_type=std_logic lab=vss}
N 1980 800 1980 800 {lab=vss}
C {devices/lab_pin.sym} 1980 800 0 0 {name=p1940 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 800 0 0 {name=mc36_3
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 770 2140 770 {lab=w36_3}
C {devices/lab_pin.sym} 2140 770 0 0 {name=p1941 sig_type=std_logic lab=w36_3}
N 2100 800 2100 800 {lab=vcas}
C {devices/lab_pin.sym} 2100 800 1 0 {name=p1942 sig_type=std_logic lab=vcas}
N 2140 830 2140 830 {lab=n36_3}
C {devices/lab_pin.sym} 2140 830 0 0 {name=p1943 sig_type=std_logic lab=n36_3}
N 2140 800 2140 800 {lab=vss}
C {devices/lab_pin.sym} 2140 800 0 0 {name=p1944 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 760 0 0 {name=mo36_3
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 730 2300 730 {lab=out}
C {devices/lab_pin.sym} 2300 730 0 0 {name=p1945 sig_type=std_logic lab=out}
N 2260 760 2260 760 {lab=g36_3}
C {devices/lab_pin.sym} 2260 760 1 0 {name=p1946 sig_type=std_logic lab=g36_3}
N 2300 790 2300 790 {lab=w36_3}
C {devices/lab_pin.sym} 2300 790 0 0 {name=p1947 sig_type=std_logic lab=w36_3}
N 2300 760 2300 760 {lab=vss}
C {devices/lab_pin.sym} 2300 760 0 0 {name=p1948 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 840 0 0 {name=md36_3
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 810 2300 810 {lab=dump}
C {devices/lab_pin.sym} 2300 810 0 0 {name=p1949 sig_type=std_logic lab=dump}
N 2260 840 2260 840 {lab=g36_3n}
C {devices/lab_pin.sym} 2260 840 1 0 {name=p1950 sig_type=std_logic lab=g36_3n}
N 2300 870 2300 870 {lab=w36_3}
C {devices/lab_pin.sym} 2300 870 0 0 {name=p1951 sig_type=std_logic lab=w36_3}
N 2300 840 2300 840 {lab=vss}
C {devices/lab_pin.sym} 2300 840 0 0 {name=p1952 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 1040 0 0 {name=xa36_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1020 1340 1020 {lab=b4n}
C {devices/lab_pin.sym} 1340 1020 0 0 {name=p1953 sig_type=std_logic lab=b4n}
N 1340 1060 1340 1060 {lab=ref_36}
C {devices/lab_pin.sym} 1340 1060 0 0 {name=p1954 sig_type=std_logic lab=ref_36}
N 1460 1040 1460 1040 {lab=s36_4}
C {devices/lab_pin.sym} 1460 1040 0 0 {name=p1955 sig_type=std_logic lab=s36_4}
C {sg13g2_buf_16.sym} 1600 1040 0 0 {name=xb36_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 1040 1560 1040 {lab=s36_4}
C {devices/lab_pin.sym} 1560 1040 0 0 {name=p1956 sig_type=std_logic lab=s36_4}
N 1640 1040 1640 1040 {lab=g36_4}
C {devices/lab_pin.sym} 1640 1040 0 0 {name=p1957 sig_type=std_logic lab=g36_4}
C {sg13g2_inv_16.sym} 1760 1040 0 0 {name=xi36_4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 1040 1720 1040 {lab=g36_4}
C {devices/lab_pin.sym} 1720 1040 0 0 {name=p1958 sig_type=std_logic lab=g36_4}
N 1800 1040 1800 1040 {lab=g36_4n}
C {devices/lab_pin.sym} 1800 1040 0 0 {name=p1959 sig_type=std_logic lab=g36_4n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 1040 0 0 {name=ms36_4
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 1010 1980 1010 {lab=n36_4}
C {devices/lab_pin.sym} 1980 1010 0 0 {name=p1960 sig_type=std_logic lab=n36_4}
N 1940 1040 1940 1040 {lab=vg36}
C {devices/lab_pin.sym} 1940 1040 1 0 {name=p1961 sig_type=std_logic lab=vg36}
N 1980 1070 1980 1070 {lab=vss}
C {devices/lab_pin.sym} 1980 1070 0 0 {name=p1962 sig_type=std_logic lab=vss}
N 1980 1040 1980 1040 {lab=vss}
C {devices/lab_pin.sym} 1980 1040 0 0 {name=p1963 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 1040 0 0 {name=mc36_4
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 1010 2140 1010 {lab=w36_4}
C {devices/lab_pin.sym} 2140 1010 0 0 {name=p1964 sig_type=std_logic lab=w36_4}
N 2100 1040 2100 1040 {lab=vcas}
C {devices/lab_pin.sym} 2100 1040 1 0 {name=p1965 sig_type=std_logic lab=vcas}
N 2140 1070 2140 1070 {lab=n36_4}
C {devices/lab_pin.sym} 2140 1070 0 0 {name=p1966 sig_type=std_logic lab=n36_4}
N 2140 1040 2140 1040 {lab=vss}
C {devices/lab_pin.sym} 2140 1040 0 0 {name=p1967 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1000 0 0 {name=mo36_4
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 970 2300 970 {lab=out}
C {devices/lab_pin.sym} 2300 970 0 0 {name=p1968 sig_type=std_logic lab=out}
N 2260 1000 2260 1000 {lab=g36_4}
C {devices/lab_pin.sym} 2260 1000 1 0 {name=p1969 sig_type=std_logic lab=g36_4}
N 2300 1030 2300 1030 {lab=w36_4}
C {devices/lab_pin.sym} 2300 1030 0 0 {name=p1970 sig_type=std_logic lab=w36_4}
N 2300 1000 2300 1000 {lab=vss}
C {devices/lab_pin.sym} 2300 1000 0 0 {name=p1971 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1080 0 0 {name=md36_4
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1050 2300 1050 {lab=dump}
C {devices/lab_pin.sym} 2300 1050 0 0 {name=p1972 sig_type=std_logic lab=dump}
N 2260 1080 2260 1080 {lab=g36_4n}
C {devices/lab_pin.sym} 2260 1080 1 0 {name=p1973 sig_type=std_logic lab=g36_4n}
N 2300 1110 2300 1110 {lab=w36_4}
C {devices/lab_pin.sym} 2300 1110 0 0 {name=p1974 sig_type=std_logic lab=w36_4}
N 2300 1080 2300 1080 {lab=vss}
C {devices/lab_pin.sym} 2300 1080 0 0 {name=p1975 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 1280 0 0 {name=xa36_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1260 1340 1260 {lab=b5n}
C {devices/lab_pin.sym} 1340 1260 0 0 {name=p1976 sig_type=std_logic lab=b5n}
N 1340 1300 1340 1300 {lab=ref_36}
C {devices/lab_pin.sym} 1340 1300 0 0 {name=p1977 sig_type=std_logic lab=ref_36}
N 1460 1280 1460 1280 {lab=s36_5}
C {devices/lab_pin.sym} 1460 1280 0 0 {name=p1978 sig_type=std_logic lab=s36_5}
C {sg13g2_buf_16.sym} 1600 1280 0 0 {name=xb36_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 1280 1560 1280 {lab=s36_5}
C {devices/lab_pin.sym} 1560 1280 0 0 {name=p1979 sig_type=std_logic lab=s36_5}
N 1640 1280 1640 1280 {lab=g36_5}
C {devices/lab_pin.sym} 1640 1280 0 0 {name=p1980 sig_type=std_logic lab=g36_5}
C {sg13g2_inv_16.sym} 1760 1280 0 0 {name=xi36_5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 1280 1720 1280 {lab=g36_5}
C {devices/lab_pin.sym} 1720 1280 0 0 {name=p1981 sig_type=std_logic lab=g36_5}
N 1800 1280 1800 1280 {lab=g36_5n}
C {devices/lab_pin.sym} 1800 1280 0 0 {name=p1982 sig_type=std_logic lab=g36_5n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 1280 0 0 {name=ms36_5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 1250 1980 1250 {lab=n36_5}
C {devices/lab_pin.sym} 1980 1250 0 0 {name=p1983 sig_type=std_logic lab=n36_5}
N 1940 1280 1940 1280 {lab=vg36}
C {devices/lab_pin.sym} 1940 1280 1 0 {name=p1984 sig_type=std_logic lab=vg36}
N 1980 1310 1980 1310 {lab=vss}
C {devices/lab_pin.sym} 1980 1310 0 0 {name=p1985 sig_type=std_logic lab=vss}
N 1980 1280 1980 1280 {lab=vss}
C {devices/lab_pin.sym} 1980 1280 0 0 {name=p1986 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 1280 0 0 {name=mc36_5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 1250 2140 1250 {lab=w36_5}
C {devices/lab_pin.sym} 2140 1250 0 0 {name=p1987 sig_type=std_logic lab=w36_5}
N 2100 1280 2100 1280 {lab=vcas}
C {devices/lab_pin.sym} 2100 1280 1 0 {name=p1988 sig_type=std_logic lab=vcas}
N 2140 1310 2140 1310 {lab=n36_5}
C {devices/lab_pin.sym} 2140 1310 0 0 {name=p1989 sig_type=std_logic lab=n36_5}
N 2140 1280 2140 1280 {lab=vss}
C {devices/lab_pin.sym} 2140 1280 0 0 {name=p1990 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1240 0 0 {name=mo36_5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1210 2300 1210 {lab=out}
C {devices/lab_pin.sym} 2300 1210 0 0 {name=p1991 sig_type=std_logic lab=out}
N 2260 1240 2260 1240 {lab=g36_5}
C {devices/lab_pin.sym} 2260 1240 1 0 {name=p1992 sig_type=std_logic lab=g36_5}
N 2300 1270 2300 1270 {lab=w36_5}
C {devices/lab_pin.sym} 2300 1270 0 0 {name=p1993 sig_type=std_logic lab=w36_5}
N 2300 1240 2300 1240 {lab=vss}
C {devices/lab_pin.sym} 2300 1240 0 0 {name=p1994 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1320 0 0 {name=md36_5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1290 2300 1290 {lab=dump}
C {devices/lab_pin.sym} 2300 1290 0 0 {name=p1995 sig_type=std_logic lab=dump}
N 2260 1320 2260 1320 {lab=g36_5n}
C {devices/lab_pin.sym} 2260 1320 1 0 {name=p1996 sig_type=std_logic lab=g36_5n}
N 2300 1350 2300 1350 {lab=w36_5}
C {devices/lab_pin.sym} 2300 1350 0 0 {name=p1997 sig_type=std_logic lab=w36_5}
N 2300 1320 2300 1320 {lab=vss}
C {devices/lab_pin.sym} 2300 1320 0 0 {name=p1998 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 1520 0 0 {name=xa36_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1500 1340 1500 {lab=b6n}
C {devices/lab_pin.sym} 1340 1500 0 0 {name=p1999 sig_type=std_logic lab=b6n}
N 1340 1540 1340 1540 {lab=ref_36}
C {devices/lab_pin.sym} 1340 1540 0 0 {name=p2000 sig_type=std_logic lab=ref_36}
N 1460 1520 1460 1520 {lab=s36_6}
C {devices/lab_pin.sym} 1460 1520 0 0 {name=p2001 sig_type=std_logic lab=s36_6}
C {sg13g2_buf_16.sym} 1600 1520 0 0 {name=xb36_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 1520 1560 1520 {lab=s36_6}
C {devices/lab_pin.sym} 1560 1520 0 0 {name=p2002 sig_type=std_logic lab=s36_6}
N 1640 1520 1640 1520 {lab=g36_6}
C {devices/lab_pin.sym} 1640 1520 0 0 {name=p2003 sig_type=std_logic lab=g36_6}
C {sg13g2_inv_16.sym} 1760 1520 0 0 {name=xi36_6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 1520 1720 1520 {lab=g36_6}
C {devices/lab_pin.sym} 1720 1520 0 0 {name=p2004 sig_type=std_logic lab=g36_6}
N 1800 1520 1800 1520 {lab=g36_6n}
C {devices/lab_pin.sym} 1800 1520 0 0 {name=p2005 sig_type=std_logic lab=g36_6n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 1520 0 0 {name=ms36_6
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 1490 1980 1490 {lab=n36_6}
C {devices/lab_pin.sym} 1980 1490 0 0 {name=p2006 sig_type=std_logic lab=n36_6}
N 1940 1520 1940 1520 {lab=vg36}
C {devices/lab_pin.sym} 1940 1520 1 0 {name=p2007 sig_type=std_logic lab=vg36}
N 1980 1550 1980 1550 {lab=vss}
C {devices/lab_pin.sym} 1980 1550 0 0 {name=p2008 sig_type=std_logic lab=vss}
N 1980 1520 1980 1520 {lab=vss}
C {devices/lab_pin.sym} 1980 1520 0 0 {name=p2009 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 1520 0 0 {name=mc36_6
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 1490 2140 1490 {lab=w36_6}
C {devices/lab_pin.sym} 2140 1490 0 0 {name=p2010 sig_type=std_logic lab=w36_6}
N 2100 1520 2100 1520 {lab=vcas}
C {devices/lab_pin.sym} 2100 1520 1 0 {name=p2011 sig_type=std_logic lab=vcas}
N 2140 1550 2140 1550 {lab=n36_6}
C {devices/lab_pin.sym} 2140 1550 0 0 {name=p2012 sig_type=std_logic lab=n36_6}
N 2140 1520 2140 1520 {lab=vss}
C {devices/lab_pin.sym} 2140 1520 0 0 {name=p2013 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1480 0 0 {name=mo36_6
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1450 2300 1450 {lab=out}
C {devices/lab_pin.sym} 2300 1450 0 0 {name=p2014 sig_type=std_logic lab=out}
N 2260 1480 2260 1480 {lab=g36_6}
C {devices/lab_pin.sym} 2260 1480 1 0 {name=p2015 sig_type=std_logic lab=g36_6}
N 2300 1510 2300 1510 {lab=w36_6}
C {devices/lab_pin.sym} 2300 1510 0 0 {name=p2016 sig_type=std_logic lab=w36_6}
N 2300 1480 2300 1480 {lab=vss}
C {devices/lab_pin.sym} 2300 1480 0 0 {name=p2017 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1560 0 0 {name=md36_6
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1530 2300 1530 {lab=dump}
C {devices/lab_pin.sym} 2300 1530 0 0 {name=p2018 sig_type=std_logic lab=dump}
N 2260 1560 2260 1560 {lab=g36_6n}
C {devices/lab_pin.sym} 2260 1560 1 0 {name=p2019 sig_type=std_logic lab=g36_6n}
N 2300 1590 2300 1590 {lab=w36_6}
C {devices/lab_pin.sym} 2300 1590 0 0 {name=p2020 sig_type=std_logic lab=w36_6}
N 2300 1560 2300 1560 {lab=vss}
C {devices/lab_pin.sym} 2300 1560 0 0 {name=p2021 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 1760 0 0 {name=xa36_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1740 1340 1740 {lab=b7n}
C {devices/lab_pin.sym} 1340 1740 0 0 {name=p2022 sig_type=std_logic lab=b7n}
N 1340 1780 1340 1780 {lab=ref_36}
C {devices/lab_pin.sym} 1340 1780 0 0 {name=p2023 sig_type=std_logic lab=ref_36}
N 1460 1760 1460 1760 {lab=s36_7}
C {devices/lab_pin.sym} 1460 1760 0 0 {name=p2024 sig_type=std_logic lab=s36_7}
C {sg13g2_buf_16.sym} 1600 1760 0 0 {name=xb36_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 1760 1560 1760 {lab=s36_7}
C {devices/lab_pin.sym} 1560 1760 0 0 {name=p2025 sig_type=std_logic lab=s36_7}
N 1640 1760 1640 1760 {lab=g36_7}
C {devices/lab_pin.sym} 1640 1760 0 0 {name=p2026 sig_type=std_logic lab=g36_7}
C {sg13g2_inv_16.sym} 1760 1760 0 0 {name=xi36_7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 1760 1720 1760 {lab=g36_7}
C {devices/lab_pin.sym} 1720 1760 0 0 {name=p2027 sig_type=std_logic lab=g36_7}
N 1800 1760 1800 1760 {lab=g36_7n}
C {devices/lab_pin.sym} 1800 1760 0 0 {name=p2028 sig_type=std_logic lab=g36_7n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 1760 0 0 {name=ms36_7
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 1730 1980 1730 {lab=n36_7}
C {devices/lab_pin.sym} 1980 1730 0 0 {name=p2029 sig_type=std_logic lab=n36_7}
N 1940 1760 1940 1760 {lab=vg36}
C {devices/lab_pin.sym} 1940 1760 1 0 {name=p2030 sig_type=std_logic lab=vg36}
N 1980 1790 1980 1790 {lab=vss}
C {devices/lab_pin.sym} 1980 1790 0 0 {name=p2031 sig_type=std_logic lab=vss}
N 1980 1760 1980 1760 {lab=vss}
C {devices/lab_pin.sym} 1980 1760 0 0 {name=p2032 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 1760 0 0 {name=mc36_7
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 1730 2140 1730 {lab=w36_7}
C {devices/lab_pin.sym} 2140 1730 0 0 {name=p2033 sig_type=std_logic lab=w36_7}
N 2100 1760 2100 1760 {lab=vcas}
C {devices/lab_pin.sym} 2100 1760 1 0 {name=p2034 sig_type=std_logic lab=vcas}
N 2140 1790 2140 1790 {lab=n36_7}
C {devices/lab_pin.sym} 2140 1790 0 0 {name=p2035 sig_type=std_logic lab=n36_7}
N 2140 1760 2140 1760 {lab=vss}
C {devices/lab_pin.sym} 2140 1760 0 0 {name=p2036 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1720 0 0 {name=mo36_7
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1690 2300 1690 {lab=out}
C {devices/lab_pin.sym} 2300 1690 0 0 {name=p2037 sig_type=std_logic lab=out}
N 2260 1720 2260 1720 {lab=g36_7}
C {devices/lab_pin.sym} 2260 1720 1 0 {name=p2038 sig_type=std_logic lab=g36_7}
N 2300 1750 2300 1750 {lab=w36_7}
C {devices/lab_pin.sym} 2300 1750 0 0 {name=p2039 sig_type=std_logic lab=w36_7}
N 2300 1720 2300 1720 {lab=vss}
C {devices/lab_pin.sym} 2300 1720 0 0 {name=p2040 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1800 0 0 {name=md36_7
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1770 2300 1770 {lab=dump}
C {devices/lab_pin.sym} 2300 1770 0 0 {name=p2041 sig_type=std_logic lab=dump}
N 2260 1800 2260 1800 {lab=g36_7n}
C {devices/lab_pin.sym} 2260 1800 1 0 {name=p2042 sig_type=std_logic lab=g36_7n}
N 2300 1830 2300 1830 {lab=w36_7}
C {devices/lab_pin.sym} 2300 1830 0 0 {name=p2043 sig_type=std_logic lab=w36_7}
N 2300 1800 2300 1800 {lab=vss}
C {devices/lab_pin.sym} 2300 1800 0 0 {name=p2044 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 2000 0 0 {name=xa36_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 1980 1340 1980 {lab=b8n}
C {devices/lab_pin.sym} 1340 1980 0 0 {name=p2045 sig_type=std_logic lab=b8n}
N 1340 2020 1340 2020 {lab=ref_36}
C {devices/lab_pin.sym} 1340 2020 0 0 {name=p2046 sig_type=std_logic lab=ref_36}
N 1460 2000 1460 2000 {lab=s36_8}
C {devices/lab_pin.sym} 1460 2000 0 0 {name=p2047 sig_type=std_logic lab=s36_8}
C {sg13g2_buf_16.sym} 1600 2000 0 0 {name=xb36_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 2000 1560 2000 {lab=s36_8}
C {devices/lab_pin.sym} 1560 2000 0 0 {name=p2048 sig_type=std_logic lab=s36_8}
N 1640 2000 1640 2000 {lab=g36_8}
C {devices/lab_pin.sym} 1640 2000 0 0 {name=p2049 sig_type=std_logic lab=g36_8}
C {sg13g2_inv_16.sym} 1760 2000 0 0 {name=xi36_8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 2000 1720 2000 {lab=g36_8}
C {devices/lab_pin.sym} 1720 2000 0 0 {name=p2050 sig_type=std_logic lab=g36_8}
N 1800 2000 1800 2000 {lab=g36_8n}
C {devices/lab_pin.sym} 1800 2000 0 0 {name=p2051 sig_type=std_logic lab=g36_8n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 2000 0 0 {name=ms36_8
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 1970 1980 1970 {lab=n36_8}
C {devices/lab_pin.sym} 1980 1970 0 0 {name=p2052 sig_type=std_logic lab=n36_8}
N 1940 2000 1940 2000 {lab=vg36}
C {devices/lab_pin.sym} 1940 2000 1 0 {name=p2053 sig_type=std_logic lab=vg36}
N 1980 2030 1980 2030 {lab=vss}
C {devices/lab_pin.sym} 1980 2030 0 0 {name=p2054 sig_type=std_logic lab=vss}
N 1980 2000 1980 2000 {lab=vss}
C {devices/lab_pin.sym} 1980 2000 0 0 {name=p2055 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 2000 0 0 {name=mc36_8
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 1970 2140 1970 {lab=w36_8}
C {devices/lab_pin.sym} 2140 1970 0 0 {name=p2056 sig_type=std_logic lab=w36_8}
N 2100 2000 2100 2000 {lab=vcas}
C {devices/lab_pin.sym} 2100 2000 1 0 {name=p2057 sig_type=std_logic lab=vcas}
N 2140 2030 2140 2030 {lab=n36_8}
C {devices/lab_pin.sym} 2140 2030 0 0 {name=p2058 sig_type=std_logic lab=n36_8}
N 2140 2000 2140 2000 {lab=vss}
C {devices/lab_pin.sym} 2140 2000 0 0 {name=p2059 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 1960 0 0 {name=mo36_8
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 1930 2300 1930 {lab=out}
C {devices/lab_pin.sym} 2300 1930 0 0 {name=p2060 sig_type=std_logic lab=out}
N 2260 1960 2260 1960 {lab=g36_8}
C {devices/lab_pin.sym} 2260 1960 1 0 {name=p2061 sig_type=std_logic lab=g36_8}
N 2300 1990 2300 1990 {lab=w36_8}
C {devices/lab_pin.sym} 2300 1990 0 0 {name=p2062 sig_type=std_logic lab=w36_8}
N 2300 1960 2300 1960 {lab=vss}
C {devices/lab_pin.sym} 2300 1960 0 0 {name=p2063 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2040 0 0 {name=md36_8
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2010 2300 2010 {lab=dump}
C {devices/lab_pin.sym} 2300 2010 0 0 {name=p2064 sig_type=std_logic lab=dump}
N 2260 2040 2260 2040 {lab=g36_8n}
C {devices/lab_pin.sym} 2260 2040 1 0 {name=p2065 sig_type=std_logic lab=g36_8n}
N 2300 2070 2300 2070 {lab=w36_8}
C {devices/lab_pin.sym} 2300 2070 0 0 {name=p2066 sig_type=std_logic lab=w36_8}
N 2300 2040 2300 2040 {lab=vss}
C {devices/lab_pin.sym} 2300 2040 0 0 {name=p2067 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 2240 0 0 {name=xa36_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2220 1340 2220 {lab=b9n}
C {devices/lab_pin.sym} 1340 2220 0 0 {name=p2068 sig_type=std_logic lab=b9n}
N 1340 2260 1340 2260 {lab=ref_36}
C {devices/lab_pin.sym} 1340 2260 0 0 {name=p2069 sig_type=std_logic lab=ref_36}
N 1460 2240 1460 2240 {lab=s36_9}
C {devices/lab_pin.sym} 1460 2240 0 0 {name=p2070 sig_type=std_logic lab=s36_9}
C {sg13g2_buf_16.sym} 1600 2240 0 0 {name=xb36_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 2240 1560 2240 {lab=s36_9}
C {devices/lab_pin.sym} 1560 2240 0 0 {name=p2071 sig_type=std_logic lab=s36_9}
N 1640 2240 1640 2240 {lab=g36_9}
C {devices/lab_pin.sym} 1640 2240 0 0 {name=p2072 sig_type=std_logic lab=g36_9}
C {sg13g2_inv_16.sym} 1760 2240 0 0 {name=xi36_9 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 2240 1720 2240 {lab=g36_9}
C {devices/lab_pin.sym} 1720 2240 0 0 {name=p2073 sig_type=std_logic lab=g36_9}
N 1800 2240 1800 2240 {lab=g36_9n}
C {devices/lab_pin.sym} 1800 2240 0 0 {name=p2074 sig_type=std_logic lab=g36_9n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 2240 0 0 {name=ms36_9
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 2210 1980 2210 {lab=n36_9}
C {devices/lab_pin.sym} 1980 2210 0 0 {name=p2075 sig_type=std_logic lab=n36_9}
N 1940 2240 1940 2240 {lab=vg36}
C {devices/lab_pin.sym} 1940 2240 1 0 {name=p2076 sig_type=std_logic lab=vg36}
N 1980 2270 1980 2270 {lab=vss}
C {devices/lab_pin.sym} 1980 2270 0 0 {name=p2077 sig_type=std_logic lab=vss}
N 1980 2240 1980 2240 {lab=vss}
C {devices/lab_pin.sym} 1980 2240 0 0 {name=p2078 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 2240 0 0 {name=mc36_9
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 2210 2140 2210 {lab=w36_9}
C {devices/lab_pin.sym} 2140 2210 0 0 {name=p2079 sig_type=std_logic lab=w36_9}
N 2100 2240 2100 2240 {lab=vcas}
C {devices/lab_pin.sym} 2100 2240 1 0 {name=p2080 sig_type=std_logic lab=vcas}
N 2140 2270 2140 2270 {lab=n36_9}
C {devices/lab_pin.sym} 2140 2270 0 0 {name=p2081 sig_type=std_logic lab=n36_9}
N 2140 2240 2140 2240 {lab=vss}
C {devices/lab_pin.sym} 2140 2240 0 0 {name=p2082 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2200 0 0 {name=mo36_9
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2170 2300 2170 {lab=out}
C {devices/lab_pin.sym} 2300 2170 0 0 {name=p2083 sig_type=std_logic lab=out}
N 2260 2200 2260 2200 {lab=g36_9}
C {devices/lab_pin.sym} 2260 2200 1 0 {name=p2084 sig_type=std_logic lab=g36_9}
N 2300 2230 2300 2230 {lab=w36_9}
C {devices/lab_pin.sym} 2300 2230 0 0 {name=p2085 sig_type=std_logic lab=w36_9}
N 2300 2200 2300 2200 {lab=vss}
C {devices/lab_pin.sym} 2300 2200 0 0 {name=p2086 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2280 0 0 {name=md36_9
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2250 2300 2250 {lab=dump}
C {devices/lab_pin.sym} 2300 2250 0 0 {name=p2087 sig_type=std_logic lab=dump}
N 2260 2280 2260 2280 {lab=g36_9n}
C {devices/lab_pin.sym} 2260 2280 1 0 {name=p2088 sig_type=std_logic lab=g36_9n}
N 2300 2310 2300 2310 {lab=w36_9}
C {devices/lab_pin.sym} 2300 2310 0 0 {name=p2089 sig_type=std_logic lab=w36_9}
N 2300 2280 2300 2280 {lab=vss}
C {devices/lab_pin.sym} 2300 2280 0 0 {name=p2090 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 2480 0 0 {name=xa36_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2460 1340 2460 {lab=b10n}
C {devices/lab_pin.sym} 1340 2460 0 0 {name=p2091 sig_type=std_logic lab=b10n}
N 1340 2500 1340 2500 {lab=ref_36}
C {devices/lab_pin.sym} 1340 2500 0 0 {name=p2092 sig_type=std_logic lab=ref_36}
N 1460 2480 1460 2480 {lab=s36_10}
C {devices/lab_pin.sym} 1460 2480 0 0 {name=p2093 sig_type=std_logic lab=s36_10}
C {sg13g2_buf_16.sym} 1600 2480 0 0 {name=xb36_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 2480 1560 2480 {lab=s36_10}
C {devices/lab_pin.sym} 1560 2480 0 0 {name=p2094 sig_type=std_logic lab=s36_10}
N 1640 2480 1640 2480 {lab=g36_10}
C {devices/lab_pin.sym} 1640 2480 0 0 {name=p2095 sig_type=std_logic lab=g36_10}
C {sg13g2_inv_16.sym} 1760 2480 0 0 {name=xi36_10 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 2480 1720 2480 {lab=g36_10}
C {devices/lab_pin.sym} 1720 2480 0 0 {name=p2096 sig_type=std_logic lab=g36_10}
N 1800 2480 1800 2480 {lab=g36_10n}
C {devices/lab_pin.sym} 1800 2480 0 0 {name=p2097 sig_type=std_logic lab=g36_10n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 2480 0 0 {name=ms36_10
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 2450 1980 2450 {lab=n36_10}
C {devices/lab_pin.sym} 1980 2450 0 0 {name=p2098 sig_type=std_logic lab=n36_10}
N 1940 2480 1940 2480 {lab=vg36}
C {devices/lab_pin.sym} 1940 2480 1 0 {name=p2099 sig_type=std_logic lab=vg36}
N 1980 2510 1980 2510 {lab=vss}
C {devices/lab_pin.sym} 1980 2510 0 0 {name=p2100 sig_type=std_logic lab=vss}
N 1980 2480 1980 2480 {lab=vss}
C {devices/lab_pin.sym} 1980 2480 0 0 {name=p2101 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 2480 0 0 {name=mc36_10
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 2450 2140 2450 {lab=w36_10}
C {devices/lab_pin.sym} 2140 2450 0 0 {name=p2102 sig_type=std_logic lab=w36_10}
N 2100 2480 2100 2480 {lab=vcas}
C {devices/lab_pin.sym} 2100 2480 1 0 {name=p2103 sig_type=std_logic lab=vcas}
N 2140 2510 2140 2510 {lab=n36_10}
C {devices/lab_pin.sym} 2140 2510 0 0 {name=p2104 sig_type=std_logic lab=n36_10}
N 2140 2480 2140 2480 {lab=vss}
C {devices/lab_pin.sym} 2140 2480 0 0 {name=p2105 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2440 0 0 {name=mo36_10
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2410 2300 2410 {lab=out}
C {devices/lab_pin.sym} 2300 2410 0 0 {name=p2106 sig_type=std_logic lab=out}
N 2260 2440 2260 2440 {lab=g36_10}
C {devices/lab_pin.sym} 2260 2440 1 0 {name=p2107 sig_type=std_logic lab=g36_10}
N 2300 2470 2300 2470 {lab=w36_10}
C {devices/lab_pin.sym} 2300 2470 0 0 {name=p2108 sig_type=std_logic lab=w36_10}
N 2300 2440 2300 2440 {lab=vss}
C {devices/lab_pin.sym} 2300 2440 0 0 {name=p2109 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2520 0 0 {name=md36_10
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2490 2300 2490 {lab=dump}
C {devices/lab_pin.sym} 2300 2490 0 0 {name=p2110 sig_type=std_logic lab=dump}
N 2260 2520 2260 2520 {lab=g36_10n}
C {devices/lab_pin.sym} 2260 2520 1 0 {name=p2111 sig_type=std_logic lab=g36_10n}
N 2300 2550 2300 2550 {lab=w36_10}
C {devices/lab_pin.sym} 2300 2550 0 0 {name=p2112 sig_type=std_logic lab=w36_10}
N 2300 2520 2300 2520 {lab=vss}
C {devices/lab_pin.sym} 2300 2520 0 0 {name=p2113 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 2960 0 0 {name=xa36_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 2940 1340 2940 {lab=b12}
C {devices/lab_pin.sym} 1340 2940 0 0 {name=p2114 sig_type=std_logic lab=b12}
N 1340 2980 1340 2980 {lab=ref_36}
C {devices/lab_pin.sym} 1340 2980 0 0 {name=p2115 sig_type=std_logic lab=ref_36}
N 1460 2960 1460 2960 {lab=s36_12}
C {devices/lab_pin.sym} 1460 2960 0 0 {name=p2116 sig_type=std_logic lab=s36_12}
C {sg13g2_buf_16.sym} 1600 2960 0 0 {name=xb36_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 2960 1560 2960 {lab=s36_12}
C {devices/lab_pin.sym} 1560 2960 0 0 {name=p2117 sig_type=std_logic lab=s36_12}
N 1640 2960 1640 2960 {lab=g36_12}
C {devices/lab_pin.sym} 1640 2960 0 0 {name=p2118 sig_type=std_logic lab=g36_12}
C {sg13g2_inv_16.sym} 1760 2960 0 0 {name=xi36_12 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 2960 1720 2960 {lab=g36_12}
C {devices/lab_pin.sym} 1720 2960 0 0 {name=p2119 sig_type=std_logic lab=g36_12}
N 1800 2960 1800 2960 {lab=g36_12n}
C {devices/lab_pin.sym} 1800 2960 0 0 {name=p2120 sig_type=std_logic lab=g36_12n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 2960 0 0 {name=ms36_12
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 2930 1980 2930 {lab=n36_12}
C {devices/lab_pin.sym} 1980 2930 0 0 {name=p2121 sig_type=std_logic lab=n36_12}
N 1940 2960 1940 2960 {lab=vg36}
C {devices/lab_pin.sym} 1940 2960 1 0 {name=p2122 sig_type=std_logic lab=vg36}
N 1980 2990 1980 2990 {lab=vss}
C {devices/lab_pin.sym} 1980 2990 0 0 {name=p2123 sig_type=std_logic lab=vss}
N 1980 2960 1980 2960 {lab=vss}
C {devices/lab_pin.sym} 1980 2960 0 0 {name=p2124 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 2960 0 0 {name=mc36_12
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 2930 2140 2930 {lab=w36_12}
C {devices/lab_pin.sym} 2140 2930 0 0 {name=p2125 sig_type=std_logic lab=w36_12}
N 2100 2960 2100 2960 {lab=vcas}
C {devices/lab_pin.sym} 2100 2960 1 0 {name=p2126 sig_type=std_logic lab=vcas}
N 2140 2990 2140 2990 {lab=n36_12}
C {devices/lab_pin.sym} 2140 2990 0 0 {name=p2127 sig_type=std_logic lab=n36_12}
N 2140 2960 2140 2960 {lab=vss}
C {devices/lab_pin.sym} 2140 2960 0 0 {name=p2128 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 2920 0 0 {name=mo36_12
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2890 2300 2890 {lab=out}
C {devices/lab_pin.sym} 2300 2890 0 0 {name=p2129 sig_type=std_logic lab=out}
N 2260 2920 2260 2920 {lab=g36_12}
C {devices/lab_pin.sym} 2260 2920 1 0 {name=p2130 sig_type=std_logic lab=g36_12}
N 2300 2950 2300 2950 {lab=w36_12}
C {devices/lab_pin.sym} 2300 2950 0 0 {name=p2131 sig_type=std_logic lab=w36_12}
N 2300 2920 2300 2920 {lab=vss}
C {devices/lab_pin.sym} 2300 2920 0 0 {name=p2132 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3000 0 0 {name=md36_12
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 2970 2300 2970 {lab=dump}
C {devices/lab_pin.sym} 2300 2970 0 0 {name=p2133 sig_type=std_logic lab=dump}
N 2260 3000 2260 3000 {lab=g36_12n}
C {devices/lab_pin.sym} 2260 3000 1 0 {name=p2134 sig_type=std_logic lab=g36_12n}
N 2300 3030 2300 3030 {lab=w36_12}
C {devices/lab_pin.sym} 2300 3030 0 0 {name=p2135 sig_type=std_logic lab=w36_12}
N 2300 3000 2300 3000 {lab=vss}
C {devices/lab_pin.sym} 2300 3000 0 0 {name=p2136 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 3200 0 0 {name=xa36_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3180 1340 3180 {lab=b13}
C {devices/lab_pin.sym} 1340 3180 0 0 {name=p2137 sig_type=std_logic lab=b13}
N 1340 3220 1340 3220 {lab=ref_36}
C {devices/lab_pin.sym} 1340 3220 0 0 {name=p2138 sig_type=std_logic lab=ref_36}
N 1460 3200 1460 3200 {lab=s36_13}
C {devices/lab_pin.sym} 1460 3200 0 0 {name=p2139 sig_type=std_logic lab=s36_13}
C {sg13g2_buf_16.sym} 1600 3200 0 0 {name=xb36_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 3200 1560 3200 {lab=s36_13}
C {devices/lab_pin.sym} 1560 3200 0 0 {name=p2140 sig_type=std_logic lab=s36_13}
N 1640 3200 1640 3200 {lab=g36_13}
C {devices/lab_pin.sym} 1640 3200 0 0 {name=p2141 sig_type=std_logic lab=g36_13}
C {sg13g2_inv_16.sym} 1760 3200 0 0 {name=xi36_13 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 3200 1720 3200 {lab=g36_13}
C {devices/lab_pin.sym} 1720 3200 0 0 {name=p2142 sig_type=std_logic lab=g36_13}
N 1800 3200 1800 3200 {lab=g36_13n}
C {devices/lab_pin.sym} 1800 3200 0 0 {name=p2143 sig_type=std_logic lab=g36_13n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 3200 0 0 {name=ms36_13
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 3170 1980 3170 {lab=n36_13}
C {devices/lab_pin.sym} 1980 3170 0 0 {name=p2144 sig_type=std_logic lab=n36_13}
N 1940 3200 1940 3200 {lab=vg36}
C {devices/lab_pin.sym} 1940 3200 1 0 {name=p2145 sig_type=std_logic lab=vg36}
N 1980 3230 1980 3230 {lab=vss}
C {devices/lab_pin.sym} 1980 3230 0 0 {name=p2146 sig_type=std_logic lab=vss}
N 1980 3200 1980 3200 {lab=vss}
C {devices/lab_pin.sym} 1980 3200 0 0 {name=p2147 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 3200 0 0 {name=mc36_13
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 3170 2140 3170 {lab=w36_13}
C {devices/lab_pin.sym} 2140 3170 0 0 {name=p2148 sig_type=std_logic lab=w36_13}
N 2100 3200 2100 3200 {lab=vcas}
C {devices/lab_pin.sym} 2100 3200 1 0 {name=p2149 sig_type=std_logic lab=vcas}
N 2140 3230 2140 3230 {lab=n36_13}
C {devices/lab_pin.sym} 2140 3230 0 0 {name=p2150 sig_type=std_logic lab=n36_13}
N 2140 3200 2140 3200 {lab=vss}
C {devices/lab_pin.sym} 2140 3200 0 0 {name=p2151 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3160 0 0 {name=mo36_13
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3130 2300 3130 {lab=out}
C {devices/lab_pin.sym} 2300 3130 0 0 {name=p2152 sig_type=std_logic lab=out}
N 2260 3160 2260 3160 {lab=g36_13}
C {devices/lab_pin.sym} 2260 3160 1 0 {name=p2153 sig_type=std_logic lab=g36_13}
N 2300 3190 2300 3190 {lab=w36_13}
C {devices/lab_pin.sym} 2300 3190 0 0 {name=p2154 sig_type=std_logic lab=w36_13}
N 2300 3160 2300 3160 {lab=vss}
C {devices/lab_pin.sym} 2300 3160 0 0 {name=p2155 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3240 0 0 {name=md36_13
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3210 2300 3210 {lab=dump}
C {devices/lab_pin.sym} 2300 3210 0 0 {name=p2156 sig_type=std_logic lab=dump}
N 2260 3240 2260 3240 {lab=g36_13n}
C {devices/lab_pin.sym} 2260 3240 1 0 {name=p2157 sig_type=std_logic lab=g36_13n}
N 2300 3270 2300 3270 {lab=w36_13}
C {devices/lab_pin.sym} 2300 3270 0 0 {name=p2158 sig_type=std_logic lab=w36_13}
N 2300 3240 2300 3240 {lab=vss}
C {devices/lab_pin.sym} 2300 3240 0 0 {name=p2159 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 3440 0 0 {name=xa36_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3420 1340 3420 {lab=b14}
C {devices/lab_pin.sym} 1340 3420 0 0 {name=p2160 sig_type=std_logic lab=b14}
N 1340 3460 1340 3460 {lab=ref_36}
C {devices/lab_pin.sym} 1340 3460 0 0 {name=p2161 sig_type=std_logic lab=ref_36}
N 1460 3440 1460 3440 {lab=s36_14}
C {devices/lab_pin.sym} 1460 3440 0 0 {name=p2162 sig_type=std_logic lab=s36_14}
C {sg13g2_buf_16.sym} 1600 3440 0 0 {name=xb36_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 3440 1560 3440 {lab=s36_14}
C {devices/lab_pin.sym} 1560 3440 0 0 {name=p2163 sig_type=std_logic lab=s36_14}
N 1640 3440 1640 3440 {lab=g36_14}
C {devices/lab_pin.sym} 1640 3440 0 0 {name=p2164 sig_type=std_logic lab=g36_14}
C {sg13g2_inv_16.sym} 1760 3440 0 0 {name=xi36_14 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 3440 1720 3440 {lab=g36_14}
C {devices/lab_pin.sym} 1720 3440 0 0 {name=p2165 sig_type=std_logic lab=g36_14}
N 1800 3440 1800 3440 {lab=g36_14n}
C {devices/lab_pin.sym} 1800 3440 0 0 {name=p2166 sig_type=std_logic lab=g36_14n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 3440 0 0 {name=ms36_14
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 3410 1980 3410 {lab=n36_14}
C {devices/lab_pin.sym} 1980 3410 0 0 {name=p2167 sig_type=std_logic lab=n36_14}
N 1940 3440 1940 3440 {lab=vg36}
C {devices/lab_pin.sym} 1940 3440 1 0 {name=p2168 sig_type=std_logic lab=vg36}
N 1980 3470 1980 3470 {lab=vss}
C {devices/lab_pin.sym} 1980 3470 0 0 {name=p2169 sig_type=std_logic lab=vss}
N 1980 3440 1980 3440 {lab=vss}
C {devices/lab_pin.sym} 1980 3440 0 0 {name=p2170 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 3440 0 0 {name=mc36_14
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 3410 2140 3410 {lab=w36_14}
C {devices/lab_pin.sym} 2140 3410 0 0 {name=p2171 sig_type=std_logic lab=w36_14}
N 2100 3440 2100 3440 {lab=vcas}
C {devices/lab_pin.sym} 2100 3440 1 0 {name=p2172 sig_type=std_logic lab=vcas}
N 2140 3470 2140 3470 {lab=n36_14}
C {devices/lab_pin.sym} 2140 3470 0 0 {name=p2173 sig_type=std_logic lab=n36_14}
N 2140 3440 2140 3440 {lab=vss}
C {devices/lab_pin.sym} 2140 3440 0 0 {name=p2174 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3400 0 0 {name=mo36_14
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3370 2300 3370 {lab=out}
C {devices/lab_pin.sym} 2300 3370 0 0 {name=p2175 sig_type=std_logic lab=out}
N 2260 3400 2260 3400 {lab=g36_14}
C {devices/lab_pin.sym} 2260 3400 1 0 {name=p2176 sig_type=std_logic lab=g36_14}
N 2300 3430 2300 3430 {lab=w36_14}
C {devices/lab_pin.sym} 2300 3430 0 0 {name=p2177 sig_type=std_logic lab=w36_14}
N 2300 3400 2300 3400 {lab=vss}
C {devices/lab_pin.sym} 2300 3400 0 0 {name=p2178 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3480 0 0 {name=md36_14
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3450 2300 3450 {lab=dump}
C {devices/lab_pin.sym} 2300 3450 0 0 {name=p2179 sig_type=std_logic lab=dump}
N 2260 3480 2260 3480 {lab=g36_14n}
C {devices/lab_pin.sym} 2260 3480 1 0 {name=p2180 sig_type=std_logic lab=g36_14n}
N 2300 3510 2300 3510 {lab=w36_14}
C {devices/lab_pin.sym} 2300 3510 0 0 {name=p2181 sig_type=std_logic lab=w36_14}
N 2300 3480 2300 3480 {lab=vss}
C {devices/lab_pin.sym} 2300 3480 0 0 {name=p2182 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 3680 0 0 {name=xa36_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3660 1340 3660 {lab=b15}
C {devices/lab_pin.sym} 1340 3660 0 0 {name=p2183 sig_type=std_logic lab=b15}
N 1340 3700 1340 3700 {lab=ref_36}
C {devices/lab_pin.sym} 1340 3700 0 0 {name=p2184 sig_type=std_logic lab=ref_36}
N 1460 3680 1460 3680 {lab=s36_15}
C {devices/lab_pin.sym} 1460 3680 0 0 {name=p2185 sig_type=std_logic lab=s36_15}
C {sg13g2_buf_16.sym} 1600 3680 0 0 {name=xb36_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 3680 1560 3680 {lab=s36_15}
C {devices/lab_pin.sym} 1560 3680 0 0 {name=p2186 sig_type=std_logic lab=s36_15}
N 1640 3680 1640 3680 {lab=g36_15}
C {devices/lab_pin.sym} 1640 3680 0 0 {name=p2187 sig_type=std_logic lab=g36_15}
C {sg13g2_inv_16.sym} 1760 3680 0 0 {name=xi36_15 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 3680 1720 3680 {lab=g36_15}
C {devices/lab_pin.sym} 1720 3680 0 0 {name=p2188 sig_type=std_logic lab=g36_15}
N 1800 3680 1800 3680 {lab=g36_15n}
C {devices/lab_pin.sym} 1800 3680 0 0 {name=p2189 sig_type=std_logic lab=g36_15n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 3680 0 0 {name=ms36_15
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 3650 1980 3650 {lab=n36_15}
C {devices/lab_pin.sym} 1980 3650 0 0 {name=p2190 sig_type=std_logic lab=n36_15}
N 1940 3680 1940 3680 {lab=vg36}
C {devices/lab_pin.sym} 1940 3680 1 0 {name=p2191 sig_type=std_logic lab=vg36}
N 1980 3710 1980 3710 {lab=vss}
C {devices/lab_pin.sym} 1980 3710 0 0 {name=p2192 sig_type=std_logic lab=vss}
N 1980 3680 1980 3680 {lab=vss}
C {devices/lab_pin.sym} 1980 3680 0 0 {name=p2193 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 3680 0 0 {name=mc36_15
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 3650 2140 3650 {lab=w36_15}
C {devices/lab_pin.sym} 2140 3650 0 0 {name=p2194 sig_type=std_logic lab=w36_15}
N 2100 3680 2100 3680 {lab=vcas}
C {devices/lab_pin.sym} 2100 3680 1 0 {name=p2195 sig_type=std_logic lab=vcas}
N 2140 3710 2140 3710 {lab=n36_15}
C {devices/lab_pin.sym} 2140 3710 0 0 {name=p2196 sig_type=std_logic lab=n36_15}
N 2140 3680 2140 3680 {lab=vss}
C {devices/lab_pin.sym} 2140 3680 0 0 {name=p2197 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3640 0 0 {name=mo36_15
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3610 2300 3610 {lab=out}
C {devices/lab_pin.sym} 2300 3610 0 0 {name=p2198 sig_type=std_logic lab=out}
N 2260 3640 2260 3640 {lab=g36_15}
C {devices/lab_pin.sym} 2260 3640 1 0 {name=p2199 sig_type=std_logic lab=g36_15}
N 2300 3670 2300 3670 {lab=w36_15}
C {devices/lab_pin.sym} 2300 3670 0 0 {name=p2200 sig_type=std_logic lab=w36_15}
N 2300 3640 2300 3640 {lab=vss}
C {devices/lab_pin.sym} 2300 3640 0 0 {name=p2201 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3720 0 0 {name=md36_15
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3690 2300 3690 {lab=dump}
C {devices/lab_pin.sym} 2300 3690 0 0 {name=p2202 sig_type=std_logic lab=dump}
N 2260 3720 2260 3720 {lab=g36_15n}
C {devices/lab_pin.sym} 2260 3720 1 0 {name=p2203 sig_type=std_logic lab=g36_15n}
N 2300 3750 2300 3750 {lab=w36_15}
C {devices/lab_pin.sym} 2300 3750 0 0 {name=p2204 sig_type=std_logic lab=w36_15}
N 2300 3720 2300 3720 {lab=vss}
C {devices/lab_pin.sym} 2300 3720 0 0 {name=p2205 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 3920 0 0 {name=xa36_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 3900 1340 3900 {lab=b16}
C {devices/lab_pin.sym} 1340 3900 0 0 {name=p2206 sig_type=std_logic lab=b16}
N 1340 3940 1340 3940 {lab=ref_36}
C {devices/lab_pin.sym} 1340 3940 0 0 {name=p2207 sig_type=std_logic lab=ref_36}
N 1460 3920 1460 3920 {lab=s36_16}
C {devices/lab_pin.sym} 1460 3920 0 0 {name=p2208 sig_type=std_logic lab=s36_16}
C {sg13g2_buf_16.sym} 1600 3920 0 0 {name=xb36_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 3920 1560 3920 {lab=s36_16}
C {devices/lab_pin.sym} 1560 3920 0 0 {name=p2209 sig_type=std_logic lab=s36_16}
N 1640 3920 1640 3920 {lab=g36_16}
C {devices/lab_pin.sym} 1640 3920 0 0 {name=p2210 sig_type=std_logic lab=g36_16}
C {sg13g2_inv_16.sym} 1760 3920 0 0 {name=xi36_16 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 3920 1720 3920 {lab=g36_16}
C {devices/lab_pin.sym} 1720 3920 0 0 {name=p2211 sig_type=std_logic lab=g36_16}
N 1800 3920 1800 3920 {lab=g36_16n}
C {devices/lab_pin.sym} 1800 3920 0 0 {name=p2212 sig_type=std_logic lab=g36_16n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 3920 0 0 {name=ms36_16
w=8u
l=8u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 3890 1980 3890 {lab=n36_16}
C {devices/lab_pin.sym} 1980 3890 0 0 {name=p2213 sig_type=std_logic lab=n36_16}
N 1940 3920 1940 3920 {lab=vg36}
C {devices/lab_pin.sym} 1940 3920 1 0 {name=p2214 sig_type=std_logic lab=vg36}
N 1980 3950 1980 3950 {lab=vss}
C {devices/lab_pin.sym} 1980 3950 0 0 {name=p2215 sig_type=std_logic lab=vss}
N 1980 3920 1980 3920 {lab=vss}
C {devices/lab_pin.sym} 1980 3920 0 0 {name=p2216 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 3920 0 0 {name=mc36_16
w=8u
l=8u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 3890 2140 3890 {lab=w36_16}
C {devices/lab_pin.sym} 2140 3890 0 0 {name=p2217 sig_type=std_logic lab=w36_16}
N 2100 3920 2100 3920 {lab=vcas}
C {devices/lab_pin.sym} 2100 3920 1 0 {name=p2218 sig_type=std_logic lab=vcas}
N 2140 3950 2140 3950 {lab=n36_16}
C {devices/lab_pin.sym} 2140 3950 0 0 {name=p2219 sig_type=std_logic lab=n36_16}
N 2140 3920 2140 3920 {lab=vss}
C {devices/lab_pin.sym} 2140 3920 0 0 {name=p2220 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3880 0 0 {name=mo36_16
w=8u
l=0.5u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3850 2300 3850 {lab=out}
C {devices/lab_pin.sym} 2300 3850 0 0 {name=p2221 sig_type=std_logic lab=out}
N 2260 3880 2260 3880 {lab=g36_16}
C {devices/lab_pin.sym} 2260 3880 1 0 {name=p2222 sig_type=std_logic lab=g36_16}
N 2300 3910 2300 3910 {lab=w36_16}
C {devices/lab_pin.sym} 2300 3910 0 0 {name=p2223 sig_type=std_logic lab=w36_16}
N 2300 3880 2300 3880 {lab=vss}
C {devices/lab_pin.sym} 2300 3880 0 0 {name=p2224 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 3960 0 0 {name=md36_16
w=8u
l=0.5u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 3930 2300 3930 {lab=dump}
C {devices/lab_pin.sym} 2300 3930 0 0 {name=p2225 sig_type=std_logic lab=dump}
N 2260 3960 2260 3960 {lab=g36_16n}
C {devices/lab_pin.sym} 2260 3960 1 0 {name=p2226 sig_type=std_logic lab=g36_16n}
N 2300 3990 2300 3990 {lab=w36_16}
C {devices/lab_pin.sym} 2300 3990 0 0 {name=p2227 sig_type=std_logic lab=w36_16}
N 2300 3960 2300 3960 {lab=vss}
C {devices/lab_pin.sym} 2300 3960 0 0 {name=p2228 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 4160 0 0 {name=xa36_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4140 1340 4140 {lab=b17}
C {devices/lab_pin.sym} 1340 4140 0 0 {name=p2229 sig_type=std_logic lab=b17}
N 1340 4180 1340 4180 {lab=ref_36}
C {devices/lab_pin.sym} 1340 4180 0 0 {name=p2230 sig_type=std_logic lab=ref_36}
N 1460 4160 1460 4160 {lab=s36_17}
C {devices/lab_pin.sym} 1460 4160 0 0 {name=p2231 sig_type=std_logic lab=s36_17}
C {sg13g2_buf_16.sym} 1600 4160 0 0 {name=xb36_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 4160 1560 4160 {lab=s36_17}
C {devices/lab_pin.sym} 1560 4160 0 0 {name=p2232 sig_type=std_logic lab=s36_17}
N 1640 4160 1640 4160 {lab=g36_17}
C {devices/lab_pin.sym} 1640 4160 0 0 {name=p2233 sig_type=std_logic lab=g36_17}
C {sg13g2_inv_16.sym} 1760 4160 0 0 {name=xi36_17 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 4160 1720 4160 {lab=g36_17}
C {devices/lab_pin.sym} 1720 4160 0 0 {name=p2234 sig_type=std_logic lab=g36_17}
N 1800 4160 1800 4160 {lab=g36_17n}
C {devices/lab_pin.sym} 1800 4160 0 0 {name=p2235 sig_type=std_logic lab=g36_17n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 4160 0 0 {name=ms36_17
w=8u
l=8u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 4130 1980 4130 {lab=n36_17}
C {devices/lab_pin.sym} 1980 4130 0 0 {name=p2236 sig_type=std_logic lab=n36_17}
N 1940 4160 1940 4160 {lab=vg36}
C {devices/lab_pin.sym} 1940 4160 1 0 {name=p2237 sig_type=std_logic lab=vg36}
N 1980 4190 1980 4190 {lab=vss}
C {devices/lab_pin.sym} 1980 4190 0 0 {name=p2238 sig_type=std_logic lab=vss}
N 1980 4160 1980 4160 {lab=vss}
C {devices/lab_pin.sym} 1980 4160 0 0 {name=p2239 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 4160 0 0 {name=mc36_17
w=8u
l=8u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 4130 2140 4130 {lab=w36_17}
C {devices/lab_pin.sym} 2140 4130 0 0 {name=p2240 sig_type=std_logic lab=w36_17}
N 2100 4160 2100 4160 {lab=vcas}
C {devices/lab_pin.sym} 2100 4160 1 0 {name=p2241 sig_type=std_logic lab=vcas}
N 2140 4190 2140 4190 {lab=n36_17}
C {devices/lab_pin.sym} 2140 4190 0 0 {name=p2242 sig_type=std_logic lab=n36_17}
N 2140 4160 2140 4160 {lab=vss}
C {devices/lab_pin.sym} 2140 4160 0 0 {name=p2243 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4120 0 0 {name=mo36_17
w=8u
l=0.5u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4090 2300 4090 {lab=out}
C {devices/lab_pin.sym} 2300 4090 0 0 {name=p2244 sig_type=std_logic lab=out}
N 2260 4120 2260 4120 {lab=g36_17}
C {devices/lab_pin.sym} 2260 4120 1 0 {name=p2245 sig_type=std_logic lab=g36_17}
N 2300 4150 2300 4150 {lab=w36_17}
C {devices/lab_pin.sym} 2300 4150 0 0 {name=p2246 sig_type=std_logic lab=w36_17}
N 2300 4120 2300 4120 {lab=vss}
C {devices/lab_pin.sym} 2300 4120 0 0 {name=p2247 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4200 0 0 {name=md36_17
w=8u
l=0.5u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4170 2300 4170 {lab=dump}
C {devices/lab_pin.sym} 2300 4170 0 0 {name=p2248 sig_type=std_logic lab=dump}
N 2260 4200 2260 4200 {lab=g36_17n}
C {devices/lab_pin.sym} 2260 4200 1 0 {name=p2249 sig_type=std_logic lab=g36_17n}
N 2300 4230 2300 4230 {lab=w36_17}
C {devices/lab_pin.sym} 2300 4230 0 0 {name=p2250 sig_type=std_logic lab=w36_17}
N 2300 4200 2300 4200 {lab=vss}
C {devices/lab_pin.sym} 2300 4200 0 0 {name=p2251 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 4400 0 0 {name=xa36_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4380 1340 4380 {lab=b18}
C {devices/lab_pin.sym} 1340 4380 0 0 {name=p2252 sig_type=std_logic lab=b18}
N 1340 4420 1340 4420 {lab=ref_36}
C {devices/lab_pin.sym} 1340 4420 0 0 {name=p2253 sig_type=std_logic lab=ref_36}
N 1460 4400 1460 4400 {lab=s36_18}
C {devices/lab_pin.sym} 1460 4400 0 0 {name=p2254 sig_type=std_logic lab=s36_18}
C {sg13g2_buf_16.sym} 1600 4400 0 0 {name=xb36_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 4400 1560 4400 {lab=s36_18}
C {devices/lab_pin.sym} 1560 4400 0 0 {name=p2255 sig_type=std_logic lab=s36_18}
N 1640 4400 1640 4400 {lab=g36_18}
C {devices/lab_pin.sym} 1640 4400 0 0 {name=p2256 sig_type=std_logic lab=g36_18}
C {sg13g2_inv_16.sym} 1760 4400 0 0 {name=xi36_18 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 4400 1720 4400 {lab=g36_18}
C {devices/lab_pin.sym} 1720 4400 0 0 {name=p2257 sig_type=std_logic lab=g36_18}
N 1800 4400 1800 4400 {lab=g36_18n}
C {devices/lab_pin.sym} 1800 4400 0 0 {name=p2258 sig_type=std_logic lab=g36_18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 4400 0 0 {name=ms36_18
w=8u
l=8u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 4370 1980 4370 {lab=n36_18}
C {devices/lab_pin.sym} 1980 4370 0 0 {name=p2259 sig_type=std_logic lab=n36_18}
N 1940 4400 1940 4400 {lab=vg36}
C {devices/lab_pin.sym} 1940 4400 1 0 {name=p2260 sig_type=std_logic lab=vg36}
N 1980 4430 1980 4430 {lab=vss}
C {devices/lab_pin.sym} 1980 4430 0 0 {name=p2261 sig_type=std_logic lab=vss}
N 1980 4400 1980 4400 {lab=vss}
C {devices/lab_pin.sym} 1980 4400 0 0 {name=p2262 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 4400 0 0 {name=mc36_18
w=8u
l=8u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 4370 2140 4370 {lab=w36_18}
C {devices/lab_pin.sym} 2140 4370 0 0 {name=p2263 sig_type=std_logic lab=w36_18}
N 2100 4400 2100 4400 {lab=vcas}
C {devices/lab_pin.sym} 2100 4400 1 0 {name=p2264 sig_type=std_logic lab=vcas}
N 2140 4430 2140 4430 {lab=n36_18}
C {devices/lab_pin.sym} 2140 4430 0 0 {name=p2265 sig_type=std_logic lab=n36_18}
N 2140 4400 2140 4400 {lab=vss}
C {devices/lab_pin.sym} 2140 4400 0 0 {name=p2266 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4360 0 0 {name=mo36_18
w=8u
l=0.5u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4330 2300 4330 {lab=out}
C {devices/lab_pin.sym} 2300 4330 0 0 {name=p2267 sig_type=std_logic lab=out}
N 2260 4360 2260 4360 {lab=g36_18}
C {devices/lab_pin.sym} 2260 4360 1 0 {name=p2268 sig_type=std_logic lab=g36_18}
N 2300 4390 2300 4390 {lab=w36_18}
C {devices/lab_pin.sym} 2300 4390 0 0 {name=p2269 sig_type=std_logic lab=w36_18}
N 2300 4360 2300 4360 {lab=vss}
C {devices/lab_pin.sym} 2300 4360 0 0 {name=p2270 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4440 0 0 {name=md36_18
w=8u
l=0.5u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4410 2300 4410 {lab=dump}
C {devices/lab_pin.sym} 2300 4410 0 0 {name=p2271 sig_type=std_logic lab=dump}
N 2260 4440 2260 4440 {lab=g36_18n}
C {devices/lab_pin.sym} 2260 4440 1 0 {name=p2272 sig_type=std_logic lab=g36_18n}
N 2300 4470 2300 4470 {lab=w36_18}
C {devices/lab_pin.sym} 2300 4470 0 0 {name=p2273 sig_type=std_logic lab=w36_18}
N 2300 4440 2300 4440 {lab=vss}
C {devices/lab_pin.sym} 2300 4440 0 0 {name=p2274 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 4640 0 0 {name=xa36_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4620 1340 4620 {lab=b19}
C {devices/lab_pin.sym} 1340 4620 0 0 {name=p2275 sig_type=std_logic lab=b19}
N 1340 4660 1340 4660 {lab=ref_36}
C {devices/lab_pin.sym} 1340 4660 0 0 {name=p2276 sig_type=std_logic lab=ref_36}
N 1460 4640 1460 4640 {lab=s36_19}
C {devices/lab_pin.sym} 1460 4640 0 0 {name=p2277 sig_type=std_logic lab=s36_19}
C {sg13g2_buf_16.sym} 1600 4640 0 0 {name=xb36_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 4640 1560 4640 {lab=s36_19}
C {devices/lab_pin.sym} 1560 4640 0 0 {name=p2278 sig_type=std_logic lab=s36_19}
N 1640 4640 1640 4640 {lab=g36_19}
C {devices/lab_pin.sym} 1640 4640 0 0 {name=p2279 sig_type=std_logic lab=g36_19}
C {sg13g2_inv_16.sym} 1760 4640 0 0 {name=xi36_19 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 4640 1720 4640 {lab=g36_19}
C {devices/lab_pin.sym} 1720 4640 0 0 {name=p2280 sig_type=std_logic lab=g36_19}
N 1800 4640 1800 4640 {lab=g36_19n}
C {devices/lab_pin.sym} 1800 4640 0 0 {name=p2281 sig_type=std_logic lab=g36_19n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 4640 0 0 {name=ms36_19
w=8u
l=8u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 4610 1980 4610 {lab=n36_19}
C {devices/lab_pin.sym} 1980 4610 0 0 {name=p2282 sig_type=std_logic lab=n36_19}
N 1940 4640 1940 4640 {lab=vg36}
C {devices/lab_pin.sym} 1940 4640 1 0 {name=p2283 sig_type=std_logic lab=vg36}
N 1980 4670 1980 4670 {lab=vss}
C {devices/lab_pin.sym} 1980 4670 0 0 {name=p2284 sig_type=std_logic lab=vss}
N 1980 4640 1980 4640 {lab=vss}
C {devices/lab_pin.sym} 1980 4640 0 0 {name=p2285 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 4640 0 0 {name=mc36_19
w=8u
l=8u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 4610 2140 4610 {lab=w36_19}
C {devices/lab_pin.sym} 2140 4610 0 0 {name=p2286 sig_type=std_logic lab=w36_19}
N 2100 4640 2100 4640 {lab=vcas}
C {devices/lab_pin.sym} 2100 4640 1 0 {name=p2287 sig_type=std_logic lab=vcas}
N 2140 4670 2140 4670 {lab=n36_19}
C {devices/lab_pin.sym} 2140 4670 0 0 {name=p2288 sig_type=std_logic lab=n36_19}
N 2140 4640 2140 4640 {lab=vss}
C {devices/lab_pin.sym} 2140 4640 0 0 {name=p2289 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4600 0 0 {name=mo36_19
w=8u
l=0.5u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4570 2300 4570 {lab=out}
C {devices/lab_pin.sym} 2300 4570 0 0 {name=p2290 sig_type=std_logic lab=out}
N 2260 4600 2260 4600 {lab=g36_19}
C {devices/lab_pin.sym} 2260 4600 1 0 {name=p2291 sig_type=std_logic lab=g36_19}
N 2300 4630 2300 4630 {lab=w36_19}
C {devices/lab_pin.sym} 2300 4630 0 0 {name=p2292 sig_type=std_logic lab=w36_19}
N 2300 4600 2300 4600 {lab=vss}
C {devices/lab_pin.sym} 2300 4600 0 0 {name=p2293 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4680 0 0 {name=md36_19
w=8u
l=0.5u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4650 2300 4650 {lab=dump}
C {devices/lab_pin.sym} 2300 4650 0 0 {name=p2294 sig_type=std_logic lab=dump}
N 2260 4680 2260 4680 {lab=g36_19n}
C {devices/lab_pin.sym} 2260 4680 1 0 {name=p2295 sig_type=std_logic lab=g36_19n}
N 2300 4710 2300 4710 {lab=w36_19}
C {devices/lab_pin.sym} 2300 4710 0 0 {name=p2296 sig_type=std_logic lab=w36_19}
N 2300 4680 2300 4680 {lab=vss}
C {devices/lab_pin.sym} 2300 4680 0 0 {name=p2297 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 4880 0 0 {name=xa36_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 4860 1340 4860 {lab=b20}
C {devices/lab_pin.sym} 1340 4860 0 0 {name=p2298 sig_type=std_logic lab=b20}
N 1340 4900 1340 4900 {lab=ref_36}
C {devices/lab_pin.sym} 1340 4900 0 0 {name=p2299 sig_type=std_logic lab=ref_36}
N 1460 4880 1460 4880 {lab=s36_20}
C {devices/lab_pin.sym} 1460 4880 0 0 {name=p2300 sig_type=std_logic lab=s36_20}
C {sg13g2_buf_16.sym} 1600 4880 0 0 {name=xb36_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 4880 1560 4880 {lab=s36_20}
C {devices/lab_pin.sym} 1560 4880 0 0 {name=p2301 sig_type=std_logic lab=s36_20}
N 1640 4880 1640 4880 {lab=g36_20}
C {devices/lab_pin.sym} 1640 4880 0 0 {name=p2302 sig_type=std_logic lab=g36_20}
C {sg13g2_inv_16.sym} 1760 4880 0 0 {name=xi36_20 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 4880 1720 4880 {lab=g36_20}
C {devices/lab_pin.sym} 1720 4880 0 0 {name=p2303 sig_type=std_logic lab=g36_20}
N 1800 4880 1800 4880 {lab=g36_20n}
C {devices/lab_pin.sym} 1800 4880 0 0 {name=p2304 sig_type=std_logic lab=g36_20n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 4880 0 0 {name=ms36_20
w=8u
l=8u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 4850 1980 4850 {lab=n36_20}
C {devices/lab_pin.sym} 1980 4850 0 0 {name=p2305 sig_type=std_logic lab=n36_20}
N 1940 4880 1940 4880 {lab=vg36}
C {devices/lab_pin.sym} 1940 4880 1 0 {name=p2306 sig_type=std_logic lab=vg36}
N 1980 4910 1980 4910 {lab=vss}
C {devices/lab_pin.sym} 1980 4910 0 0 {name=p2307 sig_type=std_logic lab=vss}
N 1980 4880 1980 4880 {lab=vss}
C {devices/lab_pin.sym} 1980 4880 0 0 {name=p2308 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 4880 0 0 {name=mc36_20
w=8u
l=8u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 4850 2140 4850 {lab=w36_20}
C {devices/lab_pin.sym} 2140 4850 0 0 {name=p2309 sig_type=std_logic lab=w36_20}
N 2100 4880 2100 4880 {lab=vcas}
C {devices/lab_pin.sym} 2100 4880 1 0 {name=p2310 sig_type=std_logic lab=vcas}
N 2140 4910 2140 4910 {lab=n36_20}
C {devices/lab_pin.sym} 2140 4910 0 0 {name=p2311 sig_type=std_logic lab=n36_20}
N 2140 4880 2140 4880 {lab=vss}
C {devices/lab_pin.sym} 2140 4880 0 0 {name=p2312 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4840 0 0 {name=mo36_20
w=8u
l=0.5u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4810 2300 4810 {lab=out}
C {devices/lab_pin.sym} 2300 4810 0 0 {name=p2313 sig_type=std_logic lab=out}
N 2260 4840 2260 4840 {lab=g36_20}
C {devices/lab_pin.sym} 2260 4840 1 0 {name=p2314 sig_type=std_logic lab=g36_20}
N 2300 4870 2300 4870 {lab=w36_20}
C {devices/lab_pin.sym} 2300 4870 0 0 {name=p2315 sig_type=std_logic lab=w36_20}
N 2300 4840 2300 4840 {lab=vss}
C {devices/lab_pin.sym} 2300 4840 0 0 {name=p2316 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 4920 0 0 {name=md36_20
w=8u
l=0.5u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 4890 2300 4890 {lab=dump}
C {devices/lab_pin.sym} 2300 4890 0 0 {name=p2317 sig_type=std_logic lab=dump}
N 2260 4920 2260 4920 {lab=g36_20n}
C {devices/lab_pin.sym} 2260 4920 1 0 {name=p2318 sig_type=std_logic lab=g36_20n}
N 2300 4950 2300 4950 {lab=w36_20}
C {devices/lab_pin.sym} 2300 4950 0 0 {name=p2319 sig_type=std_logic lab=w36_20}
N 2300 4920 2300 4920 {lab=vss}
C {devices/lab_pin.sym} 2300 4920 0 0 {name=p2320 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 5120 0 0 {name=xa36_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5100 1340 5100 {lab=b21}
C {devices/lab_pin.sym} 1340 5100 0 0 {name=p2321 sig_type=std_logic lab=b21}
N 1340 5140 1340 5140 {lab=ref_36}
C {devices/lab_pin.sym} 1340 5140 0 0 {name=p2322 sig_type=std_logic lab=ref_36}
N 1460 5120 1460 5120 {lab=s36_21}
C {devices/lab_pin.sym} 1460 5120 0 0 {name=p2323 sig_type=std_logic lab=s36_21}
C {sg13g2_buf_16.sym} 1600 5120 0 0 {name=xb36_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 5120 1560 5120 {lab=s36_21}
C {devices/lab_pin.sym} 1560 5120 0 0 {name=p2324 sig_type=std_logic lab=s36_21}
N 1640 5120 1640 5120 {lab=g36_21}
C {devices/lab_pin.sym} 1640 5120 0 0 {name=p2325 sig_type=std_logic lab=g36_21}
C {sg13g2_inv_16.sym} 1760 5120 0 0 {name=xi36_21 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 5120 1720 5120 {lab=g36_21}
C {devices/lab_pin.sym} 1720 5120 0 0 {name=p2326 sig_type=std_logic lab=g36_21}
N 1800 5120 1800 5120 {lab=g36_21n}
C {devices/lab_pin.sym} 1800 5120 0 0 {name=p2327 sig_type=std_logic lab=g36_21n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 5120 0 0 {name=ms36_21
w=8u
l=8u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 5090 1980 5090 {lab=n36_21}
C {devices/lab_pin.sym} 1980 5090 0 0 {name=p2328 sig_type=std_logic lab=n36_21}
N 1940 5120 1940 5120 {lab=vg36}
C {devices/lab_pin.sym} 1940 5120 1 0 {name=p2329 sig_type=std_logic lab=vg36}
N 1980 5150 1980 5150 {lab=vss}
C {devices/lab_pin.sym} 1980 5150 0 0 {name=p2330 sig_type=std_logic lab=vss}
N 1980 5120 1980 5120 {lab=vss}
C {devices/lab_pin.sym} 1980 5120 0 0 {name=p2331 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 5120 0 0 {name=mc36_21
w=8u
l=8u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 5090 2140 5090 {lab=w36_21}
C {devices/lab_pin.sym} 2140 5090 0 0 {name=p2332 sig_type=std_logic lab=w36_21}
N 2100 5120 2100 5120 {lab=vcas}
C {devices/lab_pin.sym} 2100 5120 1 0 {name=p2333 sig_type=std_logic lab=vcas}
N 2140 5150 2140 5150 {lab=n36_21}
C {devices/lab_pin.sym} 2140 5150 0 0 {name=p2334 sig_type=std_logic lab=n36_21}
N 2140 5120 2140 5120 {lab=vss}
C {devices/lab_pin.sym} 2140 5120 0 0 {name=p2335 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5080 0 0 {name=mo36_21
w=8u
l=0.5u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5050 2300 5050 {lab=out}
C {devices/lab_pin.sym} 2300 5050 0 0 {name=p2336 sig_type=std_logic lab=out}
N 2260 5080 2260 5080 {lab=g36_21}
C {devices/lab_pin.sym} 2260 5080 1 0 {name=p2337 sig_type=std_logic lab=g36_21}
N 2300 5110 2300 5110 {lab=w36_21}
C {devices/lab_pin.sym} 2300 5110 0 0 {name=p2338 sig_type=std_logic lab=w36_21}
N 2300 5080 2300 5080 {lab=vss}
C {devices/lab_pin.sym} 2300 5080 0 0 {name=p2339 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5160 0 0 {name=md36_21
w=8u
l=0.5u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5130 2300 5130 {lab=dump}
C {devices/lab_pin.sym} 2300 5130 0 0 {name=p2340 sig_type=std_logic lab=dump}
N 2260 5160 2260 5160 {lab=g36_21n}
C {devices/lab_pin.sym} 2260 5160 1 0 {name=p2341 sig_type=std_logic lab=g36_21n}
N 2300 5190 2300 5190 {lab=w36_21}
C {devices/lab_pin.sym} 2300 5190 0 0 {name=p2342 sig_type=std_logic lab=w36_21}
N 2300 5160 2300 5160 {lab=vss}
C {devices/lab_pin.sym} 2300 5160 0 0 {name=p2343 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 5360 0 0 {name=xa36_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5340 1340 5340 {lab=b22}
C {devices/lab_pin.sym} 1340 5340 0 0 {name=p2344 sig_type=std_logic lab=b22}
N 1340 5380 1340 5380 {lab=ref_36}
C {devices/lab_pin.sym} 1340 5380 0 0 {name=p2345 sig_type=std_logic lab=ref_36}
N 1460 5360 1460 5360 {lab=s36_22}
C {devices/lab_pin.sym} 1460 5360 0 0 {name=p2346 sig_type=std_logic lab=s36_22}
C {sg13g2_buf_16.sym} 1600 5360 0 0 {name=xb36_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 5360 1560 5360 {lab=s36_22}
C {devices/lab_pin.sym} 1560 5360 0 0 {name=p2347 sig_type=std_logic lab=s36_22}
N 1640 5360 1640 5360 {lab=g36_22}
C {devices/lab_pin.sym} 1640 5360 0 0 {name=p2348 sig_type=std_logic lab=g36_22}
C {sg13g2_inv_16.sym} 1760 5360 0 0 {name=xi36_22 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 5360 1720 5360 {lab=g36_22}
C {devices/lab_pin.sym} 1720 5360 0 0 {name=p2349 sig_type=std_logic lab=g36_22}
N 1800 5360 1800 5360 {lab=g36_22n}
C {devices/lab_pin.sym} 1800 5360 0 0 {name=p2350 sig_type=std_logic lab=g36_22n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 5360 0 0 {name=ms36_22
w=8u
l=8u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 5330 1980 5330 {lab=n36_22}
C {devices/lab_pin.sym} 1980 5330 0 0 {name=p2351 sig_type=std_logic lab=n36_22}
N 1940 5360 1940 5360 {lab=vg36}
C {devices/lab_pin.sym} 1940 5360 1 0 {name=p2352 sig_type=std_logic lab=vg36}
N 1980 5390 1980 5390 {lab=vss}
C {devices/lab_pin.sym} 1980 5390 0 0 {name=p2353 sig_type=std_logic lab=vss}
N 1980 5360 1980 5360 {lab=vss}
C {devices/lab_pin.sym} 1980 5360 0 0 {name=p2354 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 5360 0 0 {name=mc36_22
w=8u
l=8u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 5330 2140 5330 {lab=w36_22}
C {devices/lab_pin.sym} 2140 5330 0 0 {name=p2355 sig_type=std_logic lab=w36_22}
N 2100 5360 2100 5360 {lab=vcas}
C {devices/lab_pin.sym} 2100 5360 1 0 {name=p2356 sig_type=std_logic lab=vcas}
N 2140 5390 2140 5390 {lab=n36_22}
C {devices/lab_pin.sym} 2140 5390 0 0 {name=p2357 sig_type=std_logic lab=n36_22}
N 2140 5360 2140 5360 {lab=vss}
C {devices/lab_pin.sym} 2140 5360 0 0 {name=p2358 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5320 0 0 {name=mo36_22
w=8u
l=0.5u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5290 2300 5290 {lab=out}
C {devices/lab_pin.sym} 2300 5290 0 0 {name=p2359 sig_type=std_logic lab=out}
N 2260 5320 2260 5320 {lab=g36_22}
C {devices/lab_pin.sym} 2260 5320 1 0 {name=p2360 sig_type=std_logic lab=g36_22}
N 2300 5350 2300 5350 {lab=w36_22}
C {devices/lab_pin.sym} 2300 5350 0 0 {name=p2361 sig_type=std_logic lab=w36_22}
N 2300 5320 2300 5320 {lab=vss}
C {devices/lab_pin.sym} 2300 5320 0 0 {name=p2362 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5400 0 0 {name=md36_22
w=8u
l=0.5u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5370 2300 5370 {lab=dump}
C {devices/lab_pin.sym} 2300 5370 0 0 {name=p2363 sig_type=std_logic lab=dump}
N 2260 5400 2260 5400 {lab=g36_22n}
C {devices/lab_pin.sym} 2260 5400 1 0 {name=p2364 sig_type=std_logic lab=g36_22n}
N 2300 5430 2300 5430 {lab=w36_22}
C {devices/lab_pin.sym} 2300 5430 0 0 {name=p2365 sig_type=std_logic lab=w36_22}
N 2300 5400 2300 5400 {lab=vss}
C {devices/lab_pin.sym} 2300 5400 0 0 {name=p2366 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 5600 0 0 {name=xa36_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5580 1340 5580 {lab=b23}
C {devices/lab_pin.sym} 1340 5580 0 0 {name=p2367 sig_type=std_logic lab=b23}
N 1340 5620 1340 5620 {lab=ref_36}
C {devices/lab_pin.sym} 1340 5620 0 0 {name=p2368 sig_type=std_logic lab=ref_36}
N 1460 5600 1460 5600 {lab=s36_23}
C {devices/lab_pin.sym} 1460 5600 0 0 {name=p2369 sig_type=std_logic lab=s36_23}
C {sg13g2_buf_16.sym} 1600 5600 0 0 {name=xb36_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 5600 1560 5600 {lab=s36_23}
C {devices/lab_pin.sym} 1560 5600 0 0 {name=p2370 sig_type=std_logic lab=s36_23}
N 1640 5600 1640 5600 {lab=g36_23}
C {devices/lab_pin.sym} 1640 5600 0 0 {name=p2371 sig_type=std_logic lab=g36_23}
C {sg13g2_inv_16.sym} 1760 5600 0 0 {name=xi36_23 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 5600 1720 5600 {lab=g36_23}
C {devices/lab_pin.sym} 1720 5600 0 0 {name=p2372 sig_type=std_logic lab=g36_23}
N 1800 5600 1800 5600 {lab=g36_23n}
C {devices/lab_pin.sym} 1800 5600 0 0 {name=p2373 sig_type=std_logic lab=g36_23n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 5600 0 0 {name=ms36_23
w=8u
l=8u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 5570 1980 5570 {lab=n36_23}
C {devices/lab_pin.sym} 1980 5570 0 0 {name=p2374 sig_type=std_logic lab=n36_23}
N 1940 5600 1940 5600 {lab=vg36}
C {devices/lab_pin.sym} 1940 5600 1 0 {name=p2375 sig_type=std_logic lab=vg36}
N 1980 5630 1980 5630 {lab=vss}
C {devices/lab_pin.sym} 1980 5630 0 0 {name=p2376 sig_type=std_logic lab=vss}
N 1980 5600 1980 5600 {lab=vss}
C {devices/lab_pin.sym} 1980 5600 0 0 {name=p2377 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 5600 0 0 {name=mc36_23
w=8u
l=8u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 5570 2140 5570 {lab=w36_23}
C {devices/lab_pin.sym} 2140 5570 0 0 {name=p2378 sig_type=std_logic lab=w36_23}
N 2100 5600 2100 5600 {lab=vcas}
C {devices/lab_pin.sym} 2100 5600 1 0 {name=p2379 sig_type=std_logic lab=vcas}
N 2140 5630 2140 5630 {lab=n36_23}
C {devices/lab_pin.sym} 2140 5630 0 0 {name=p2380 sig_type=std_logic lab=n36_23}
N 2140 5600 2140 5600 {lab=vss}
C {devices/lab_pin.sym} 2140 5600 0 0 {name=p2381 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5560 0 0 {name=mo36_23
w=8u
l=0.5u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5530 2300 5530 {lab=out}
C {devices/lab_pin.sym} 2300 5530 0 0 {name=p2382 sig_type=std_logic lab=out}
N 2260 5560 2260 5560 {lab=g36_23}
C {devices/lab_pin.sym} 2260 5560 1 0 {name=p2383 sig_type=std_logic lab=g36_23}
N 2300 5590 2300 5590 {lab=w36_23}
C {devices/lab_pin.sym} 2300 5590 0 0 {name=p2384 sig_type=std_logic lab=w36_23}
N 2300 5560 2300 5560 {lab=vss}
C {devices/lab_pin.sym} 2300 5560 0 0 {name=p2385 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5640 0 0 {name=md36_23
w=8u
l=0.5u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5610 2300 5610 {lab=dump}
C {devices/lab_pin.sym} 2300 5610 0 0 {name=p2386 sig_type=std_logic lab=dump}
N 2260 5640 2260 5640 {lab=g36_23n}
C {devices/lab_pin.sym} 2260 5640 1 0 {name=p2387 sig_type=std_logic lab=g36_23n}
N 2300 5670 2300 5670 {lab=w36_23}
C {devices/lab_pin.sym} 2300 5670 0 0 {name=p2388 sig_type=std_logic lab=w36_23}
N 2300 5640 2300 5640 {lab=vss}
C {devices/lab_pin.sym} 2300 5640 0 0 {name=p2389 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 5840 0 0 {name=xa36_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 5820 1340 5820 {lab=b24}
C {devices/lab_pin.sym} 1340 5820 0 0 {name=p2390 sig_type=std_logic lab=b24}
N 1340 5860 1340 5860 {lab=ref_36}
C {devices/lab_pin.sym} 1340 5860 0 0 {name=p2391 sig_type=std_logic lab=ref_36}
N 1460 5840 1460 5840 {lab=s36_24}
C {devices/lab_pin.sym} 1460 5840 0 0 {name=p2392 sig_type=std_logic lab=s36_24}
C {sg13g2_buf_16.sym} 1600 5840 0 0 {name=xb36_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 5840 1560 5840 {lab=s36_24}
C {devices/lab_pin.sym} 1560 5840 0 0 {name=p2393 sig_type=std_logic lab=s36_24}
N 1640 5840 1640 5840 {lab=g36_24}
C {devices/lab_pin.sym} 1640 5840 0 0 {name=p2394 sig_type=std_logic lab=g36_24}
C {sg13g2_inv_16.sym} 1760 5840 0 0 {name=xi36_24 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 5840 1720 5840 {lab=g36_24}
C {devices/lab_pin.sym} 1720 5840 0 0 {name=p2395 sig_type=std_logic lab=g36_24}
N 1800 5840 1800 5840 {lab=g36_24n}
C {devices/lab_pin.sym} 1800 5840 0 0 {name=p2396 sig_type=std_logic lab=g36_24n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 5840 0 0 {name=ms36_24
w=8u
l=8u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 5810 1980 5810 {lab=n36_24}
C {devices/lab_pin.sym} 1980 5810 0 0 {name=p2397 sig_type=std_logic lab=n36_24}
N 1940 5840 1940 5840 {lab=vg36}
C {devices/lab_pin.sym} 1940 5840 1 0 {name=p2398 sig_type=std_logic lab=vg36}
N 1980 5870 1980 5870 {lab=vss}
C {devices/lab_pin.sym} 1980 5870 0 0 {name=p2399 sig_type=std_logic lab=vss}
N 1980 5840 1980 5840 {lab=vss}
C {devices/lab_pin.sym} 1980 5840 0 0 {name=p2400 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 5840 0 0 {name=mc36_24
w=8u
l=8u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 5810 2140 5810 {lab=w36_24}
C {devices/lab_pin.sym} 2140 5810 0 0 {name=p2401 sig_type=std_logic lab=w36_24}
N 2100 5840 2100 5840 {lab=vcas}
C {devices/lab_pin.sym} 2100 5840 1 0 {name=p2402 sig_type=std_logic lab=vcas}
N 2140 5870 2140 5870 {lab=n36_24}
C {devices/lab_pin.sym} 2140 5870 0 0 {name=p2403 sig_type=std_logic lab=n36_24}
N 2140 5840 2140 5840 {lab=vss}
C {devices/lab_pin.sym} 2140 5840 0 0 {name=p2404 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5800 0 0 {name=mo36_24
w=8u
l=0.5u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5770 2300 5770 {lab=out}
C {devices/lab_pin.sym} 2300 5770 0 0 {name=p2405 sig_type=std_logic lab=out}
N 2260 5800 2260 5800 {lab=g36_24}
C {devices/lab_pin.sym} 2260 5800 1 0 {name=p2406 sig_type=std_logic lab=g36_24}
N 2300 5830 2300 5830 {lab=w36_24}
C {devices/lab_pin.sym} 2300 5830 0 0 {name=p2407 sig_type=std_logic lab=w36_24}
N 2300 5800 2300 5800 {lab=vss}
C {devices/lab_pin.sym} 2300 5800 0 0 {name=p2408 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 5880 0 0 {name=md36_24
w=8u
l=0.5u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 5850 2300 5850 {lab=dump}
C {devices/lab_pin.sym} 2300 5850 0 0 {name=p2409 sig_type=std_logic lab=dump}
N 2260 5880 2260 5880 {lab=g36_24n}
C {devices/lab_pin.sym} 2260 5880 1 0 {name=p2410 sig_type=std_logic lab=g36_24n}
N 2300 5910 2300 5910 {lab=w36_24}
C {devices/lab_pin.sym} 2300 5910 0 0 {name=p2411 sig_type=std_logic lab=w36_24}
N 2300 5880 2300 5880 {lab=vss}
C {devices/lab_pin.sym} 2300 5880 0 0 {name=p2412 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 6080 0 0 {name=xa36_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6060 1340 6060 {lab=b25}
C {devices/lab_pin.sym} 1340 6060 0 0 {name=p2413 sig_type=std_logic lab=b25}
N 1340 6100 1340 6100 {lab=ref_36}
C {devices/lab_pin.sym} 1340 6100 0 0 {name=p2414 sig_type=std_logic lab=ref_36}
N 1460 6080 1460 6080 {lab=s36_25}
C {devices/lab_pin.sym} 1460 6080 0 0 {name=p2415 sig_type=std_logic lab=s36_25}
C {sg13g2_buf_16.sym} 1600 6080 0 0 {name=xb36_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 6080 1560 6080 {lab=s36_25}
C {devices/lab_pin.sym} 1560 6080 0 0 {name=p2416 sig_type=std_logic lab=s36_25}
N 1640 6080 1640 6080 {lab=g36_25}
C {devices/lab_pin.sym} 1640 6080 0 0 {name=p2417 sig_type=std_logic lab=g36_25}
C {sg13g2_inv_16.sym} 1760 6080 0 0 {name=xi36_25 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 6080 1720 6080 {lab=g36_25}
C {devices/lab_pin.sym} 1720 6080 0 0 {name=p2418 sig_type=std_logic lab=g36_25}
N 1800 6080 1800 6080 {lab=g36_25n}
C {devices/lab_pin.sym} 1800 6080 0 0 {name=p2419 sig_type=std_logic lab=g36_25n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 6080 0 0 {name=ms36_25
w=8u
l=8u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 6050 1980 6050 {lab=n36_25}
C {devices/lab_pin.sym} 1980 6050 0 0 {name=p2420 sig_type=std_logic lab=n36_25}
N 1940 6080 1940 6080 {lab=vg36}
C {devices/lab_pin.sym} 1940 6080 1 0 {name=p2421 sig_type=std_logic lab=vg36}
N 1980 6110 1980 6110 {lab=vss}
C {devices/lab_pin.sym} 1980 6110 0 0 {name=p2422 sig_type=std_logic lab=vss}
N 1980 6080 1980 6080 {lab=vss}
C {devices/lab_pin.sym} 1980 6080 0 0 {name=p2423 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 6080 0 0 {name=mc36_25
w=8u
l=8u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 6050 2140 6050 {lab=w36_25}
C {devices/lab_pin.sym} 2140 6050 0 0 {name=p2424 sig_type=std_logic lab=w36_25}
N 2100 6080 2100 6080 {lab=vcas}
C {devices/lab_pin.sym} 2100 6080 1 0 {name=p2425 sig_type=std_logic lab=vcas}
N 2140 6110 2140 6110 {lab=n36_25}
C {devices/lab_pin.sym} 2140 6110 0 0 {name=p2426 sig_type=std_logic lab=n36_25}
N 2140 6080 2140 6080 {lab=vss}
C {devices/lab_pin.sym} 2140 6080 0 0 {name=p2427 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6040 0 0 {name=mo36_25
w=8u
l=0.5u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6010 2300 6010 {lab=out}
C {devices/lab_pin.sym} 2300 6010 0 0 {name=p2428 sig_type=std_logic lab=out}
N 2260 6040 2260 6040 {lab=g36_25}
C {devices/lab_pin.sym} 2260 6040 1 0 {name=p2429 sig_type=std_logic lab=g36_25}
N 2300 6070 2300 6070 {lab=w36_25}
C {devices/lab_pin.sym} 2300 6070 0 0 {name=p2430 sig_type=std_logic lab=w36_25}
N 2300 6040 2300 6040 {lab=vss}
C {devices/lab_pin.sym} 2300 6040 0 0 {name=p2431 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6120 0 0 {name=md36_25
w=8u
l=0.5u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6090 2300 6090 {lab=dump}
C {devices/lab_pin.sym} 2300 6090 0 0 {name=p2432 sig_type=std_logic lab=dump}
N 2260 6120 2260 6120 {lab=g36_25n}
C {devices/lab_pin.sym} 2260 6120 1 0 {name=p2433 sig_type=std_logic lab=g36_25n}
N 2300 6150 2300 6150 {lab=w36_25}
C {devices/lab_pin.sym} 2300 6150 0 0 {name=p2434 sig_type=std_logic lab=w36_25}
N 2300 6120 2300 6120 {lab=vss}
C {devices/lab_pin.sym} 2300 6120 0 0 {name=p2435 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 6320 0 0 {name=xa36_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6300 1340 6300 {lab=b26}
C {devices/lab_pin.sym} 1340 6300 0 0 {name=p2436 sig_type=std_logic lab=b26}
N 1340 6340 1340 6340 {lab=ref_36}
C {devices/lab_pin.sym} 1340 6340 0 0 {name=p2437 sig_type=std_logic lab=ref_36}
N 1460 6320 1460 6320 {lab=s36_26}
C {devices/lab_pin.sym} 1460 6320 0 0 {name=p2438 sig_type=std_logic lab=s36_26}
C {sg13g2_buf_16.sym} 1600 6320 0 0 {name=xb36_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 6320 1560 6320 {lab=s36_26}
C {devices/lab_pin.sym} 1560 6320 0 0 {name=p2439 sig_type=std_logic lab=s36_26}
N 1640 6320 1640 6320 {lab=g36_26}
C {devices/lab_pin.sym} 1640 6320 0 0 {name=p2440 sig_type=std_logic lab=g36_26}
C {sg13g2_inv_16.sym} 1760 6320 0 0 {name=xi36_26 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 6320 1720 6320 {lab=g36_26}
C {devices/lab_pin.sym} 1720 6320 0 0 {name=p2441 sig_type=std_logic lab=g36_26}
N 1800 6320 1800 6320 {lab=g36_26n}
C {devices/lab_pin.sym} 1800 6320 0 0 {name=p2442 sig_type=std_logic lab=g36_26n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 6320 0 0 {name=ms36_26
w=8u
l=8u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 6290 1980 6290 {lab=n36_26}
C {devices/lab_pin.sym} 1980 6290 0 0 {name=p2443 sig_type=std_logic lab=n36_26}
N 1940 6320 1940 6320 {lab=vg36}
C {devices/lab_pin.sym} 1940 6320 1 0 {name=p2444 sig_type=std_logic lab=vg36}
N 1980 6350 1980 6350 {lab=vss}
C {devices/lab_pin.sym} 1980 6350 0 0 {name=p2445 sig_type=std_logic lab=vss}
N 1980 6320 1980 6320 {lab=vss}
C {devices/lab_pin.sym} 1980 6320 0 0 {name=p2446 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 6320 0 0 {name=mc36_26
w=8u
l=8u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 6290 2140 6290 {lab=w36_26}
C {devices/lab_pin.sym} 2140 6290 0 0 {name=p2447 sig_type=std_logic lab=w36_26}
N 2100 6320 2100 6320 {lab=vcas}
C {devices/lab_pin.sym} 2100 6320 1 0 {name=p2448 sig_type=std_logic lab=vcas}
N 2140 6350 2140 6350 {lab=n36_26}
C {devices/lab_pin.sym} 2140 6350 0 0 {name=p2449 sig_type=std_logic lab=n36_26}
N 2140 6320 2140 6320 {lab=vss}
C {devices/lab_pin.sym} 2140 6320 0 0 {name=p2450 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6280 0 0 {name=mo36_26
w=8u
l=0.5u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6250 2300 6250 {lab=out}
C {devices/lab_pin.sym} 2300 6250 0 0 {name=p2451 sig_type=std_logic lab=out}
N 2260 6280 2260 6280 {lab=g36_26}
C {devices/lab_pin.sym} 2260 6280 1 0 {name=p2452 sig_type=std_logic lab=g36_26}
N 2300 6310 2300 6310 {lab=w36_26}
C {devices/lab_pin.sym} 2300 6310 0 0 {name=p2453 sig_type=std_logic lab=w36_26}
N 2300 6280 2300 6280 {lab=vss}
C {devices/lab_pin.sym} 2300 6280 0 0 {name=p2454 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6360 0 0 {name=md36_26
w=8u
l=0.5u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6330 2300 6330 {lab=dump}
C {devices/lab_pin.sym} 2300 6330 0 0 {name=p2455 sig_type=std_logic lab=dump}
N 2260 6360 2260 6360 {lab=g36_26n}
C {devices/lab_pin.sym} 2260 6360 1 0 {name=p2456 sig_type=std_logic lab=g36_26n}
N 2300 6390 2300 6390 {lab=w36_26}
C {devices/lab_pin.sym} 2300 6390 0 0 {name=p2457 sig_type=std_logic lab=w36_26}
N 2300 6360 2300 6360 {lab=vss}
C {devices/lab_pin.sym} 2300 6360 0 0 {name=p2458 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 6560 0 0 {name=xa36_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6540 1340 6540 {lab=b27}
C {devices/lab_pin.sym} 1340 6540 0 0 {name=p2459 sig_type=std_logic lab=b27}
N 1340 6580 1340 6580 {lab=ref_36}
C {devices/lab_pin.sym} 1340 6580 0 0 {name=p2460 sig_type=std_logic lab=ref_36}
N 1460 6560 1460 6560 {lab=s36_27}
C {devices/lab_pin.sym} 1460 6560 0 0 {name=p2461 sig_type=std_logic lab=s36_27}
C {sg13g2_buf_16.sym} 1600 6560 0 0 {name=xb36_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 6560 1560 6560 {lab=s36_27}
C {devices/lab_pin.sym} 1560 6560 0 0 {name=p2462 sig_type=std_logic lab=s36_27}
N 1640 6560 1640 6560 {lab=g36_27}
C {devices/lab_pin.sym} 1640 6560 0 0 {name=p2463 sig_type=std_logic lab=g36_27}
C {sg13g2_inv_16.sym} 1760 6560 0 0 {name=xi36_27 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 6560 1720 6560 {lab=g36_27}
C {devices/lab_pin.sym} 1720 6560 0 0 {name=p2464 sig_type=std_logic lab=g36_27}
N 1800 6560 1800 6560 {lab=g36_27n}
C {devices/lab_pin.sym} 1800 6560 0 0 {name=p2465 sig_type=std_logic lab=g36_27n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 6560 0 0 {name=ms36_27
w=8u
l=8u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 6530 1980 6530 {lab=n36_27}
C {devices/lab_pin.sym} 1980 6530 0 0 {name=p2466 sig_type=std_logic lab=n36_27}
N 1940 6560 1940 6560 {lab=vg36}
C {devices/lab_pin.sym} 1940 6560 1 0 {name=p2467 sig_type=std_logic lab=vg36}
N 1980 6590 1980 6590 {lab=vss}
C {devices/lab_pin.sym} 1980 6590 0 0 {name=p2468 sig_type=std_logic lab=vss}
N 1980 6560 1980 6560 {lab=vss}
C {devices/lab_pin.sym} 1980 6560 0 0 {name=p2469 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 6560 0 0 {name=mc36_27
w=8u
l=8u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 6530 2140 6530 {lab=w36_27}
C {devices/lab_pin.sym} 2140 6530 0 0 {name=p2470 sig_type=std_logic lab=w36_27}
N 2100 6560 2100 6560 {lab=vcas}
C {devices/lab_pin.sym} 2100 6560 1 0 {name=p2471 sig_type=std_logic lab=vcas}
N 2140 6590 2140 6590 {lab=n36_27}
C {devices/lab_pin.sym} 2140 6590 0 0 {name=p2472 sig_type=std_logic lab=n36_27}
N 2140 6560 2140 6560 {lab=vss}
C {devices/lab_pin.sym} 2140 6560 0 0 {name=p2473 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6520 0 0 {name=mo36_27
w=8u
l=0.5u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6490 2300 6490 {lab=out}
C {devices/lab_pin.sym} 2300 6490 0 0 {name=p2474 sig_type=std_logic lab=out}
N 2260 6520 2260 6520 {lab=g36_27}
C {devices/lab_pin.sym} 2260 6520 1 0 {name=p2475 sig_type=std_logic lab=g36_27}
N 2300 6550 2300 6550 {lab=w36_27}
C {devices/lab_pin.sym} 2300 6550 0 0 {name=p2476 sig_type=std_logic lab=w36_27}
N 2300 6520 2300 6520 {lab=vss}
C {devices/lab_pin.sym} 2300 6520 0 0 {name=p2477 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6600 0 0 {name=md36_27
w=8u
l=0.5u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6570 2300 6570 {lab=dump}
C {devices/lab_pin.sym} 2300 6570 0 0 {name=p2478 sig_type=std_logic lab=dump}
N 2260 6600 2260 6600 {lab=g36_27n}
C {devices/lab_pin.sym} 2260 6600 1 0 {name=p2479 sig_type=std_logic lab=g36_27n}
N 2300 6630 2300 6630 {lab=w36_27}
C {devices/lab_pin.sym} 2300 6630 0 0 {name=p2480 sig_type=std_logic lab=w36_27}
N 2300 6600 2300 6600 {lab=vss}
C {devices/lab_pin.sym} 2300 6600 0 0 {name=p2481 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 6800 0 0 {name=xa36_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 6780 1340 6780 {lab=b28}
C {devices/lab_pin.sym} 1340 6780 0 0 {name=p2482 sig_type=std_logic lab=b28}
N 1340 6820 1340 6820 {lab=ref_36}
C {devices/lab_pin.sym} 1340 6820 0 0 {name=p2483 sig_type=std_logic lab=ref_36}
N 1460 6800 1460 6800 {lab=s36_28}
C {devices/lab_pin.sym} 1460 6800 0 0 {name=p2484 sig_type=std_logic lab=s36_28}
C {sg13g2_buf_16.sym} 1600 6800 0 0 {name=xb36_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 6800 1560 6800 {lab=s36_28}
C {devices/lab_pin.sym} 1560 6800 0 0 {name=p2485 sig_type=std_logic lab=s36_28}
N 1640 6800 1640 6800 {lab=g36_28}
C {devices/lab_pin.sym} 1640 6800 0 0 {name=p2486 sig_type=std_logic lab=g36_28}
C {sg13g2_inv_16.sym} 1760 6800 0 0 {name=xi36_28 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 6800 1720 6800 {lab=g36_28}
C {devices/lab_pin.sym} 1720 6800 0 0 {name=p2487 sig_type=std_logic lab=g36_28}
N 1800 6800 1800 6800 {lab=g36_28n}
C {devices/lab_pin.sym} 1800 6800 0 0 {name=p2488 sig_type=std_logic lab=g36_28n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 6800 0 0 {name=ms36_28
w=8u
l=8u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 6770 1980 6770 {lab=n36_28}
C {devices/lab_pin.sym} 1980 6770 0 0 {name=p2489 sig_type=std_logic lab=n36_28}
N 1940 6800 1940 6800 {lab=vg36}
C {devices/lab_pin.sym} 1940 6800 1 0 {name=p2490 sig_type=std_logic lab=vg36}
N 1980 6830 1980 6830 {lab=vss}
C {devices/lab_pin.sym} 1980 6830 0 0 {name=p2491 sig_type=std_logic lab=vss}
N 1980 6800 1980 6800 {lab=vss}
C {devices/lab_pin.sym} 1980 6800 0 0 {name=p2492 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 6800 0 0 {name=mc36_28
w=8u
l=8u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 6770 2140 6770 {lab=w36_28}
C {devices/lab_pin.sym} 2140 6770 0 0 {name=p2493 sig_type=std_logic lab=w36_28}
N 2100 6800 2100 6800 {lab=vcas}
C {devices/lab_pin.sym} 2100 6800 1 0 {name=p2494 sig_type=std_logic lab=vcas}
N 2140 6830 2140 6830 {lab=n36_28}
C {devices/lab_pin.sym} 2140 6830 0 0 {name=p2495 sig_type=std_logic lab=n36_28}
N 2140 6800 2140 6800 {lab=vss}
C {devices/lab_pin.sym} 2140 6800 0 0 {name=p2496 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6760 0 0 {name=mo36_28
w=8u
l=0.5u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6730 2300 6730 {lab=out}
C {devices/lab_pin.sym} 2300 6730 0 0 {name=p2497 sig_type=std_logic lab=out}
N 2260 6760 2260 6760 {lab=g36_28}
C {devices/lab_pin.sym} 2260 6760 1 0 {name=p2498 sig_type=std_logic lab=g36_28}
N 2300 6790 2300 6790 {lab=w36_28}
C {devices/lab_pin.sym} 2300 6790 0 0 {name=p2499 sig_type=std_logic lab=w36_28}
N 2300 6760 2300 6760 {lab=vss}
C {devices/lab_pin.sym} 2300 6760 0 0 {name=p2500 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 6840 0 0 {name=md36_28
w=8u
l=0.5u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6810 2300 6810 {lab=dump}
C {devices/lab_pin.sym} 2300 6810 0 0 {name=p2501 sig_type=std_logic lab=dump}
N 2260 6840 2260 6840 {lab=g36_28n}
C {devices/lab_pin.sym} 2260 6840 1 0 {name=p2502 sig_type=std_logic lab=g36_28n}
N 2300 6870 2300 6870 {lab=w36_28}
C {devices/lab_pin.sym} 2300 6870 0 0 {name=p2503 sig_type=std_logic lab=w36_28}
N 2300 6840 2300 6840 {lab=vss}
C {devices/lab_pin.sym} 2300 6840 0 0 {name=p2504 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 7040 0 0 {name=xa36_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7020 1340 7020 {lab=b29}
C {devices/lab_pin.sym} 1340 7020 0 0 {name=p2505 sig_type=std_logic lab=b29}
N 1340 7060 1340 7060 {lab=ref_36}
C {devices/lab_pin.sym} 1340 7060 0 0 {name=p2506 sig_type=std_logic lab=ref_36}
N 1460 7040 1460 7040 {lab=s36_29}
C {devices/lab_pin.sym} 1460 7040 0 0 {name=p2507 sig_type=std_logic lab=s36_29}
C {sg13g2_buf_16.sym} 1600 7040 0 0 {name=xb36_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 7040 1560 7040 {lab=s36_29}
C {devices/lab_pin.sym} 1560 7040 0 0 {name=p2508 sig_type=std_logic lab=s36_29}
N 1640 7040 1640 7040 {lab=g36_29}
C {devices/lab_pin.sym} 1640 7040 0 0 {name=p2509 sig_type=std_logic lab=g36_29}
C {sg13g2_inv_16.sym} 1760 7040 0 0 {name=xi36_29 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 7040 1720 7040 {lab=g36_29}
C {devices/lab_pin.sym} 1720 7040 0 0 {name=p2510 sig_type=std_logic lab=g36_29}
N 1800 7040 1800 7040 {lab=g36_29n}
C {devices/lab_pin.sym} 1800 7040 0 0 {name=p2511 sig_type=std_logic lab=g36_29n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 7040 0 0 {name=ms36_29
w=8u
l=8u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 7010 1980 7010 {lab=n36_29}
C {devices/lab_pin.sym} 1980 7010 0 0 {name=p2512 sig_type=std_logic lab=n36_29}
N 1940 7040 1940 7040 {lab=vg36}
C {devices/lab_pin.sym} 1940 7040 1 0 {name=p2513 sig_type=std_logic lab=vg36}
N 1980 7070 1980 7070 {lab=vss}
C {devices/lab_pin.sym} 1980 7070 0 0 {name=p2514 sig_type=std_logic lab=vss}
N 1980 7040 1980 7040 {lab=vss}
C {devices/lab_pin.sym} 1980 7040 0 0 {name=p2515 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 7040 0 0 {name=mc36_29
w=8u
l=8u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 7010 2140 7010 {lab=w36_29}
C {devices/lab_pin.sym} 2140 7010 0 0 {name=p2516 sig_type=std_logic lab=w36_29}
N 2100 7040 2100 7040 {lab=vcas}
C {devices/lab_pin.sym} 2100 7040 1 0 {name=p2517 sig_type=std_logic lab=vcas}
N 2140 7070 2140 7070 {lab=n36_29}
C {devices/lab_pin.sym} 2140 7070 0 0 {name=p2518 sig_type=std_logic lab=n36_29}
N 2140 7040 2140 7040 {lab=vss}
C {devices/lab_pin.sym} 2140 7040 0 0 {name=p2519 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7000 0 0 {name=mo36_29
w=8u
l=0.5u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 6970 2300 6970 {lab=out}
C {devices/lab_pin.sym} 2300 6970 0 0 {name=p2520 sig_type=std_logic lab=out}
N 2260 7000 2260 7000 {lab=g36_29}
C {devices/lab_pin.sym} 2260 7000 1 0 {name=p2521 sig_type=std_logic lab=g36_29}
N 2300 7030 2300 7030 {lab=w36_29}
C {devices/lab_pin.sym} 2300 7030 0 0 {name=p2522 sig_type=std_logic lab=w36_29}
N 2300 7000 2300 7000 {lab=vss}
C {devices/lab_pin.sym} 2300 7000 0 0 {name=p2523 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7080 0 0 {name=md36_29
w=8u
l=0.5u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7050 2300 7050 {lab=dump}
C {devices/lab_pin.sym} 2300 7050 0 0 {name=p2524 sig_type=std_logic lab=dump}
N 2260 7080 2260 7080 {lab=g36_29n}
C {devices/lab_pin.sym} 2260 7080 1 0 {name=p2525 sig_type=std_logic lab=g36_29n}
N 2300 7110 2300 7110 {lab=w36_29}
C {devices/lab_pin.sym} 2300 7110 0 0 {name=p2526 sig_type=std_logic lab=w36_29}
N 2300 7080 2300 7080 {lab=vss}
C {devices/lab_pin.sym} 2300 7080 0 0 {name=p2527 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 7280 0 0 {name=xa36_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7260 1340 7260 {lab=b30}
C {devices/lab_pin.sym} 1340 7260 0 0 {name=p2528 sig_type=std_logic lab=b30}
N 1340 7300 1340 7300 {lab=ref_36}
C {devices/lab_pin.sym} 1340 7300 0 0 {name=p2529 sig_type=std_logic lab=ref_36}
N 1460 7280 1460 7280 {lab=s36_30}
C {devices/lab_pin.sym} 1460 7280 0 0 {name=p2530 sig_type=std_logic lab=s36_30}
C {sg13g2_buf_16.sym} 1600 7280 0 0 {name=xb36_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 7280 1560 7280 {lab=s36_30}
C {devices/lab_pin.sym} 1560 7280 0 0 {name=p2531 sig_type=std_logic lab=s36_30}
N 1640 7280 1640 7280 {lab=g36_30}
C {devices/lab_pin.sym} 1640 7280 0 0 {name=p2532 sig_type=std_logic lab=g36_30}
C {sg13g2_inv_16.sym} 1760 7280 0 0 {name=xi36_30 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 7280 1720 7280 {lab=g36_30}
C {devices/lab_pin.sym} 1720 7280 0 0 {name=p2533 sig_type=std_logic lab=g36_30}
N 1800 7280 1800 7280 {lab=g36_30n}
C {devices/lab_pin.sym} 1800 7280 0 0 {name=p2534 sig_type=std_logic lab=g36_30n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 7280 0 0 {name=ms36_30
w=8u
l=8u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 7250 1980 7250 {lab=n36_30}
C {devices/lab_pin.sym} 1980 7250 0 0 {name=p2535 sig_type=std_logic lab=n36_30}
N 1940 7280 1940 7280 {lab=vg36}
C {devices/lab_pin.sym} 1940 7280 1 0 {name=p2536 sig_type=std_logic lab=vg36}
N 1980 7310 1980 7310 {lab=vss}
C {devices/lab_pin.sym} 1980 7310 0 0 {name=p2537 sig_type=std_logic lab=vss}
N 1980 7280 1980 7280 {lab=vss}
C {devices/lab_pin.sym} 1980 7280 0 0 {name=p2538 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 7280 0 0 {name=mc36_30
w=8u
l=8u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 7250 2140 7250 {lab=w36_30}
C {devices/lab_pin.sym} 2140 7250 0 0 {name=p2539 sig_type=std_logic lab=w36_30}
N 2100 7280 2100 7280 {lab=vcas}
C {devices/lab_pin.sym} 2100 7280 1 0 {name=p2540 sig_type=std_logic lab=vcas}
N 2140 7310 2140 7310 {lab=n36_30}
C {devices/lab_pin.sym} 2140 7310 0 0 {name=p2541 sig_type=std_logic lab=n36_30}
N 2140 7280 2140 7280 {lab=vss}
C {devices/lab_pin.sym} 2140 7280 0 0 {name=p2542 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7240 0 0 {name=mo36_30
w=8u
l=0.5u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7210 2300 7210 {lab=out}
C {devices/lab_pin.sym} 2300 7210 0 0 {name=p2543 sig_type=std_logic lab=out}
N 2260 7240 2260 7240 {lab=g36_30}
C {devices/lab_pin.sym} 2260 7240 1 0 {name=p2544 sig_type=std_logic lab=g36_30}
N 2300 7270 2300 7270 {lab=w36_30}
C {devices/lab_pin.sym} 2300 7270 0 0 {name=p2545 sig_type=std_logic lab=w36_30}
N 2300 7240 2300 7240 {lab=vss}
C {devices/lab_pin.sym} 2300 7240 0 0 {name=p2546 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7320 0 0 {name=md36_30
w=8u
l=0.5u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7290 2300 7290 {lab=dump}
C {devices/lab_pin.sym} 2300 7290 0 0 {name=p2547 sig_type=std_logic lab=dump}
N 2260 7320 2260 7320 {lab=g36_30n}
C {devices/lab_pin.sym} 2260 7320 1 0 {name=p2548 sig_type=std_logic lab=g36_30n}
N 2300 7350 2300 7350 {lab=w36_30}
C {devices/lab_pin.sym} 2300 7350 0 0 {name=p2549 sig_type=std_logic lab=w36_30}
N 2300 7320 2300 7320 {lab=vss}
C {devices/lab_pin.sym} 2300 7320 0 0 {name=p2550 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 7520 0 0 {name=xa36_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7500 1340 7500 {lab=b31}
C {devices/lab_pin.sym} 1340 7500 0 0 {name=p2551 sig_type=std_logic lab=b31}
N 1340 7540 1340 7540 {lab=ref_36}
C {devices/lab_pin.sym} 1340 7540 0 0 {name=p2552 sig_type=std_logic lab=ref_36}
N 1460 7520 1460 7520 {lab=s36_31}
C {devices/lab_pin.sym} 1460 7520 0 0 {name=p2553 sig_type=std_logic lab=s36_31}
C {sg13g2_buf_16.sym} 1600 7520 0 0 {name=xb36_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 7520 1560 7520 {lab=s36_31}
C {devices/lab_pin.sym} 1560 7520 0 0 {name=p2554 sig_type=std_logic lab=s36_31}
N 1640 7520 1640 7520 {lab=g36_31}
C {devices/lab_pin.sym} 1640 7520 0 0 {name=p2555 sig_type=std_logic lab=g36_31}
C {sg13g2_inv_16.sym} 1760 7520 0 0 {name=xi36_31 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 7520 1720 7520 {lab=g36_31}
C {devices/lab_pin.sym} 1720 7520 0 0 {name=p2556 sig_type=std_logic lab=g36_31}
N 1800 7520 1800 7520 {lab=g36_31n}
C {devices/lab_pin.sym} 1800 7520 0 0 {name=p2557 sig_type=std_logic lab=g36_31n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 7520 0 0 {name=ms36_31
w=8u
l=8u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 7490 1980 7490 {lab=n36_31}
C {devices/lab_pin.sym} 1980 7490 0 0 {name=p2558 sig_type=std_logic lab=n36_31}
N 1940 7520 1940 7520 {lab=vg36}
C {devices/lab_pin.sym} 1940 7520 1 0 {name=p2559 sig_type=std_logic lab=vg36}
N 1980 7550 1980 7550 {lab=vss}
C {devices/lab_pin.sym} 1980 7550 0 0 {name=p2560 sig_type=std_logic lab=vss}
N 1980 7520 1980 7520 {lab=vss}
C {devices/lab_pin.sym} 1980 7520 0 0 {name=p2561 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 7520 0 0 {name=mc36_31
w=8u
l=8u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 7490 2140 7490 {lab=w36_31}
C {devices/lab_pin.sym} 2140 7490 0 0 {name=p2562 sig_type=std_logic lab=w36_31}
N 2100 7520 2100 7520 {lab=vcas}
C {devices/lab_pin.sym} 2100 7520 1 0 {name=p2563 sig_type=std_logic lab=vcas}
N 2140 7550 2140 7550 {lab=n36_31}
C {devices/lab_pin.sym} 2140 7550 0 0 {name=p2564 sig_type=std_logic lab=n36_31}
N 2140 7520 2140 7520 {lab=vss}
C {devices/lab_pin.sym} 2140 7520 0 0 {name=p2565 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7480 0 0 {name=mo36_31
w=8u
l=0.5u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7450 2300 7450 {lab=out}
C {devices/lab_pin.sym} 2300 7450 0 0 {name=p2566 sig_type=std_logic lab=out}
N 2260 7480 2260 7480 {lab=g36_31}
C {devices/lab_pin.sym} 2260 7480 1 0 {name=p2567 sig_type=std_logic lab=g36_31}
N 2300 7510 2300 7510 {lab=w36_31}
C {devices/lab_pin.sym} 2300 7510 0 0 {name=p2568 sig_type=std_logic lab=w36_31}
N 2300 7480 2300 7480 {lab=vss}
C {devices/lab_pin.sym} 2300 7480 0 0 {name=p2569 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7560 0 0 {name=md36_31
w=8u
l=0.5u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7530 2300 7530 {lab=dump}
C {devices/lab_pin.sym} 2300 7530 0 0 {name=p2570 sig_type=std_logic lab=dump}
N 2260 7560 2260 7560 {lab=g36_31n}
C {devices/lab_pin.sym} 2260 7560 1 0 {name=p2571 sig_type=std_logic lab=g36_31n}
N 2300 7590 2300 7590 {lab=w36_31}
C {devices/lab_pin.sym} 2300 7590 0 0 {name=p2572 sig_type=std_logic lab=w36_31}
N 2300 7560 2300 7560 {lab=vss}
C {devices/lab_pin.sym} 2300 7560 0 0 {name=p2573 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 7760 0 0 {name=xa36_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7740 1340 7740 {lab=b32}
C {devices/lab_pin.sym} 1340 7740 0 0 {name=p2574 sig_type=std_logic lab=b32}
N 1340 7780 1340 7780 {lab=ref_36}
C {devices/lab_pin.sym} 1340 7780 0 0 {name=p2575 sig_type=std_logic lab=ref_36}
N 1460 7760 1460 7760 {lab=s36_32}
C {devices/lab_pin.sym} 1460 7760 0 0 {name=p2576 sig_type=std_logic lab=s36_32}
C {sg13g2_buf_16.sym} 1600 7760 0 0 {name=xb36_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 7760 1560 7760 {lab=s36_32}
C {devices/lab_pin.sym} 1560 7760 0 0 {name=p2577 sig_type=std_logic lab=s36_32}
N 1640 7760 1640 7760 {lab=g36_32}
C {devices/lab_pin.sym} 1640 7760 0 0 {name=p2578 sig_type=std_logic lab=g36_32}
C {sg13g2_inv_16.sym} 1760 7760 0 0 {name=xi36_32 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 7760 1720 7760 {lab=g36_32}
C {devices/lab_pin.sym} 1720 7760 0 0 {name=p2579 sig_type=std_logic lab=g36_32}
N 1800 7760 1800 7760 {lab=g36_32n}
C {devices/lab_pin.sym} 1800 7760 0 0 {name=p2580 sig_type=std_logic lab=g36_32n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 7760 0 0 {name=ms36_32
w=8u
l=8u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 7730 1980 7730 {lab=n36_32}
C {devices/lab_pin.sym} 1980 7730 0 0 {name=p2581 sig_type=std_logic lab=n36_32}
N 1940 7760 1940 7760 {lab=vg36}
C {devices/lab_pin.sym} 1940 7760 1 0 {name=p2582 sig_type=std_logic lab=vg36}
N 1980 7790 1980 7790 {lab=vss}
C {devices/lab_pin.sym} 1980 7790 0 0 {name=p2583 sig_type=std_logic lab=vss}
N 1980 7760 1980 7760 {lab=vss}
C {devices/lab_pin.sym} 1980 7760 0 0 {name=p2584 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 7760 0 0 {name=mc36_32
w=8u
l=8u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 7730 2140 7730 {lab=w36_32}
C {devices/lab_pin.sym} 2140 7730 0 0 {name=p2585 sig_type=std_logic lab=w36_32}
N 2100 7760 2100 7760 {lab=vcas}
C {devices/lab_pin.sym} 2100 7760 1 0 {name=p2586 sig_type=std_logic lab=vcas}
N 2140 7790 2140 7790 {lab=n36_32}
C {devices/lab_pin.sym} 2140 7790 0 0 {name=p2587 sig_type=std_logic lab=n36_32}
N 2140 7760 2140 7760 {lab=vss}
C {devices/lab_pin.sym} 2140 7760 0 0 {name=p2588 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7720 0 0 {name=mo36_32
w=8u
l=0.5u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7690 2300 7690 {lab=out}
C {devices/lab_pin.sym} 2300 7690 0 0 {name=p2589 sig_type=std_logic lab=out}
N 2260 7720 2260 7720 {lab=g36_32}
C {devices/lab_pin.sym} 2260 7720 1 0 {name=p2590 sig_type=std_logic lab=g36_32}
N 2300 7750 2300 7750 {lab=w36_32}
C {devices/lab_pin.sym} 2300 7750 0 0 {name=p2591 sig_type=std_logic lab=w36_32}
N 2300 7720 2300 7720 {lab=vss}
C {devices/lab_pin.sym} 2300 7720 0 0 {name=p2592 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7800 0 0 {name=md36_32
w=8u
l=0.5u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7770 2300 7770 {lab=dump}
C {devices/lab_pin.sym} 2300 7770 0 0 {name=p2593 sig_type=std_logic lab=dump}
N 2260 7800 2260 7800 {lab=g36_32n}
C {devices/lab_pin.sym} 2260 7800 1 0 {name=p2594 sig_type=std_logic lab=g36_32n}
N 2300 7830 2300 7830 {lab=w36_32}
C {devices/lab_pin.sym} 2300 7830 0 0 {name=p2595 sig_type=std_logic lab=w36_32}
N 2300 7800 2300 7800 {lab=vss}
C {devices/lab_pin.sym} 2300 7800 0 0 {name=p2596 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 8000 0 0 {name=xa36_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 7980 1340 7980 {lab=b33}
C {devices/lab_pin.sym} 1340 7980 0 0 {name=p2597 sig_type=std_logic lab=b33}
N 1340 8020 1340 8020 {lab=ref_36}
C {devices/lab_pin.sym} 1340 8020 0 0 {name=p2598 sig_type=std_logic lab=ref_36}
N 1460 8000 1460 8000 {lab=s36_33}
C {devices/lab_pin.sym} 1460 8000 0 0 {name=p2599 sig_type=std_logic lab=s36_33}
C {sg13g2_buf_16.sym} 1600 8000 0 0 {name=xb36_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 8000 1560 8000 {lab=s36_33}
C {devices/lab_pin.sym} 1560 8000 0 0 {name=p2600 sig_type=std_logic lab=s36_33}
N 1640 8000 1640 8000 {lab=g36_33}
C {devices/lab_pin.sym} 1640 8000 0 0 {name=p2601 sig_type=std_logic lab=g36_33}
C {sg13g2_inv_16.sym} 1760 8000 0 0 {name=xi36_33 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 8000 1720 8000 {lab=g36_33}
C {devices/lab_pin.sym} 1720 8000 0 0 {name=p2602 sig_type=std_logic lab=g36_33}
N 1800 8000 1800 8000 {lab=g36_33n}
C {devices/lab_pin.sym} 1800 8000 0 0 {name=p2603 sig_type=std_logic lab=g36_33n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 8000 0 0 {name=ms36_33
w=8u
l=8u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 7970 1980 7970 {lab=n36_33}
C {devices/lab_pin.sym} 1980 7970 0 0 {name=p2604 sig_type=std_logic lab=n36_33}
N 1940 8000 1940 8000 {lab=vg36}
C {devices/lab_pin.sym} 1940 8000 1 0 {name=p2605 sig_type=std_logic lab=vg36}
N 1980 8030 1980 8030 {lab=vss}
C {devices/lab_pin.sym} 1980 8030 0 0 {name=p2606 sig_type=std_logic lab=vss}
N 1980 8000 1980 8000 {lab=vss}
C {devices/lab_pin.sym} 1980 8000 0 0 {name=p2607 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 8000 0 0 {name=mc36_33
w=8u
l=8u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 7970 2140 7970 {lab=w36_33}
C {devices/lab_pin.sym} 2140 7970 0 0 {name=p2608 sig_type=std_logic lab=w36_33}
N 2100 8000 2100 8000 {lab=vcas}
C {devices/lab_pin.sym} 2100 8000 1 0 {name=p2609 sig_type=std_logic lab=vcas}
N 2140 8030 2140 8030 {lab=n36_33}
C {devices/lab_pin.sym} 2140 8030 0 0 {name=p2610 sig_type=std_logic lab=n36_33}
N 2140 8000 2140 8000 {lab=vss}
C {devices/lab_pin.sym} 2140 8000 0 0 {name=p2611 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 7960 0 0 {name=mo36_33
w=8u
l=0.5u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 7930 2300 7930 {lab=out}
C {devices/lab_pin.sym} 2300 7930 0 0 {name=p2612 sig_type=std_logic lab=out}
N 2260 7960 2260 7960 {lab=g36_33}
C {devices/lab_pin.sym} 2260 7960 1 0 {name=p2613 sig_type=std_logic lab=g36_33}
N 2300 7990 2300 7990 {lab=w36_33}
C {devices/lab_pin.sym} 2300 7990 0 0 {name=p2614 sig_type=std_logic lab=w36_33}
N 2300 7960 2300 7960 {lab=vss}
C {devices/lab_pin.sym} 2300 7960 0 0 {name=p2615 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8040 0 0 {name=md36_33
w=8u
l=0.5u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8010 2300 8010 {lab=dump}
C {devices/lab_pin.sym} 2300 8010 0 0 {name=p2616 sig_type=std_logic lab=dump}
N 2260 8040 2260 8040 {lab=g36_33n}
C {devices/lab_pin.sym} 2260 8040 1 0 {name=p2617 sig_type=std_logic lab=g36_33n}
N 2300 8070 2300 8070 {lab=w36_33}
C {devices/lab_pin.sym} 2300 8070 0 0 {name=p2618 sig_type=std_logic lab=w36_33}
N 2300 8040 2300 8040 {lab=vss}
C {devices/lab_pin.sym} 2300 8040 0 0 {name=p2619 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 8240 0 0 {name=xa36_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8220 1340 8220 {lab=b34}
C {devices/lab_pin.sym} 1340 8220 0 0 {name=p2620 sig_type=std_logic lab=b34}
N 1340 8260 1340 8260 {lab=ref_36}
C {devices/lab_pin.sym} 1340 8260 0 0 {name=p2621 sig_type=std_logic lab=ref_36}
N 1460 8240 1460 8240 {lab=s36_34}
C {devices/lab_pin.sym} 1460 8240 0 0 {name=p2622 sig_type=std_logic lab=s36_34}
C {sg13g2_buf_16.sym} 1600 8240 0 0 {name=xb36_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 8240 1560 8240 {lab=s36_34}
C {devices/lab_pin.sym} 1560 8240 0 0 {name=p2623 sig_type=std_logic lab=s36_34}
N 1640 8240 1640 8240 {lab=g36_34}
C {devices/lab_pin.sym} 1640 8240 0 0 {name=p2624 sig_type=std_logic lab=g36_34}
C {sg13g2_inv_16.sym} 1760 8240 0 0 {name=xi36_34 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 8240 1720 8240 {lab=g36_34}
C {devices/lab_pin.sym} 1720 8240 0 0 {name=p2625 sig_type=std_logic lab=g36_34}
N 1800 8240 1800 8240 {lab=g36_34n}
C {devices/lab_pin.sym} 1800 8240 0 0 {name=p2626 sig_type=std_logic lab=g36_34n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 8240 0 0 {name=ms36_34
w=8u
l=8u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 8210 1980 8210 {lab=n36_34}
C {devices/lab_pin.sym} 1980 8210 0 0 {name=p2627 sig_type=std_logic lab=n36_34}
N 1940 8240 1940 8240 {lab=vg36}
C {devices/lab_pin.sym} 1940 8240 1 0 {name=p2628 sig_type=std_logic lab=vg36}
N 1980 8270 1980 8270 {lab=vss}
C {devices/lab_pin.sym} 1980 8270 0 0 {name=p2629 sig_type=std_logic lab=vss}
N 1980 8240 1980 8240 {lab=vss}
C {devices/lab_pin.sym} 1980 8240 0 0 {name=p2630 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 8240 0 0 {name=mc36_34
w=8u
l=8u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 8210 2140 8210 {lab=w36_34}
C {devices/lab_pin.sym} 2140 8210 0 0 {name=p2631 sig_type=std_logic lab=w36_34}
N 2100 8240 2100 8240 {lab=vcas}
C {devices/lab_pin.sym} 2100 8240 1 0 {name=p2632 sig_type=std_logic lab=vcas}
N 2140 8270 2140 8270 {lab=n36_34}
C {devices/lab_pin.sym} 2140 8270 0 0 {name=p2633 sig_type=std_logic lab=n36_34}
N 2140 8240 2140 8240 {lab=vss}
C {devices/lab_pin.sym} 2140 8240 0 0 {name=p2634 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8200 0 0 {name=mo36_34
w=8u
l=0.5u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8170 2300 8170 {lab=out}
C {devices/lab_pin.sym} 2300 8170 0 0 {name=p2635 sig_type=std_logic lab=out}
N 2260 8200 2260 8200 {lab=g36_34}
C {devices/lab_pin.sym} 2260 8200 1 0 {name=p2636 sig_type=std_logic lab=g36_34}
N 2300 8230 2300 8230 {lab=w36_34}
C {devices/lab_pin.sym} 2300 8230 0 0 {name=p2637 sig_type=std_logic lab=w36_34}
N 2300 8200 2300 8200 {lab=vss}
C {devices/lab_pin.sym} 2300 8200 0 0 {name=p2638 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8280 0 0 {name=md36_34
w=8u
l=0.5u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8250 2300 8250 {lab=dump}
C {devices/lab_pin.sym} 2300 8250 0 0 {name=p2639 sig_type=std_logic lab=dump}
N 2260 8280 2260 8280 {lab=g36_34n}
C {devices/lab_pin.sym} 2260 8280 1 0 {name=p2640 sig_type=std_logic lab=g36_34n}
N 2300 8310 2300 8310 {lab=w36_34}
C {devices/lab_pin.sym} 2300 8310 0 0 {name=p2641 sig_type=std_logic lab=w36_34}
N 2300 8280 2300 8280 {lab=vss}
C {devices/lab_pin.sym} 2300 8280 0 0 {name=p2642 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 8480 0 0 {name=xa36_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8460 1340 8460 {lab=b35}
C {devices/lab_pin.sym} 1340 8460 0 0 {name=p2643 sig_type=std_logic lab=b35}
N 1340 8500 1340 8500 {lab=ref_36}
C {devices/lab_pin.sym} 1340 8500 0 0 {name=p2644 sig_type=std_logic lab=ref_36}
N 1460 8480 1460 8480 {lab=s36_35}
C {devices/lab_pin.sym} 1460 8480 0 0 {name=p2645 sig_type=std_logic lab=s36_35}
C {sg13g2_buf_16.sym} 1600 8480 0 0 {name=xb36_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 8480 1560 8480 {lab=s36_35}
C {devices/lab_pin.sym} 1560 8480 0 0 {name=p2646 sig_type=std_logic lab=s36_35}
N 1640 8480 1640 8480 {lab=g36_35}
C {devices/lab_pin.sym} 1640 8480 0 0 {name=p2647 sig_type=std_logic lab=g36_35}
C {sg13g2_inv_16.sym} 1760 8480 0 0 {name=xi36_35 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 8480 1720 8480 {lab=g36_35}
C {devices/lab_pin.sym} 1720 8480 0 0 {name=p2648 sig_type=std_logic lab=g36_35}
N 1800 8480 1800 8480 {lab=g36_35n}
C {devices/lab_pin.sym} 1800 8480 0 0 {name=p2649 sig_type=std_logic lab=g36_35n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 8480 0 0 {name=ms36_35
w=8u
l=8u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 8450 1980 8450 {lab=n36_35}
C {devices/lab_pin.sym} 1980 8450 0 0 {name=p2650 sig_type=std_logic lab=n36_35}
N 1940 8480 1940 8480 {lab=vg36}
C {devices/lab_pin.sym} 1940 8480 1 0 {name=p2651 sig_type=std_logic lab=vg36}
N 1980 8510 1980 8510 {lab=vss}
C {devices/lab_pin.sym} 1980 8510 0 0 {name=p2652 sig_type=std_logic lab=vss}
N 1980 8480 1980 8480 {lab=vss}
C {devices/lab_pin.sym} 1980 8480 0 0 {name=p2653 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 8480 0 0 {name=mc36_35
w=8u
l=8u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 8450 2140 8450 {lab=w36_35}
C {devices/lab_pin.sym} 2140 8450 0 0 {name=p2654 sig_type=std_logic lab=w36_35}
N 2100 8480 2100 8480 {lab=vcas}
C {devices/lab_pin.sym} 2100 8480 1 0 {name=p2655 sig_type=std_logic lab=vcas}
N 2140 8510 2140 8510 {lab=n36_35}
C {devices/lab_pin.sym} 2140 8510 0 0 {name=p2656 sig_type=std_logic lab=n36_35}
N 2140 8480 2140 8480 {lab=vss}
C {devices/lab_pin.sym} 2140 8480 0 0 {name=p2657 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8440 0 0 {name=mo36_35
w=8u
l=0.5u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8410 2300 8410 {lab=out}
C {devices/lab_pin.sym} 2300 8410 0 0 {name=p2658 sig_type=std_logic lab=out}
N 2260 8440 2260 8440 {lab=g36_35}
C {devices/lab_pin.sym} 2260 8440 1 0 {name=p2659 sig_type=std_logic lab=g36_35}
N 2300 8470 2300 8470 {lab=w36_35}
C {devices/lab_pin.sym} 2300 8470 0 0 {name=p2660 sig_type=std_logic lab=w36_35}
N 2300 8440 2300 8440 {lab=vss}
C {devices/lab_pin.sym} 2300 8440 0 0 {name=p2661 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8520 0 0 {name=md36_35
w=8u
l=0.5u
ng=1
m=256
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8490 2300 8490 {lab=dump}
C {devices/lab_pin.sym} 2300 8490 0 0 {name=p2662 sig_type=std_logic lab=dump}
N 2260 8520 2260 8520 {lab=g36_35n}
C {devices/lab_pin.sym} 2260 8520 1 0 {name=p2663 sig_type=std_logic lab=g36_35n}
N 2300 8550 2300 8550 {lab=w36_35}
C {devices/lab_pin.sym} 2300 8550 0 0 {name=p2664 sig_type=std_logic lab=w36_35}
N 2300 8520 2300 8520 {lab=vss}
C {devices/lab_pin.sym} 2300 8520 0 0 {name=p2665 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 8720 0 0 {name=xa36_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8700 1340 8700 {lab=b36}
C {devices/lab_pin.sym} 1340 8700 0 0 {name=p2666 sig_type=std_logic lab=b36}
N 1340 8740 1340 8740 {lab=ref_36}
C {devices/lab_pin.sym} 1340 8740 0 0 {name=p2667 sig_type=std_logic lab=ref_36}
N 1460 8720 1460 8720 {lab=s36_36}
C {devices/lab_pin.sym} 1460 8720 0 0 {name=p2668 sig_type=std_logic lab=s36_36}
C {sg13g2_buf_16.sym} 1600 8720 0 0 {name=xb36_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 8720 1560 8720 {lab=s36_36}
C {devices/lab_pin.sym} 1560 8720 0 0 {name=p2669 sig_type=std_logic lab=s36_36}
N 1640 8720 1640 8720 {lab=g36_36}
C {devices/lab_pin.sym} 1640 8720 0 0 {name=p2670 sig_type=std_logic lab=g36_36}
C {sg13g2_inv_16.sym} 1760 8720 0 0 {name=xi36_36 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 8720 1720 8720 {lab=g36_36}
C {devices/lab_pin.sym} 1720 8720 0 0 {name=p2671 sig_type=std_logic lab=g36_36}
N 1800 8720 1800 8720 {lab=g36_36n}
C {devices/lab_pin.sym} 1800 8720 0 0 {name=p2672 sig_type=std_logic lab=g36_36n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 8720 0 0 {name=ms36_36
w=8u
l=8u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 8690 1980 8690 {lab=n36_36}
C {devices/lab_pin.sym} 1980 8690 0 0 {name=p2673 sig_type=std_logic lab=n36_36}
N 1940 8720 1940 8720 {lab=vg36}
C {devices/lab_pin.sym} 1940 8720 1 0 {name=p2674 sig_type=std_logic lab=vg36}
N 1980 8750 1980 8750 {lab=vss}
C {devices/lab_pin.sym} 1980 8750 0 0 {name=p2675 sig_type=std_logic lab=vss}
N 1980 8720 1980 8720 {lab=vss}
C {devices/lab_pin.sym} 1980 8720 0 0 {name=p2676 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 8720 0 0 {name=mc36_36
w=8u
l=8u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 8690 2140 8690 {lab=w36_36}
C {devices/lab_pin.sym} 2140 8690 0 0 {name=p2677 sig_type=std_logic lab=w36_36}
N 2100 8720 2100 8720 {lab=vcas}
C {devices/lab_pin.sym} 2100 8720 1 0 {name=p2678 sig_type=std_logic lab=vcas}
N 2140 8750 2140 8750 {lab=n36_36}
C {devices/lab_pin.sym} 2140 8750 0 0 {name=p2679 sig_type=std_logic lab=n36_36}
N 2140 8720 2140 8720 {lab=vss}
C {devices/lab_pin.sym} 2140 8720 0 0 {name=p2680 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8680 0 0 {name=mo36_36
w=8u
l=0.5u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8650 2300 8650 {lab=out}
C {devices/lab_pin.sym} 2300 8650 0 0 {name=p2681 sig_type=std_logic lab=out}
N 2260 8680 2260 8680 {lab=g36_36}
C {devices/lab_pin.sym} 2260 8680 1 0 {name=p2682 sig_type=std_logic lab=g36_36}
N 2300 8710 2300 8710 {lab=w36_36}
C {devices/lab_pin.sym} 2300 8710 0 0 {name=p2683 sig_type=std_logic lab=w36_36}
N 2300 8680 2300 8680 {lab=vss}
C {devices/lab_pin.sym} 2300 8680 0 0 {name=p2684 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8760 0 0 {name=md36_36
w=8u
l=0.5u
ng=1
m=255
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8730 2300 8730 {lab=dump}
C {devices/lab_pin.sym} 2300 8730 0 0 {name=p2685 sig_type=std_logic lab=dump}
N 2260 8760 2260 8760 {lab=g36_36n}
C {devices/lab_pin.sym} 2260 8760 1 0 {name=p2686 sig_type=std_logic lab=g36_36n}
N 2300 8790 2300 8790 {lab=w36_36}
C {devices/lab_pin.sym} 2300 8790 0 0 {name=p2687 sig_type=std_logic lab=w36_36}
N 2300 8760 2300 8760 {lab=vss}
C {devices/lab_pin.sym} 2300 8760 0 0 {name=p2688 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 8960 0 0 {name=xa36_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 8940 1340 8940 {lab=b37}
C {devices/lab_pin.sym} 1340 8940 0 0 {name=p2689 sig_type=std_logic lab=b37}
N 1340 8980 1340 8980 {lab=ref_36}
C {devices/lab_pin.sym} 1340 8980 0 0 {name=p2690 sig_type=std_logic lab=ref_36}
N 1460 8960 1460 8960 {lab=s36_37}
C {devices/lab_pin.sym} 1460 8960 0 0 {name=p2691 sig_type=std_logic lab=s36_37}
C {sg13g2_buf_16.sym} 1600 8960 0 0 {name=xb36_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 8960 1560 8960 {lab=s36_37}
C {devices/lab_pin.sym} 1560 8960 0 0 {name=p2692 sig_type=std_logic lab=s36_37}
N 1640 8960 1640 8960 {lab=g36_37}
C {devices/lab_pin.sym} 1640 8960 0 0 {name=p2693 sig_type=std_logic lab=g36_37}
C {sg13g2_inv_16.sym} 1760 8960 0 0 {name=xi36_37 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 8960 1720 8960 {lab=g36_37}
C {devices/lab_pin.sym} 1720 8960 0 0 {name=p2694 sig_type=std_logic lab=g36_37}
N 1800 8960 1800 8960 {lab=g36_37n}
C {devices/lab_pin.sym} 1800 8960 0 0 {name=p2695 sig_type=std_logic lab=g36_37n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 8960 0 0 {name=ms36_37
w=8u
l=8u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 8930 1980 8930 {lab=n36_37}
C {devices/lab_pin.sym} 1980 8930 0 0 {name=p2696 sig_type=std_logic lab=n36_37}
N 1940 8960 1940 8960 {lab=vg36}
C {devices/lab_pin.sym} 1940 8960 1 0 {name=p2697 sig_type=std_logic lab=vg36}
N 1980 8990 1980 8990 {lab=vss}
C {devices/lab_pin.sym} 1980 8990 0 0 {name=p2698 sig_type=std_logic lab=vss}
N 1980 8960 1980 8960 {lab=vss}
C {devices/lab_pin.sym} 1980 8960 0 0 {name=p2699 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 8960 0 0 {name=mc36_37
w=8u
l=8u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 8930 2140 8930 {lab=w36_37}
C {devices/lab_pin.sym} 2140 8930 0 0 {name=p2700 sig_type=std_logic lab=w36_37}
N 2100 8960 2100 8960 {lab=vcas}
C {devices/lab_pin.sym} 2100 8960 1 0 {name=p2701 sig_type=std_logic lab=vcas}
N 2140 8990 2140 8990 {lab=n36_37}
C {devices/lab_pin.sym} 2140 8990 0 0 {name=p2702 sig_type=std_logic lab=n36_37}
N 2140 8960 2140 8960 {lab=vss}
C {devices/lab_pin.sym} 2140 8960 0 0 {name=p2703 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 8920 0 0 {name=mo36_37
w=8u
l=0.5u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8890 2300 8890 {lab=out}
C {devices/lab_pin.sym} 2300 8890 0 0 {name=p2704 sig_type=std_logic lab=out}
N 2260 8920 2260 8920 {lab=g36_37}
C {devices/lab_pin.sym} 2260 8920 1 0 {name=p2705 sig_type=std_logic lab=g36_37}
N 2300 8950 2300 8950 {lab=w36_37}
C {devices/lab_pin.sym} 2300 8950 0 0 {name=p2706 sig_type=std_logic lab=w36_37}
N 2300 8920 2300 8920 {lab=vss}
C {devices/lab_pin.sym} 2300 8920 0 0 {name=p2707 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9000 0 0 {name=md36_37
w=8u
l=0.5u
ng=1
m=251
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 8970 2300 8970 {lab=dump}
C {devices/lab_pin.sym} 2300 8970 0 0 {name=p2708 sig_type=std_logic lab=dump}
N 2260 9000 2260 9000 {lab=g36_37n}
C {devices/lab_pin.sym} 2260 9000 1 0 {name=p2709 sig_type=std_logic lab=g36_37n}
N 2300 9030 2300 9030 {lab=w36_37}
C {devices/lab_pin.sym} 2300 9030 0 0 {name=p2710 sig_type=std_logic lab=w36_37}
N 2300 9000 2300 9000 {lab=vss}
C {devices/lab_pin.sym} 2300 9000 0 0 {name=p2711 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 9200 0 0 {name=xa36_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 9180 1340 9180 {lab=b38}
C {devices/lab_pin.sym} 1340 9180 0 0 {name=p2712 sig_type=std_logic lab=b38}
N 1340 9220 1340 9220 {lab=ref_36}
C {devices/lab_pin.sym} 1340 9220 0 0 {name=p2713 sig_type=std_logic lab=ref_36}
N 1460 9200 1460 9200 {lab=s36_38}
C {devices/lab_pin.sym} 1460 9200 0 0 {name=p2714 sig_type=std_logic lab=s36_38}
C {sg13g2_buf_16.sym} 1600 9200 0 0 {name=xb36_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 9200 1560 9200 {lab=s36_38}
C {devices/lab_pin.sym} 1560 9200 0 0 {name=p2715 sig_type=std_logic lab=s36_38}
N 1640 9200 1640 9200 {lab=g36_38}
C {devices/lab_pin.sym} 1640 9200 0 0 {name=p2716 sig_type=std_logic lab=g36_38}
C {sg13g2_inv_16.sym} 1760 9200 0 0 {name=xi36_38 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 9200 1720 9200 {lab=g36_38}
C {devices/lab_pin.sym} 1720 9200 0 0 {name=p2717 sig_type=std_logic lab=g36_38}
N 1800 9200 1800 9200 {lab=g36_38n}
C {devices/lab_pin.sym} 1800 9200 0 0 {name=p2718 sig_type=std_logic lab=g36_38n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 9200 0 0 {name=ms36_38
w=8u
l=8u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 9170 1980 9170 {lab=n36_38}
C {devices/lab_pin.sym} 1980 9170 0 0 {name=p2719 sig_type=std_logic lab=n36_38}
N 1940 9200 1940 9200 {lab=vg36}
C {devices/lab_pin.sym} 1940 9200 1 0 {name=p2720 sig_type=std_logic lab=vg36}
N 1980 9230 1980 9230 {lab=vss}
C {devices/lab_pin.sym} 1980 9230 0 0 {name=p2721 sig_type=std_logic lab=vss}
N 1980 9200 1980 9200 {lab=vss}
C {devices/lab_pin.sym} 1980 9200 0 0 {name=p2722 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 9200 0 0 {name=mc36_38
w=8u
l=8u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 9170 2140 9170 {lab=w36_38}
C {devices/lab_pin.sym} 2140 9170 0 0 {name=p2723 sig_type=std_logic lab=w36_38}
N 2100 9200 2100 9200 {lab=vcas}
C {devices/lab_pin.sym} 2100 9200 1 0 {name=p2724 sig_type=std_logic lab=vcas}
N 2140 9230 2140 9230 {lab=n36_38}
C {devices/lab_pin.sym} 2140 9230 0 0 {name=p2725 sig_type=std_logic lab=n36_38}
N 2140 9200 2140 9200 {lab=vss}
C {devices/lab_pin.sym} 2140 9200 0 0 {name=p2726 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9160 0 0 {name=mo36_38
w=8u
l=0.5u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9130 2300 9130 {lab=out}
C {devices/lab_pin.sym} 2300 9130 0 0 {name=p2727 sig_type=std_logic lab=out}
N 2260 9160 2260 9160 {lab=g36_38}
C {devices/lab_pin.sym} 2260 9160 1 0 {name=p2728 sig_type=std_logic lab=g36_38}
N 2300 9190 2300 9190 {lab=w36_38}
C {devices/lab_pin.sym} 2300 9190 0 0 {name=p2729 sig_type=std_logic lab=w36_38}
N 2300 9160 2300 9160 {lab=vss}
C {devices/lab_pin.sym} 2300 9160 0 0 {name=p2730 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9240 0 0 {name=md36_38
w=8u
l=0.5u
ng=1
m=245
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9210 2300 9210 {lab=dump}
C {devices/lab_pin.sym} 2300 9210 0 0 {name=p2731 sig_type=std_logic lab=dump}
N 2260 9240 2260 9240 {lab=g36_38n}
C {devices/lab_pin.sym} 2260 9240 1 0 {name=p2732 sig_type=std_logic lab=g36_38n}
N 2300 9270 2300 9270 {lab=w36_38}
C {devices/lab_pin.sym} 2300 9270 0 0 {name=p2733 sig_type=std_logic lab=w36_38}
N 2300 9240 2300 9240 {lab=vss}
C {devices/lab_pin.sym} 2300 9240 0 0 {name=p2734 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 9440 0 0 {name=xa36_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 9420 1340 9420 {lab=b39}
C {devices/lab_pin.sym} 1340 9420 0 0 {name=p2735 sig_type=std_logic lab=b39}
N 1340 9460 1340 9460 {lab=ref_36}
C {devices/lab_pin.sym} 1340 9460 0 0 {name=p2736 sig_type=std_logic lab=ref_36}
N 1460 9440 1460 9440 {lab=s36_39}
C {devices/lab_pin.sym} 1460 9440 0 0 {name=p2737 sig_type=std_logic lab=s36_39}
C {sg13g2_buf_16.sym} 1600 9440 0 0 {name=xb36_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 9440 1560 9440 {lab=s36_39}
C {devices/lab_pin.sym} 1560 9440 0 0 {name=p2738 sig_type=std_logic lab=s36_39}
N 1640 9440 1640 9440 {lab=g36_39}
C {devices/lab_pin.sym} 1640 9440 0 0 {name=p2739 sig_type=std_logic lab=g36_39}
C {sg13g2_inv_16.sym} 1760 9440 0 0 {name=xi36_39 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 9440 1720 9440 {lab=g36_39}
C {devices/lab_pin.sym} 1720 9440 0 0 {name=p2740 sig_type=std_logic lab=g36_39}
N 1800 9440 1800 9440 {lab=g36_39n}
C {devices/lab_pin.sym} 1800 9440 0 0 {name=p2741 sig_type=std_logic lab=g36_39n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 9440 0 0 {name=ms36_39
w=8u
l=8u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 9410 1980 9410 {lab=n36_39}
C {devices/lab_pin.sym} 1980 9410 0 0 {name=p2742 sig_type=std_logic lab=n36_39}
N 1940 9440 1940 9440 {lab=vg36}
C {devices/lab_pin.sym} 1940 9440 1 0 {name=p2743 sig_type=std_logic lab=vg36}
N 1980 9470 1980 9470 {lab=vss}
C {devices/lab_pin.sym} 1980 9470 0 0 {name=p2744 sig_type=std_logic lab=vss}
N 1980 9440 1980 9440 {lab=vss}
C {devices/lab_pin.sym} 1980 9440 0 0 {name=p2745 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 9440 0 0 {name=mc36_39
w=8u
l=8u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 9410 2140 9410 {lab=w36_39}
C {devices/lab_pin.sym} 2140 9410 0 0 {name=p2746 sig_type=std_logic lab=w36_39}
N 2100 9440 2100 9440 {lab=vcas}
C {devices/lab_pin.sym} 2100 9440 1 0 {name=p2747 sig_type=std_logic lab=vcas}
N 2140 9470 2140 9470 {lab=n36_39}
C {devices/lab_pin.sym} 2140 9470 0 0 {name=p2748 sig_type=std_logic lab=n36_39}
N 2140 9440 2140 9440 {lab=vss}
C {devices/lab_pin.sym} 2140 9440 0 0 {name=p2749 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9400 0 0 {name=mo36_39
w=8u
l=0.5u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9370 2300 9370 {lab=out}
C {devices/lab_pin.sym} 2300 9370 0 0 {name=p2750 sig_type=std_logic lab=out}
N 2260 9400 2260 9400 {lab=g36_39}
C {devices/lab_pin.sym} 2260 9400 1 0 {name=p2751 sig_type=std_logic lab=g36_39}
N 2300 9430 2300 9430 {lab=w36_39}
C {devices/lab_pin.sym} 2300 9430 0 0 {name=p2752 sig_type=std_logic lab=w36_39}
N 2300 9400 2300 9400 {lab=vss}
C {devices/lab_pin.sym} 2300 9400 0 0 {name=p2753 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9480 0 0 {name=md36_39
w=8u
l=0.5u
ng=1
m=236
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9450 2300 9450 {lab=dump}
C {devices/lab_pin.sym} 2300 9450 0 0 {name=p2754 sig_type=std_logic lab=dump}
N 2260 9480 2260 9480 {lab=g36_39n}
C {devices/lab_pin.sym} 2260 9480 1 0 {name=p2755 sig_type=std_logic lab=g36_39n}
N 2300 9510 2300 9510 {lab=w36_39}
C {devices/lab_pin.sym} 2300 9510 0 0 {name=p2756 sig_type=std_logic lab=w36_39}
N 2300 9480 2300 9480 {lab=vss}
C {devices/lab_pin.sym} 2300 9480 0 0 {name=p2757 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 9680 0 0 {name=xa36_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 9660 1340 9660 {lab=b40}
C {devices/lab_pin.sym} 1340 9660 0 0 {name=p2758 sig_type=std_logic lab=b40}
N 1340 9700 1340 9700 {lab=ref_36}
C {devices/lab_pin.sym} 1340 9700 0 0 {name=p2759 sig_type=std_logic lab=ref_36}
N 1460 9680 1460 9680 {lab=s36_40}
C {devices/lab_pin.sym} 1460 9680 0 0 {name=p2760 sig_type=std_logic lab=s36_40}
C {sg13g2_buf_16.sym} 1600 9680 0 0 {name=xb36_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 9680 1560 9680 {lab=s36_40}
C {devices/lab_pin.sym} 1560 9680 0 0 {name=p2761 sig_type=std_logic lab=s36_40}
N 1640 9680 1640 9680 {lab=g36_40}
C {devices/lab_pin.sym} 1640 9680 0 0 {name=p2762 sig_type=std_logic lab=g36_40}
C {sg13g2_inv_16.sym} 1760 9680 0 0 {name=xi36_40 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 9680 1720 9680 {lab=g36_40}
C {devices/lab_pin.sym} 1720 9680 0 0 {name=p2763 sig_type=std_logic lab=g36_40}
N 1800 9680 1800 9680 {lab=g36_40n}
C {devices/lab_pin.sym} 1800 9680 0 0 {name=p2764 sig_type=std_logic lab=g36_40n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 9680 0 0 {name=ms36_40
w=8u
l=8u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 9650 1980 9650 {lab=n36_40}
C {devices/lab_pin.sym} 1980 9650 0 0 {name=p2765 sig_type=std_logic lab=n36_40}
N 1940 9680 1940 9680 {lab=vg36}
C {devices/lab_pin.sym} 1940 9680 1 0 {name=p2766 sig_type=std_logic lab=vg36}
N 1980 9710 1980 9710 {lab=vss}
C {devices/lab_pin.sym} 1980 9710 0 0 {name=p2767 sig_type=std_logic lab=vss}
N 1980 9680 1980 9680 {lab=vss}
C {devices/lab_pin.sym} 1980 9680 0 0 {name=p2768 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 9680 0 0 {name=mc36_40
w=8u
l=8u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 9650 2140 9650 {lab=w36_40}
C {devices/lab_pin.sym} 2140 9650 0 0 {name=p2769 sig_type=std_logic lab=w36_40}
N 2100 9680 2100 9680 {lab=vcas}
C {devices/lab_pin.sym} 2100 9680 1 0 {name=p2770 sig_type=std_logic lab=vcas}
N 2140 9710 2140 9710 {lab=n36_40}
C {devices/lab_pin.sym} 2140 9710 0 0 {name=p2771 sig_type=std_logic lab=n36_40}
N 2140 9680 2140 9680 {lab=vss}
C {devices/lab_pin.sym} 2140 9680 0 0 {name=p2772 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9640 0 0 {name=mo36_40
w=8u
l=0.5u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9610 2300 9610 {lab=out}
C {devices/lab_pin.sym} 2300 9610 0 0 {name=p2773 sig_type=std_logic lab=out}
N 2260 9640 2260 9640 {lab=g36_40}
C {devices/lab_pin.sym} 2260 9640 1 0 {name=p2774 sig_type=std_logic lab=g36_40}
N 2300 9670 2300 9670 {lab=w36_40}
C {devices/lab_pin.sym} 2300 9670 0 0 {name=p2775 sig_type=std_logic lab=w36_40}
N 2300 9640 2300 9640 {lab=vss}
C {devices/lab_pin.sym} 2300 9640 0 0 {name=p2776 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9720 0 0 {name=md36_40
w=8u
l=0.5u
ng=1
m=226
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9690 2300 9690 {lab=dump}
C {devices/lab_pin.sym} 2300 9690 0 0 {name=p2777 sig_type=std_logic lab=dump}
N 2260 9720 2260 9720 {lab=g36_40n}
C {devices/lab_pin.sym} 2260 9720 1 0 {name=p2778 sig_type=std_logic lab=g36_40n}
N 2300 9750 2300 9750 {lab=w36_40}
C {devices/lab_pin.sym} 2300 9750 0 0 {name=p2779 sig_type=std_logic lab=w36_40}
N 2300 9720 2300 9720 {lab=vss}
C {devices/lab_pin.sym} 2300 9720 0 0 {name=p2780 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 9920 0 0 {name=xa36_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 9900 1340 9900 {lab=b41}
C {devices/lab_pin.sym} 1340 9900 0 0 {name=p2781 sig_type=std_logic lab=b41}
N 1340 9940 1340 9940 {lab=ref_36}
C {devices/lab_pin.sym} 1340 9940 0 0 {name=p2782 sig_type=std_logic lab=ref_36}
N 1460 9920 1460 9920 {lab=s36_41}
C {devices/lab_pin.sym} 1460 9920 0 0 {name=p2783 sig_type=std_logic lab=s36_41}
C {sg13g2_buf_16.sym} 1600 9920 0 0 {name=xb36_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 9920 1560 9920 {lab=s36_41}
C {devices/lab_pin.sym} 1560 9920 0 0 {name=p2784 sig_type=std_logic lab=s36_41}
N 1640 9920 1640 9920 {lab=g36_41}
C {devices/lab_pin.sym} 1640 9920 0 0 {name=p2785 sig_type=std_logic lab=g36_41}
C {sg13g2_inv_16.sym} 1760 9920 0 0 {name=xi36_41 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 9920 1720 9920 {lab=g36_41}
C {devices/lab_pin.sym} 1720 9920 0 0 {name=p2786 sig_type=std_logic lab=g36_41}
N 1800 9920 1800 9920 {lab=g36_41n}
C {devices/lab_pin.sym} 1800 9920 0 0 {name=p2787 sig_type=std_logic lab=g36_41n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 9920 0 0 {name=ms36_41
w=8u
l=8u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 9890 1980 9890 {lab=n36_41}
C {devices/lab_pin.sym} 1980 9890 0 0 {name=p2788 sig_type=std_logic lab=n36_41}
N 1940 9920 1940 9920 {lab=vg36}
C {devices/lab_pin.sym} 1940 9920 1 0 {name=p2789 sig_type=std_logic lab=vg36}
N 1980 9950 1980 9950 {lab=vss}
C {devices/lab_pin.sym} 1980 9950 0 0 {name=p2790 sig_type=std_logic lab=vss}
N 1980 9920 1980 9920 {lab=vss}
C {devices/lab_pin.sym} 1980 9920 0 0 {name=p2791 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 9920 0 0 {name=mc36_41
w=8u
l=8u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 9890 2140 9890 {lab=w36_41}
C {devices/lab_pin.sym} 2140 9890 0 0 {name=p2792 sig_type=std_logic lab=w36_41}
N 2100 9920 2100 9920 {lab=vcas}
C {devices/lab_pin.sym} 2100 9920 1 0 {name=p2793 sig_type=std_logic lab=vcas}
N 2140 9950 2140 9950 {lab=n36_41}
C {devices/lab_pin.sym} 2140 9950 0 0 {name=p2794 sig_type=std_logic lab=n36_41}
N 2140 9920 2140 9920 {lab=vss}
C {devices/lab_pin.sym} 2140 9920 0 0 {name=p2795 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9880 0 0 {name=mo36_41
w=8u
l=0.5u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9850 2300 9850 {lab=out}
C {devices/lab_pin.sym} 2300 9850 0 0 {name=p2796 sig_type=std_logic lab=out}
N 2260 9880 2260 9880 {lab=g36_41}
C {devices/lab_pin.sym} 2260 9880 1 0 {name=p2797 sig_type=std_logic lab=g36_41}
N 2300 9910 2300 9910 {lab=w36_41}
C {devices/lab_pin.sym} 2300 9910 0 0 {name=p2798 sig_type=std_logic lab=w36_41}
N 2300 9880 2300 9880 {lab=vss}
C {devices/lab_pin.sym} 2300 9880 0 0 {name=p2799 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 9960 0 0 {name=md36_41
w=8u
l=0.5u
ng=1
m=214
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 9930 2300 9930 {lab=dump}
C {devices/lab_pin.sym} 2300 9930 0 0 {name=p2800 sig_type=std_logic lab=dump}
N 2260 9960 2260 9960 {lab=g36_41n}
C {devices/lab_pin.sym} 2260 9960 1 0 {name=p2801 sig_type=std_logic lab=g36_41n}
N 2300 9990 2300 9990 {lab=w36_41}
C {devices/lab_pin.sym} 2300 9990 0 0 {name=p2802 sig_type=std_logic lab=w36_41}
N 2300 9960 2300 9960 {lab=vss}
C {devices/lab_pin.sym} 2300 9960 0 0 {name=p2803 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 10160 0 0 {name=xa36_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 10140 1340 10140 {lab=b42}
C {devices/lab_pin.sym} 1340 10140 0 0 {name=p2804 sig_type=std_logic lab=b42}
N 1340 10180 1340 10180 {lab=ref_36}
C {devices/lab_pin.sym} 1340 10180 0 0 {name=p2805 sig_type=std_logic lab=ref_36}
N 1460 10160 1460 10160 {lab=s36_42}
C {devices/lab_pin.sym} 1460 10160 0 0 {name=p2806 sig_type=std_logic lab=s36_42}
C {sg13g2_buf_16.sym} 1600 10160 0 0 {name=xb36_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 10160 1560 10160 {lab=s36_42}
C {devices/lab_pin.sym} 1560 10160 0 0 {name=p2807 sig_type=std_logic lab=s36_42}
N 1640 10160 1640 10160 {lab=g36_42}
C {devices/lab_pin.sym} 1640 10160 0 0 {name=p2808 sig_type=std_logic lab=g36_42}
C {sg13g2_inv_16.sym} 1760 10160 0 0 {name=xi36_42 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 10160 1720 10160 {lab=g36_42}
C {devices/lab_pin.sym} 1720 10160 0 0 {name=p2809 sig_type=std_logic lab=g36_42}
N 1800 10160 1800 10160 {lab=g36_42n}
C {devices/lab_pin.sym} 1800 10160 0 0 {name=p2810 sig_type=std_logic lab=g36_42n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 10160 0 0 {name=ms36_42
w=8u
l=8u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 10130 1980 10130 {lab=n36_42}
C {devices/lab_pin.sym} 1980 10130 0 0 {name=p2811 sig_type=std_logic lab=n36_42}
N 1940 10160 1940 10160 {lab=vg36}
C {devices/lab_pin.sym} 1940 10160 1 0 {name=p2812 sig_type=std_logic lab=vg36}
N 1980 10190 1980 10190 {lab=vss}
C {devices/lab_pin.sym} 1980 10190 0 0 {name=p2813 sig_type=std_logic lab=vss}
N 1980 10160 1980 10160 {lab=vss}
C {devices/lab_pin.sym} 1980 10160 0 0 {name=p2814 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 10160 0 0 {name=mc36_42
w=8u
l=8u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 10130 2140 10130 {lab=w36_42}
C {devices/lab_pin.sym} 2140 10130 0 0 {name=p2815 sig_type=std_logic lab=w36_42}
N 2100 10160 2100 10160 {lab=vcas}
C {devices/lab_pin.sym} 2100 10160 1 0 {name=p2816 sig_type=std_logic lab=vcas}
N 2140 10190 2140 10190 {lab=n36_42}
C {devices/lab_pin.sym} 2140 10190 0 0 {name=p2817 sig_type=std_logic lab=n36_42}
N 2140 10160 2140 10160 {lab=vss}
C {devices/lab_pin.sym} 2140 10160 0 0 {name=p2818 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10120 0 0 {name=mo36_42
w=8u
l=0.5u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10090 2300 10090 {lab=out}
C {devices/lab_pin.sym} 2300 10090 0 0 {name=p2819 sig_type=std_logic lab=out}
N 2260 10120 2260 10120 {lab=g36_42}
C {devices/lab_pin.sym} 2260 10120 1 0 {name=p2820 sig_type=std_logic lab=g36_42}
N 2300 10150 2300 10150 {lab=w36_42}
C {devices/lab_pin.sym} 2300 10150 0 0 {name=p2821 sig_type=std_logic lab=w36_42}
N 2300 10120 2300 10120 {lab=vss}
C {devices/lab_pin.sym} 2300 10120 0 0 {name=p2822 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10200 0 0 {name=md36_42
w=8u
l=0.5u
ng=1
m=200
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10170 2300 10170 {lab=dump}
C {devices/lab_pin.sym} 2300 10170 0 0 {name=p2823 sig_type=std_logic lab=dump}
N 2260 10200 2260 10200 {lab=g36_42n}
C {devices/lab_pin.sym} 2260 10200 1 0 {name=p2824 sig_type=std_logic lab=g36_42n}
N 2300 10230 2300 10230 {lab=w36_42}
C {devices/lab_pin.sym} 2300 10230 0 0 {name=p2825 sig_type=std_logic lab=w36_42}
N 2300 10200 2300 10200 {lab=vss}
C {devices/lab_pin.sym} 2300 10200 0 0 {name=p2826 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 10400 0 0 {name=xa36_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 10380 1340 10380 {lab=b43}
C {devices/lab_pin.sym} 1340 10380 0 0 {name=p2827 sig_type=std_logic lab=b43}
N 1340 10420 1340 10420 {lab=ref_36}
C {devices/lab_pin.sym} 1340 10420 0 0 {name=p2828 sig_type=std_logic lab=ref_36}
N 1460 10400 1460 10400 {lab=s36_43}
C {devices/lab_pin.sym} 1460 10400 0 0 {name=p2829 sig_type=std_logic lab=s36_43}
C {sg13g2_buf_16.sym} 1600 10400 0 0 {name=xb36_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 10400 1560 10400 {lab=s36_43}
C {devices/lab_pin.sym} 1560 10400 0 0 {name=p2830 sig_type=std_logic lab=s36_43}
N 1640 10400 1640 10400 {lab=g36_43}
C {devices/lab_pin.sym} 1640 10400 0 0 {name=p2831 sig_type=std_logic lab=g36_43}
C {sg13g2_inv_16.sym} 1760 10400 0 0 {name=xi36_43 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 10400 1720 10400 {lab=g36_43}
C {devices/lab_pin.sym} 1720 10400 0 0 {name=p2832 sig_type=std_logic lab=g36_43}
N 1800 10400 1800 10400 {lab=g36_43n}
C {devices/lab_pin.sym} 1800 10400 0 0 {name=p2833 sig_type=std_logic lab=g36_43n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 10400 0 0 {name=ms36_43
w=8u
l=8u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 10370 1980 10370 {lab=n36_43}
C {devices/lab_pin.sym} 1980 10370 0 0 {name=p2834 sig_type=std_logic lab=n36_43}
N 1940 10400 1940 10400 {lab=vg36}
C {devices/lab_pin.sym} 1940 10400 1 0 {name=p2835 sig_type=std_logic lab=vg36}
N 1980 10430 1980 10430 {lab=vss}
C {devices/lab_pin.sym} 1980 10430 0 0 {name=p2836 sig_type=std_logic lab=vss}
N 1980 10400 1980 10400 {lab=vss}
C {devices/lab_pin.sym} 1980 10400 0 0 {name=p2837 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 10400 0 0 {name=mc36_43
w=8u
l=8u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 10370 2140 10370 {lab=w36_43}
C {devices/lab_pin.sym} 2140 10370 0 0 {name=p2838 sig_type=std_logic lab=w36_43}
N 2100 10400 2100 10400 {lab=vcas}
C {devices/lab_pin.sym} 2100 10400 1 0 {name=p2839 sig_type=std_logic lab=vcas}
N 2140 10430 2140 10430 {lab=n36_43}
C {devices/lab_pin.sym} 2140 10430 0 0 {name=p2840 sig_type=std_logic lab=n36_43}
N 2140 10400 2140 10400 {lab=vss}
C {devices/lab_pin.sym} 2140 10400 0 0 {name=p2841 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10360 0 0 {name=mo36_43
w=8u
l=0.5u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10330 2300 10330 {lab=out}
C {devices/lab_pin.sym} 2300 10330 0 0 {name=p2842 sig_type=std_logic lab=out}
N 2260 10360 2260 10360 {lab=g36_43}
C {devices/lab_pin.sym} 2260 10360 1 0 {name=p2843 sig_type=std_logic lab=g36_43}
N 2300 10390 2300 10390 {lab=w36_43}
C {devices/lab_pin.sym} 2300 10390 0 0 {name=p2844 sig_type=std_logic lab=w36_43}
N 2300 10360 2300 10360 {lab=vss}
C {devices/lab_pin.sym} 2300 10360 0 0 {name=p2845 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10440 0 0 {name=md36_43
w=8u
l=0.5u
ng=1
m=185
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10410 2300 10410 {lab=dump}
C {devices/lab_pin.sym} 2300 10410 0 0 {name=p2846 sig_type=std_logic lab=dump}
N 2260 10440 2260 10440 {lab=g36_43n}
C {devices/lab_pin.sym} 2260 10440 1 0 {name=p2847 sig_type=std_logic lab=g36_43n}
N 2300 10470 2300 10470 {lab=w36_43}
C {devices/lab_pin.sym} 2300 10470 0 0 {name=p2848 sig_type=std_logic lab=w36_43}
N 2300 10440 2300 10440 {lab=vss}
C {devices/lab_pin.sym} 2300 10440 0 0 {name=p2849 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 10640 0 0 {name=xa36_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 10620 1340 10620 {lab=b44}
C {devices/lab_pin.sym} 1340 10620 0 0 {name=p2850 sig_type=std_logic lab=b44}
N 1340 10660 1340 10660 {lab=ref_36}
C {devices/lab_pin.sym} 1340 10660 0 0 {name=p2851 sig_type=std_logic lab=ref_36}
N 1460 10640 1460 10640 {lab=s36_44}
C {devices/lab_pin.sym} 1460 10640 0 0 {name=p2852 sig_type=std_logic lab=s36_44}
C {sg13g2_buf_16.sym} 1600 10640 0 0 {name=xb36_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 10640 1560 10640 {lab=s36_44}
C {devices/lab_pin.sym} 1560 10640 0 0 {name=p2853 sig_type=std_logic lab=s36_44}
N 1640 10640 1640 10640 {lab=g36_44}
C {devices/lab_pin.sym} 1640 10640 0 0 {name=p2854 sig_type=std_logic lab=g36_44}
C {sg13g2_inv_16.sym} 1760 10640 0 0 {name=xi36_44 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 10640 1720 10640 {lab=g36_44}
C {devices/lab_pin.sym} 1720 10640 0 0 {name=p2855 sig_type=std_logic lab=g36_44}
N 1800 10640 1800 10640 {lab=g36_44n}
C {devices/lab_pin.sym} 1800 10640 0 0 {name=p2856 sig_type=std_logic lab=g36_44n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 10640 0 0 {name=ms36_44
w=8u
l=8u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 10610 1980 10610 {lab=n36_44}
C {devices/lab_pin.sym} 1980 10610 0 0 {name=p2857 sig_type=std_logic lab=n36_44}
N 1940 10640 1940 10640 {lab=vg36}
C {devices/lab_pin.sym} 1940 10640 1 0 {name=p2858 sig_type=std_logic lab=vg36}
N 1980 10670 1980 10670 {lab=vss}
C {devices/lab_pin.sym} 1980 10670 0 0 {name=p2859 sig_type=std_logic lab=vss}
N 1980 10640 1980 10640 {lab=vss}
C {devices/lab_pin.sym} 1980 10640 0 0 {name=p2860 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 10640 0 0 {name=mc36_44
w=8u
l=8u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 10610 2140 10610 {lab=w36_44}
C {devices/lab_pin.sym} 2140 10610 0 0 {name=p2861 sig_type=std_logic lab=w36_44}
N 2100 10640 2100 10640 {lab=vcas}
C {devices/lab_pin.sym} 2100 10640 1 0 {name=p2862 sig_type=std_logic lab=vcas}
N 2140 10670 2140 10670 {lab=n36_44}
C {devices/lab_pin.sym} 2140 10670 0 0 {name=p2863 sig_type=std_logic lab=n36_44}
N 2140 10640 2140 10640 {lab=vss}
C {devices/lab_pin.sym} 2140 10640 0 0 {name=p2864 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10600 0 0 {name=mo36_44
w=8u
l=0.5u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10570 2300 10570 {lab=out}
C {devices/lab_pin.sym} 2300 10570 0 0 {name=p2865 sig_type=std_logic lab=out}
N 2260 10600 2260 10600 {lab=g36_44}
C {devices/lab_pin.sym} 2260 10600 1 0 {name=p2866 sig_type=std_logic lab=g36_44}
N 2300 10630 2300 10630 {lab=w36_44}
C {devices/lab_pin.sym} 2300 10630 0 0 {name=p2867 sig_type=std_logic lab=w36_44}
N 2300 10600 2300 10600 {lab=vss}
C {devices/lab_pin.sym} 2300 10600 0 0 {name=p2868 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10680 0 0 {name=md36_44
w=8u
l=0.5u
ng=1
m=169
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10650 2300 10650 {lab=dump}
C {devices/lab_pin.sym} 2300 10650 0 0 {name=p2869 sig_type=std_logic lab=dump}
N 2260 10680 2260 10680 {lab=g36_44n}
C {devices/lab_pin.sym} 2260 10680 1 0 {name=p2870 sig_type=std_logic lab=g36_44n}
N 2300 10710 2300 10710 {lab=w36_44}
C {devices/lab_pin.sym} 2300 10710 0 0 {name=p2871 sig_type=std_logic lab=w36_44}
N 2300 10680 2300 10680 {lab=vss}
C {devices/lab_pin.sym} 2300 10680 0 0 {name=p2872 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 10880 0 0 {name=xa36_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 10860 1340 10860 {lab=b45}
C {devices/lab_pin.sym} 1340 10860 0 0 {name=p2873 sig_type=std_logic lab=b45}
N 1340 10900 1340 10900 {lab=ref_36}
C {devices/lab_pin.sym} 1340 10900 0 0 {name=p2874 sig_type=std_logic lab=ref_36}
N 1460 10880 1460 10880 {lab=s36_45}
C {devices/lab_pin.sym} 1460 10880 0 0 {name=p2875 sig_type=std_logic lab=s36_45}
C {sg13g2_buf_16.sym} 1600 10880 0 0 {name=xb36_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 10880 1560 10880 {lab=s36_45}
C {devices/lab_pin.sym} 1560 10880 0 0 {name=p2876 sig_type=std_logic lab=s36_45}
N 1640 10880 1640 10880 {lab=g36_45}
C {devices/lab_pin.sym} 1640 10880 0 0 {name=p2877 sig_type=std_logic lab=g36_45}
C {sg13g2_inv_16.sym} 1760 10880 0 0 {name=xi36_45 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 10880 1720 10880 {lab=g36_45}
C {devices/lab_pin.sym} 1720 10880 0 0 {name=p2878 sig_type=std_logic lab=g36_45}
N 1800 10880 1800 10880 {lab=g36_45n}
C {devices/lab_pin.sym} 1800 10880 0 0 {name=p2879 sig_type=std_logic lab=g36_45n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 10880 0 0 {name=ms36_45
w=8u
l=8u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 10850 1980 10850 {lab=n36_45}
C {devices/lab_pin.sym} 1980 10850 0 0 {name=p2880 sig_type=std_logic lab=n36_45}
N 1940 10880 1940 10880 {lab=vg36}
C {devices/lab_pin.sym} 1940 10880 1 0 {name=p2881 sig_type=std_logic lab=vg36}
N 1980 10910 1980 10910 {lab=vss}
C {devices/lab_pin.sym} 1980 10910 0 0 {name=p2882 sig_type=std_logic lab=vss}
N 1980 10880 1980 10880 {lab=vss}
C {devices/lab_pin.sym} 1980 10880 0 0 {name=p2883 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 10880 0 0 {name=mc36_45
w=8u
l=8u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 10850 2140 10850 {lab=w36_45}
C {devices/lab_pin.sym} 2140 10850 0 0 {name=p2884 sig_type=std_logic lab=w36_45}
N 2100 10880 2100 10880 {lab=vcas}
C {devices/lab_pin.sym} 2100 10880 1 0 {name=p2885 sig_type=std_logic lab=vcas}
N 2140 10910 2140 10910 {lab=n36_45}
C {devices/lab_pin.sym} 2140 10910 0 0 {name=p2886 sig_type=std_logic lab=n36_45}
N 2140 10880 2140 10880 {lab=vss}
C {devices/lab_pin.sym} 2140 10880 0 0 {name=p2887 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10840 0 0 {name=mo36_45
w=8u
l=0.5u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10810 2300 10810 {lab=out}
C {devices/lab_pin.sym} 2300 10810 0 0 {name=p2888 sig_type=std_logic lab=out}
N 2260 10840 2260 10840 {lab=g36_45}
C {devices/lab_pin.sym} 2260 10840 1 0 {name=p2889 sig_type=std_logic lab=g36_45}
N 2300 10870 2300 10870 {lab=w36_45}
C {devices/lab_pin.sym} 2300 10870 0 0 {name=p2890 sig_type=std_logic lab=w36_45}
N 2300 10840 2300 10840 {lab=vss}
C {devices/lab_pin.sym} 2300 10840 0 0 {name=p2891 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 10920 0 0 {name=md36_45
w=8u
l=0.5u
ng=1
m=153
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 10890 2300 10890 {lab=dump}
C {devices/lab_pin.sym} 2300 10890 0 0 {name=p2892 sig_type=std_logic lab=dump}
N 2260 10920 2260 10920 {lab=g36_45n}
C {devices/lab_pin.sym} 2260 10920 1 0 {name=p2893 sig_type=std_logic lab=g36_45n}
N 2300 10950 2300 10950 {lab=w36_45}
C {devices/lab_pin.sym} 2300 10950 0 0 {name=p2894 sig_type=std_logic lab=w36_45}
N 2300 10920 2300 10920 {lab=vss}
C {devices/lab_pin.sym} 2300 10920 0 0 {name=p2895 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 11120 0 0 {name=xa36_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 11100 1340 11100 {lab=b46}
C {devices/lab_pin.sym} 1340 11100 0 0 {name=p2896 sig_type=std_logic lab=b46}
N 1340 11140 1340 11140 {lab=ref_36}
C {devices/lab_pin.sym} 1340 11140 0 0 {name=p2897 sig_type=std_logic lab=ref_36}
N 1460 11120 1460 11120 {lab=s36_46}
C {devices/lab_pin.sym} 1460 11120 0 0 {name=p2898 sig_type=std_logic lab=s36_46}
C {sg13g2_buf_16.sym} 1600 11120 0 0 {name=xb36_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 11120 1560 11120 {lab=s36_46}
C {devices/lab_pin.sym} 1560 11120 0 0 {name=p2899 sig_type=std_logic lab=s36_46}
N 1640 11120 1640 11120 {lab=g36_46}
C {devices/lab_pin.sym} 1640 11120 0 0 {name=p2900 sig_type=std_logic lab=g36_46}
C {sg13g2_inv_16.sym} 1760 11120 0 0 {name=xi36_46 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 11120 1720 11120 {lab=g36_46}
C {devices/lab_pin.sym} 1720 11120 0 0 {name=p2901 sig_type=std_logic lab=g36_46}
N 1800 11120 1800 11120 {lab=g36_46n}
C {devices/lab_pin.sym} 1800 11120 0 0 {name=p2902 sig_type=std_logic lab=g36_46n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 11120 0 0 {name=ms36_46
w=8u
l=8u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 11090 1980 11090 {lab=n36_46}
C {devices/lab_pin.sym} 1980 11090 0 0 {name=p2903 sig_type=std_logic lab=n36_46}
N 1940 11120 1940 11120 {lab=vg36}
C {devices/lab_pin.sym} 1940 11120 1 0 {name=p2904 sig_type=std_logic lab=vg36}
N 1980 11150 1980 11150 {lab=vss}
C {devices/lab_pin.sym} 1980 11150 0 0 {name=p2905 sig_type=std_logic lab=vss}
N 1980 11120 1980 11120 {lab=vss}
C {devices/lab_pin.sym} 1980 11120 0 0 {name=p2906 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 11120 0 0 {name=mc36_46
w=8u
l=8u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 11090 2140 11090 {lab=w36_46}
C {devices/lab_pin.sym} 2140 11090 0 0 {name=p2907 sig_type=std_logic lab=w36_46}
N 2100 11120 2100 11120 {lab=vcas}
C {devices/lab_pin.sym} 2100 11120 1 0 {name=p2908 sig_type=std_logic lab=vcas}
N 2140 11150 2140 11150 {lab=n36_46}
C {devices/lab_pin.sym} 2140 11150 0 0 {name=p2909 sig_type=std_logic lab=n36_46}
N 2140 11120 2140 11120 {lab=vss}
C {devices/lab_pin.sym} 2140 11120 0 0 {name=p2910 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11080 0 0 {name=mo36_46
w=8u
l=0.5u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11050 2300 11050 {lab=out}
C {devices/lab_pin.sym} 2300 11050 0 0 {name=p2911 sig_type=std_logic lab=out}
N 2260 11080 2260 11080 {lab=g36_46}
C {devices/lab_pin.sym} 2260 11080 1 0 {name=p2912 sig_type=std_logic lab=g36_46}
N 2300 11110 2300 11110 {lab=w36_46}
C {devices/lab_pin.sym} 2300 11110 0 0 {name=p2913 sig_type=std_logic lab=w36_46}
N 2300 11080 2300 11080 {lab=vss}
C {devices/lab_pin.sym} 2300 11080 0 0 {name=p2914 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11160 0 0 {name=md36_46
w=8u
l=0.5u
ng=1
m=136
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11130 2300 11130 {lab=dump}
C {devices/lab_pin.sym} 2300 11130 0 0 {name=p2915 sig_type=std_logic lab=dump}
N 2260 11160 2260 11160 {lab=g36_46n}
C {devices/lab_pin.sym} 2260 11160 1 0 {name=p2916 sig_type=std_logic lab=g36_46n}
N 2300 11190 2300 11190 {lab=w36_46}
C {devices/lab_pin.sym} 2300 11190 0 0 {name=p2917 sig_type=std_logic lab=w36_46}
N 2300 11160 2300 11160 {lab=vss}
C {devices/lab_pin.sym} 2300 11160 0 0 {name=p2918 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 11360 0 0 {name=xa36_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 11340 1340 11340 {lab=b47}
C {devices/lab_pin.sym} 1340 11340 0 0 {name=p2919 sig_type=std_logic lab=b47}
N 1340 11380 1340 11380 {lab=ref_36}
C {devices/lab_pin.sym} 1340 11380 0 0 {name=p2920 sig_type=std_logic lab=ref_36}
N 1460 11360 1460 11360 {lab=s36_47}
C {devices/lab_pin.sym} 1460 11360 0 0 {name=p2921 sig_type=std_logic lab=s36_47}
C {sg13g2_buf_16.sym} 1600 11360 0 0 {name=xb36_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 11360 1560 11360 {lab=s36_47}
C {devices/lab_pin.sym} 1560 11360 0 0 {name=p2922 sig_type=std_logic lab=s36_47}
N 1640 11360 1640 11360 {lab=g36_47}
C {devices/lab_pin.sym} 1640 11360 0 0 {name=p2923 sig_type=std_logic lab=g36_47}
C {sg13g2_inv_16.sym} 1760 11360 0 0 {name=xi36_47 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 11360 1720 11360 {lab=g36_47}
C {devices/lab_pin.sym} 1720 11360 0 0 {name=p2924 sig_type=std_logic lab=g36_47}
N 1800 11360 1800 11360 {lab=g36_47n}
C {devices/lab_pin.sym} 1800 11360 0 0 {name=p2925 sig_type=std_logic lab=g36_47n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 11360 0 0 {name=ms36_47
w=8u
l=8u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 11330 1980 11330 {lab=n36_47}
C {devices/lab_pin.sym} 1980 11330 0 0 {name=p2926 sig_type=std_logic lab=n36_47}
N 1940 11360 1940 11360 {lab=vg36}
C {devices/lab_pin.sym} 1940 11360 1 0 {name=p2927 sig_type=std_logic lab=vg36}
N 1980 11390 1980 11390 {lab=vss}
C {devices/lab_pin.sym} 1980 11390 0 0 {name=p2928 sig_type=std_logic lab=vss}
N 1980 11360 1980 11360 {lab=vss}
C {devices/lab_pin.sym} 1980 11360 0 0 {name=p2929 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 11360 0 0 {name=mc36_47
w=8u
l=8u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 11330 2140 11330 {lab=w36_47}
C {devices/lab_pin.sym} 2140 11330 0 0 {name=p2930 sig_type=std_logic lab=w36_47}
N 2100 11360 2100 11360 {lab=vcas}
C {devices/lab_pin.sym} 2100 11360 1 0 {name=p2931 sig_type=std_logic lab=vcas}
N 2140 11390 2140 11390 {lab=n36_47}
C {devices/lab_pin.sym} 2140 11390 0 0 {name=p2932 sig_type=std_logic lab=n36_47}
N 2140 11360 2140 11360 {lab=vss}
C {devices/lab_pin.sym} 2140 11360 0 0 {name=p2933 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11320 0 0 {name=mo36_47
w=8u
l=0.5u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11290 2300 11290 {lab=out}
C {devices/lab_pin.sym} 2300 11290 0 0 {name=p2934 sig_type=std_logic lab=out}
N 2260 11320 2260 11320 {lab=g36_47}
C {devices/lab_pin.sym} 2260 11320 1 0 {name=p2935 sig_type=std_logic lab=g36_47}
N 2300 11350 2300 11350 {lab=w36_47}
C {devices/lab_pin.sym} 2300 11350 0 0 {name=p2936 sig_type=std_logic lab=w36_47}
N 2300 11320 2300 11320 {lab=vss}
C {devices/lab_pin.sym} 2300 11320 0 0 {name=p2937 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11400 0 0 {name=md36_47
w=8u
l=0.5u
ng=1
m=120
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11370 2300 11370 {lab=dump}
C {devices/lab_pin.sym} 2300 11370 0 0 {name=p2938 sig_type=std_logic lab=dump}
N 2260 11400 2260 11400 {lab=g36_47n}
C {devices/lab_pin.sym} 2260 11400 1 0 {name=p2939 sig_type=std_logic lab=g36_47n}
N 2300 11430 2300 11430 {lab=w36_47}
C {devices/lab_pin.sym} 2300 11430 0 0 {name=p2940 sig_type=std_logic lab=w36_47}
N 2300 11400 2300 11400 {lab=vss}
C {devices/lab_pin.sym} 2300 11400 0 0 {name=p2941 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 11600 0 0 {name=xa36_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 11580 1340 11580 {lab=b48}
C {devices/lab_pin.sym} 1340 11580 0 0 {name=p2942 sig_type=std_logic lab=b48}
N 1340 11620 1340 11620 {lab=ref_36}
C {devices/lab_pin.sym} 1340 11620 0 0 {name=p2943 sig_type=std_logic lab=ref_36}
N 1460 11600 1460 11600 {lab=s36_48}
C {devices/lab_pin.sym} 1460 11600 0 0 {name=p2944 sig_type=std_logic lab=s36_48}
C {sg13g2_buf_16.sym} 1600 11600 0 0 {name=xb36_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 11600 1560 11600 {lab=s36_48}
C {devices/lab_pin.sym} 1560 11600 0 0 {name=p2945 sig_type=std_logic lab=s36_48}
N 1640 11600 1640 11600 {lab=g36_48}
C {devices/lab_pin.sym} 1640 11600 0 0 {name=p2946 sig_type=std_logic lab=g36_48}
C {sg13g2_inv_16.sym} 1760 11600 0 0 {name=xi36_48 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 11600 1720 11600 {lab=g36_48}
C {devices/lab_pin.sym} 1720 11600 0 0 {name=p2947 sig_type=std_logic lab=g36_48}
N 1800 11600 1800 11600 {lab=g36_48n}
C {devices/lab_pin.sym} 1800 11600 0 0 {name=p2948 sig_type=std_logic lab=g36_48n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 11600 0 0 {name=ms36_48
w=8u
l=8u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 11570 1980 11570 {lab=n36_48}
C {devices/lab_pin.sym} 1980 11570 0 0 {name=p2949 sig_type=std_logic lab=n36_48}
N 1940 11600 1940 11600 {lab=vg36}
C {devices/lab_pin.sym} 1940 11600 1 0 {name=p2950 sig_type=std_logic lab=vg36}
N 1980 11630 1980 11630 {lab=vss}
C {devices/lab_pin.sym} 1980 11630 0 0 {name=p2951 sig_type=std_logic lab=vss}
N 1980 11600 1980 11600 {lab=vss}
C {devices/lab_pin.sym} 1980 11600 0 0 {name=p2952 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 11600 0 0 {name=mc36_48
w=8u
l=8u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 11570 2140 11570 {lab=w36_48}
C {devices/lab_pin.sym} 2140 11570 0 0 {name=p2953 sig_type=std_logic lab=w36_48}
N 2100 11600 2100 11600 {lab=vcas}
C {devices/lab_pin.sym} 2100 11600 1 0 {name=p2954 sig_type=std_logic lab=vcas}
N 2140 11630 2140 11630 {lab=n36_48}
C {devices/lab_pin.sym} 2140 11630 0 0 {name=p2955 sig_type=std_logic lab=n36_48}
N 2140 11600 2140 11600 {lab=vss}
C {devices/lab_pin.sym} 2140 11600 0 0 {name=p2956 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11560 0 0 {name=mo36_48
w=8u
l=0.5u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11530 2300 11530 {lab=out}
C {devices/lab_pin.sym} 2300 11530 0 0 {name=p2957 sig_type=std_logic lab=out}
N 2260 11560 2260 11560 {lab=g36_48}
C {devices/lab_pin.sym} 2260 11560 1 0 {name=p2958 sig_type=std_logic lab=g36_48}
N 2300 11590 2300 11590 {lab=w36_48}
C {devices/lab_pin.sym} 2300 11590 0 0 {name=p2959 sig_type=std_logic lab=w36_48}
N 2300 11560 2300 11560 {lab=vss}
C {devices/lab_pin.sym} 2300 11560 0 0 {name=p2960 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11640 0 0 {name=md36_48
w=8u
l=0.5u
ng=1
m=104
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11610 2300 11610 {lab=dump}
C {devices/lab_pin.sym} 2300 11610 0 0 {name=p2961 sig_type=std_logic lab=dump}
N 2260 11640 2260 11640 {lab=g36_48n}
C {devices/lab_pin.sym} 2260 11640 1 0 {name=p2962 sig_type=std_logic lab=g36_48n}
N 2300 11670 2300 11670 {lab=w36_48}
C {devices/lab_pin.sym} 2300 11670 0 0 {name=p2963 sig_type=std_logic lab=w36_48}
N 2300 11640 2300 11640 {lab=vss}
C {devices/lab_pin.sym} 2300 11640 0 0 {name=p2964 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 11840 0 0 {name=xa36_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 11820 1340 11820 {lab=b49}
C {devices/lab_pin.sym} 1340 11820 0 0 {name=p2965 sig_type=std_logic lab=b49}
N 1340 11860 1340 11860 {lab=ref_36}
C {devices/lab_pin.sym} 1340 11860 0 0 {name=p2966 sig_type=std_logic lab=ref_36}
N 1460 11840 1460 11840 {lab=s36_49}
C {devices/lab_pin.sym} 1460 11840 0 0 {name=p2967 sig_type=std_logic lab=s36_49}
C {sg13g2_buf_16.sym} 1600 11840 0 0 {name=xb36_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 11840 1560 11840 {lab=s36_49}
C {devices/lab_pin.sym} 1560 11840 0 0 {name=p2968 sig_type=std_logic lab=s36_49}
N 1640 11840 1640 11840 {lab=g36_49}
C {devices/lab_pin.sym} 1640 11840 0 0 {name=p2969 sig_type=std_logic lab=g36_49}
C {sg13g2_inv_16.sym} 1760 11840 0 0 {name=xi36_49 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 11840 1720 11840 {lab=g36_49}
C {devices/lab_pin.sym} 1720 11840 0 0 {name=p2970 sig_type=std_logic lab=g36_49}
N 1800 11840 1800 11840 {lab=g36_49n}
C {devices/lab_pin.sym} 1800 11840 0 0 {name=p2971 sig_type=std_logic lab=g36_49n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 11840 0 0 {name=ms36_49
w=8u
l=8u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 11810 1980 11810 {lab=n36_49}
C {devices/lab_pin.sym} 1980 11810 0 0 {name=p2972 sig_type=std_logic lab=n36_49}
N 1940 11840 1940 11840 {lab=vg36}
C {devices/lab_pin.sym} 1940 11840 1 0 {name=p2973 sig_type=std_logic lab=vg36}
N 1980 11870 1980 11870 {lab=vss}
C {devices/lab_pin.sym} 1980 11870 0 0 {name=p2974 sig_type=std_logic lab=vss}
N 1980 11840 1980 11840 {lab=vss}
C {devices/lab_pin.sym} 1980 11840 0 0 {name=p2975 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 11840 0 0 {name=mc36_49
w=8u
l=8u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 11810 2140 11810 {lab=w36_49}
C {devices/lab_pin.sym} 2140 11810 0 0 {name=p2976 sig_type=std_logic lab=w36_49}
N 2100 11840 2100 11840 {lab=vcas}
C {devices/lab_pin.sym} 2100 11840 1 0 {name=p2977 sig_type=std_logic lab=vcas}
N 2140 11870 2140 11870 {lab=n36_49}
C {devices/lab_pin.sym} 2140 11870 0 0 {name=p2978 sig_type=std_logic lab=n36_49}
N 2140 11840 2140 11840 {lab=vss}
C {devices/lab_pin.sym} 2140 11840 0 0 {name=p2979 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11800 0 0 {name=mo36_49
w=8u
l=0.5u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11770 2300 11770 {lab=out}
C {devices/lab_pin.sym} 2300 11770 0 0 {name=p2980 sig_type=std_logic lab=out}
N 2260 11800 2260 11800 {lab=g36_49}
C {devices/lab_pin.sym} 2260 11800 1 0 {name=p2981 sig_type=std_logic lab=g36_49}
N 2300 11830 2300 11830 {lab=w36_49}
C {devices/lab_pin.sym} 2300 11830 0 0 {name=p2982 sig_type=std_logic lab=w36_49}
N 2300 11800 2300 11800 {lab=vss}
C {devices/lab_pin.sym} 2300 11800 0 0 {name=p2983 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 11880 0 0 {name=md36_49
w=8u
l=0.5u
ng=1
m=88
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 11850 2300 11850 {lab=dump}
C {devices/lab_pin.sym} 2300 11850 0 0 {name=p2984 sig_type=std_logic lab=dump}
N 2260 11880 2260 11880 {lab=g36_49n}
C {devices/lab_pin.sym} 2260 11880 1 0 {name=p2985 sig_type=std_logic lab=g36_49n}
N 2300 11910 2300 11910 {lab=w36_49}
C {devices/lab_pin.sym} 2300 11910 0 0 {name=p2986 sig_type=std_logic lab=w36_49}
N 2300 11880 2300 11880 {lab=vss}
C {devices/lab_pin.sym} 2300 11880 0 0 {name=p2987 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 12080 0 0 {name=xa36_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 12060 1340 12060 {lab=b50}
C {devices/lab_pin.sym} 1340 12060 0 0 {name=p2988 sig_type=std_logic lab=b50}
N 1340 12100 1340 12100 {lab=ref_36}
C {devices/lab_pin.sym} 1340 12100 0 0 {name=p2989 sig_type=std_logic lab=ref_36}
N 1460 12080 1460 12080 {lab=s36_50}
C {devices/lab_pin.sym} 1460 12080 0 0 {name=p2990 sig_type=std_logic lab=s36_50}
C {sg13g2_buf_16.sym} 1600 12080 0 0 {name=xb36_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 12080 1560 12080 {lab=s36_50}
C {devices/lab_pin.sym} 1560 12080 0 0 {name=p2991 sig_type=std_logic lab=s36_50}
N 1640 12080 1640 12080 {lab=g36_50}
C {devices/lab_pin.sym} 1640 12080 0 0 {name=p2992 sig_type=std_logic lab=g36_50}
C {sg13g2_inv_16.sym} 1760 12080 0 0 {name=xi36_50 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 12080 1720 12080 {lab=g36_50}
C {devices/lab_pin.sym} 1720 12080 0 0 {name=p2993 sig_type=std_logic lab=g36_50}
N 1800 12080 1800 12080 {lab=g36_50n}
C {devices/lab_pin.sym} 1800 12080 0 0 {name=p2994 sig_type=std_logic lab=g36_50n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 12080 0 0 {name=ms36_50
w=8u
l=8u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 12050 1980 12050 {lab=n36_50}
C {devices/lab_pin.sym} 1980 12050 0 0 {name=p2995 sig_type=std_logic lab=n36_50}
N 1940 12080 1940 12080 {lab=vg36}
C {devices/lab_pin.sym} 1940 12080 1 0 {name=p2996 sig_type=std_logic lab=vg36}
N 1980 12110 1980 12110 {lab=vss}
C {devices/lab_pin.sym} 1980 12110 0 0 {name=p2997 sig_type=std_logic lab=vss}
N 1980 12080 1980 12080 {lab=vss}
C {devices/lab_pin.sym} 1980 12080 0 0 {name=p2998 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 12080 0 0 {name=mc36_50
w=8u
l=8u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 12050 2140 12050 {lab=w36_50}
C {devices/lab_pin.sym} 2140 12050 0 0 {name=p2999 sig_type=std_logic lab=w36_50}
N 2100 12080 2100 12080 {lab=vcas}
C {devices/lab_pin.sym} 2100 12080 1 0 {name=p3000 sig_type=std_logic lab=vcas}
N 2140 12110 2140 12110 {lab=n36_50}
C {devices/lab_pin.sym} 2140 12110 0 0 {name=p3001 sig_type=std_logic lab=n36_50}
N 2140 12080 2140 12080 {lab=vss}
C {devices/lab_pin.sym} 2140 12080 0 0 {name=p3002 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12040 0 0 {name=mo36_50
w=8u
l=0.5u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12010 2300 12010 {lab=out}
C {devices/lab_pin.sym} 2300 12010 0 0 {name=p3003 sig_type=std_logic lab=out}
N 2260 12040 2260 12040 {lab=g36_50}
C {devices/lab_pin.sym} 2260 12040 1 0 {name=p3004 sig_type=std_logic lab=g36_50}
N 2300 12070 2300 12070 {lab=w36_50}
C {devices/lab_pin.sym} 2300 12070 0 0 {name=p3005 sig_type=std_logic lab=w36_50}
N 2300 12040 2300 12040 {lab=vss}
C {devices/lab_pin.sym} 2300 12040 0 0 {name=p3006 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12120 0 0 {name=md36_50
w=8u
l=0.5u
ng=1
m=74
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12090 2300 12090 {lab=dump}
C {devices/lab_pin.sym} 2300 12090 0 0 {name=p3007 sig_type=std_logic lab=dump}
N 2260 12120 2260 12120 {lab=g36_50n}
C {devices/lab_pin.sym} 2260 12120 1 0 {name=p3008 sig_type=std_logic lab=g36_50n}
N 2300 12150 2300 12150 {lab=w36_50}
C {devices/lab_pin.sym} 2300 12150 0 0 {name=p3009 sig_type=std_logic lab=w36_50}
N 2300 12120 2300 12120 {lab=vss}
C {devices/lab_pin.sym} 2300 12120 0 0 {name=p3010 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 12320 0 0 {name=xa36_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 12300 1340 12300 {lab=b51}
C {devices/lab_pin.sym} 1340 12300 0 0 {name=p3011 sig_type=std_logic lab=b51}
N 1340 12340 1340 12340 {lab=ref_36}
C {devices/lab_pin.sym} 1340 12340 0 0 {name=p3012 sig_type=std_logic lab=ref_36}
N 1460 12320 1460 12320 {lab=s36_51}
C {devices/lab_pin.sym} 1460 12320 0 0 {name=p3013 sig_type=std_logic lab=s36_51}
C {sg13g2_buf_16.sym} 1600 12320 0 0 {name=xb36_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 12320 1560 12320 {lab=s36_51}
C {devices/lab_pin.sym} 1560 12320 0 0 {name=p3014 sig_type=std_logic lab=s36_51}
N 1640 12320 1640 12320 {lab=g36_51}
C {devices/lab_pin.sym} 1640 12320 0 0 {name=p3015 sig_type=std_logic lab=g36_51}
C {sg13g2_inv_16.sym} 1760 12320 0 0 {name=xi36_51 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 12320 1720 12320 {lab=g36_51}
C {devices/lab_pin.sym} 1720 12320 0 0 {name=p3016 sig_type=std_logic lab=g36_51}
N 1800 12320 1800 12320 {lab=g36_51n}
C {devices/lab_pin.sym} 1800 12320 0 0 {name=p3017 sig_type=std_logic lab=g36_51n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 12320 0 0 {name=ms36_51
w=8u
l=8u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 12290 1980 12290 {lab=n36_51}
C {devices/lab_pin.sym} 1980 12290 0 0 {name=p3018 sig_type=std_logic lab=n36_51}
N 1940 12320 1940 12320 {lab=vg36}
C {devices/lab_pin.sym} 1940 12320 1 0 {name=p3019 sig_type=std_logic lab=vg36}
N 1980 12350 1980 12350 {lab=vss}
C {devices/lab_pin.sym} 1980 12350 0 0 {name=p3020 sig_type=std_logic lab=vss}
N 1980 12320 1980 12320 {lab=vss}
C {devices/lab_pin.sym} 1980 12320 0 0 {name=p3021 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 12320 0 0 {name=mc36_51
w=8u
l=8u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 12290 2140 12290 {lab=w36_51}
C {devices/lab_pin.sym} 2140 12290 0 0 {name=p3022 sig_type=std_logic lab=w36_51}
N 2100 12320 2100 12320 {lab=vcas}
C {devices/lab_pin.sym} 2100 12320 1 0 {name=p3023 sig_type=std_logic lab=vcas}
N 2140 12350 2140 12350 {lab=n36_51}
C {devices/lab_pin.sym} 2140 12350 0 0 {name=p3024 sig_type=std_logic lab=n36_51}
N 2140 12320 2140 12320 {lab=vss}
C {devices/lab_pin.sym} 2140 12320 0 0 {name=p3025 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12280 0 0 {name=mo36_51
w=8u
l=0.5u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12250 2300 12250 {lab=out}
C {devices/lab_pin.sym} 2300 12250 0 0 {name=p3026 sig_type=std_logic lab=out}
N 2260 12280 2260 12280 {lab=g36_51}
C {devices/lab_pin.sym} 2260 12280 1 0 {name=p3027 sig_type=std_logic lab=g36_51}
N 2300 12310 2300 12310 {lab=w36_51}
C {devices/lab_pin.sym} 2300 12310 0 0 {name=p3028 sig_type=std_logic lab=w36_51}
N 2300 12280 2300 12280 {lab=vss}
C {devices/lab_pin.sym} 2300 12280 0 0 {name=p3029 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12360 0 0 {name=md36_51
w=8u
l=0.5u
ng=1
m=60
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12330 2300 12330 {lab=dump}
C {devices/lab_pin.sym} 2300 12330 0 0 {name=p3030 sig_type=std_logic lab=dump}
N 2260 12360 2260 12360 {lab=g36_51n}
C {devices/lab_pin.sym} 2260 12360 1 0 {name=p3031 sig_type=std_logic lab=g36_51n}
N 2300 12390 2300 12390 {lab=w36_51}
C {devices/lab_pin.sym} 2300 12390 0 0 {name=p3032 sig_type=std_logic lab=w36_51}
N 2300 12360 2300 12360 {lab=vss}
C {devices/lab_pin.sym} 2300 12360 0 0 {name=p3033 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 12560 0 0 {name=xa36_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 12540 1340 12540 {lab=b52}
C {devices/lab_pin.sym} 1340 12540 0 0 {name=p3034 sig_type=std_logic lab=b52}
N 1340 12580 1340 12580 {lab=ref_36}
C {devices/lab_pin.sym} 1340 12580 0 0 {name=p3035 sig_type=std_logic lab=ref_36}
N 1460 12560 1460 12560 {lab=s36_52}
C {devices/lab_pin.sym} 1460 12560 0 0 {name=p3036 sig_type=std_logic lab=s36_52}
C {sg13g2_buf_16.sym} 1600 12560 0 0 {name=xb36_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 12560 1560 12560 {lab=s36_52}
C {devices/lab_pin.sym} 1560 12560 0 0 {name=p3037 sig_type=std_logic lab=s36_52}
N 1640 12560 1640 12560 {lab=g36_52}
C {devices/lab_pin.sym} 1640 12560 0 0 {name=p3038 sig_type=std_logic lab=g36_52}
C {sg13g2_inv_16.sym} 1760 12560 0 0 {name=xi36_52 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 12560 1720 12560 {lab=g36_52}
C {devices/lab_pin.sym} 1720 12560 0 0 {name=p3039 sig_type=std_logic lab=g36_52}
N 1800 12560 1800 12560 {lab=g36_52n}
C {devices/lab_pin.sym} 1800 12560 0 0 {name=p3040 sig_type=std_logic lab=g36_52n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 12560 0 0 {name=ms36_52
w=8u
l=8u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 12530 1980 12530 {lab=n36_52}
C {devices/lab_pin.sym} 1980 12530 0 0 {name=p3041 sig_type=std_logic lab=n36_52}
N 1940 12560 1940 12560 {lab=vg36}
C {devices/lab_pin.sym} 1940 12560 1 0 {name=p3042 sig_type=std_logic lab=vg36}
N 1980 12590 1980 12590 {lab=vss}
C {devices/lab_pin.sym} 1980 12590 0 0 {name=p3043 sig_type=std_logic lab=vss}
N 1980 12560 1980 12560 {lab=vss}
C {devices/lab_pin.sym} 1980 12560 0 0 {name=p3044 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 12560 0 0 {name=mc36_52
w=8u
l=8u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 12530 2140 12530 {lab=w36_52}
C {devices/lab_pin.sym} 2140 12530 0 0 {name=p3045 sig_type=std_logic lab=w36_52}
N 2100 12560 2100 12560 {lab=vcas}
C {devices/lab_pin.sym} 2100 12560 1 0 {name=p3046 sig_type=std_logic lab=vcas}
N 2140 12590 2140 12590 {lab=n36_52}
C {devices/lab_pin.sym} 2140 12590 0 0 {name=p3047 sig_type=std_logic lab=n36_52}
N 2140 12560 2140 12560 {lab=vss}
C {devices/lab_pin.sym} 2140 12560 0 0 {name=p3048 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12520 0 0 {name=mo36_52
w=8u
l=0.5u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12490 2300 12490 {lab=out}
C {devices/lab_pin.sym} 2300 12490 0 0 {name=p3049 sig_type=std_logic lab=out}
N 2260 12520 2260 12520 {lab=g36_52}
C {devices/lab_pin.sym} 2260 12520 1 0 {name=p3050 sig_type=std_logic lab=g36_52}
N 2300 12550 2300 12550 {lab=w36_52}
C {devices/lab_pin.sym} 2300 12550 0 0 {name=p3051 sig_type=std_logic lab=w36_52}
N 2300 12520 2300 12520 {lab=vss}
C {devices/lab_pin.sym} 2300 12520 0 0 {name=p3052 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12600 0 0 {name=md36_52
w=8u
l=0.5u
ng=1
m=48
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12570 2300 12570 {lab=dump}
C {devices/lab_pin.sym} 2300 12570 0 0 {name=p3053 sig_type=std_logic lab=dump}
N 2260 12600 2260 12600 {lab=g36_52n}
C {devices/lab_pin.sym} 2260 12600 1 0 {name=p3054 sig_type=std_logic lab=g36_52n}
N 2300 12630 2300 12630 {lab=w36_52}
C {devices/lab_pin.sym} 2300 12630 0 0 {name=p3055 sig_type=std_logic lab=w36_52}
N 2300 12600 2300 12600 {lab=vss}
C {devices/lab_pin.sym} 2300 12600 0 0 {name=p3056 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 12800 0 0 {name=xa36_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 12780 1340 12780 {lab=b53}
C {devices/lab_pin.sym} 1340 12780 0 0 {name=p3057 sig_type=std_logic lab=b53}
N 1340 12820 1340 12820 {lab=ref_36}
C {devices/lab_pin.sym} 1340 12820 0 0 {name=p3058 sig_type=std_logic lab=ref_36}
N 1460 12800 1460 12800 {lab=s36_53}
C {devices/lab_pin.sym} 1460 12800 0 0 {name=p3059 sig_type=std_logic lab=s36_53}
C {sg13g2_buf_16.sym} 1600 12800 0 0 {name=xb36_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 12800 1560 12800 {lab=s36_53}
C {devices/lab_pin.sym} 1560 12800 0 0 {name=p3060 sig_type=std_logic lab=s36_53}
N 1640 12800 1640 12800 {lab=g36_53}
C {devices/lab_pin.sym} 1640 12800 0 0 {name=p3061 sig_type=std_logic lab=g36_53}
C {sg13g2_inv_16.sym} 1760 12800 0 0 {name=xi36_53 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 12800 1720 12800 {lab=g36_53}
C {devices/lab_pin.sym} 1720 12800 0 0 {name=p3062 sig_type=std_logic lab=g36_53}
N 1800 12800 1800 12800 {lab=g36_53n}
C {devices/lab_pin.sym} 1800 12800 0 0 {name=p3063 sig_type=std_logic lab=g36_53n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 12800 0 0 {name=ms36_53
w=8u
l=8u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 12770 1980 12770 {lab=n36_53}
C {devices/lab_pin.sym} 1980 12770 0 0 {name=p3064 sig_type=std_logic lab=n36_53}
N 1940 12800 1940 12800 {lab=vg36}
C {devices/lab_pin.sym} 1940 12800 1 0 {name=p3065 sig_type=std_logic lab=vg36}
N 1980 12830 1980 12830 {lab=vss}
C {devices/lab_pin.sym} 1980 12830 0 0 {name=p3066 sig_type=std_logic lab=vss}
N 1980 12800 1980 12800 {lab=vss}
C {devices/lab_pin.sym} 1980 12800 0 0 {name=p3067 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 12800 0 0 {name=mc36_53
w=8u
l=8u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 12770 2140 12770 {lab=w36_53}
C {devices/lab_pin.sym} 2140 12770 0 0 {name=p3068 sig_type=std_logic lab=w36_53}
N 2100 12800 2100 12800 {lab=vcas}
C {devices/lab_pin.sym} 2100 12800 1 0 {name=p3069 sig_type=std_logic lab=vcas}
N 2140 12830 2140 12830 {lab=n36_53}
C {devices/lab_pin.sym} 2140 12830 0 0 {name=p3070 sig_type=std_logic lab=n36_53}
N 2140 12800 2140 12800 {lab=vss}
C {devices/lab_pin.sym} 2140 12800 0 0 {name=p3071 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12760 0 0 {name=mo36_53
w=8u
l=0.5u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12730 2300 12730 {lab=out}
C {devices/lab_pin.sym} 2300 12730 0 0 {name=p3072 sig_type=std_logic lab=out}
N 2260 12760 2260 12760 {lab=g36_53}
C {devices/lab_pin.sym} 2260 12760 1 0 {name=p3073 sig_type=std_logic lab=g36_53}
N 2300 12790 2300 12790 {lab=w36_53}
C {devices/lab_pin.sym} 2300 12790 0 0 {name=p3074 sig_type=std_logic lab=w36_53}
N 2300 12760 2300 12760 {lab=vss}
C {devices/lab_pin.sym} 2300 12760 0 0 {name=p3075 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 12840 0 0 {name=md36_53
w=8u
l=0.5u
ng=1
m=37
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12810 2300 12810 {lab=dump}
C {devices/lab_pin.sym} 2300 12810 0 0 {name=p3076 sig_type=std_logic lab=dump}
N 2260 12840 2260 12840 {lab=g36_53n}
C {devices/lab_pin.sym} 2260 12840 1 0 {name=p3077 sig_type=std_logic lab=g36_53n}
N 2300 12870 2300 12870 {lab=w36_53}
C {devices/lab_pin.sym} 2300 12870 0 0 {name=p3078 sig_type=std_logic lab=w36_53}
N 2300 12840 2300 12840 {lab=vss}
C {devices/lab_pin.sym} 2300 12840 0 0 {name=p3079 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 13040 0 0 {name=xa36_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 13020 1340 13020 {lab=b54}
C {devices/lab_pin.sym} 1340 13020 0 0 {name=p3080 sig_type=std_logic lab=b54}
N 1340 13060 1340 13060 {lab=ref_36}
C {devices/lab_pin.sym} 1340 13060 0 0 {name=p3081 sig_type=std_logic lab=ref_36}
N 1460 13040 1460 13040 {lab=s36_54}
C {devices/lab_pin.sym} 1460 13040 0 0 {name=p3082 sig_type=std_logic lab=s36_54}
C {sg13g2_buf_16.sym} 1600 13040 0 0 {name=xb36_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 13040 1560 13040 {lab=s36_54}
C {devices/lab_pin.sym} 1560 13040 0 0 {name=p3083 sig_type=std_logic lab=s36_54}
N 1640 13040 1640 13040 {lab=g36_54}
C {devices/lab_pin.sym} 1640 13040 0 0 {name=p3084 sig_type=std_logic lab=g36_54}
C {sg13g2_inv_16.sym} 1760 13040 0 0 {name=xi36_54 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 13040 1720 13040 {lab=g36_54}
C {devices/lab_pin.sym} 1720 13040 0 0 {name=p3085 sig_type=std_logic lab=g36_54}
N 1800 13040 1800 13040 {lab=g36_54n}
C {devices/lab_pin.sym} 1800 13040 0 0 {name=p3086 sig_type=std_logic lab=g36_54n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 13040 0 0 {name=ms36_54
w=8u
l=8u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 13010 1980 13010 {lab=n36_54}
C {devices/lab_pin.sym} 1980 13010 0 0 {name=p3087 sig_type=std_logic lab=n36_54}
N 1940 13040 1940 13040 {lab=vg36}
C {devices/lab_pin.sym} 1940 13040 1 0 {name=p3088 sig_type=std_logic lab=vg36}
N 1980 13070 1980 13070 {lab=vss}
C {devices/lab_pin.sym} 1980 13070 0 0 {name=p3089 sig_type=std_logic lab=vss}
N 1980 13040 1980 13040 {lab=vss}
C {devices/lab_pin.sym} 1980 13040 0 0 {name=p3090 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 13040 0 0 {name=mc36_54
w=8u
l=8u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 13010 2140 13010 {lab=w36_54}
C {devices/lab_pin.sym} 2140 13010 0 0 {name=p3091 sig_type=std_logic lab=w36_54}
N 2100 13040 2100 13040 {lab=vcas}
C {devices/lab_pin.sym} 2100 13040 1 0 {name=p3092 sig_type=std_logic lab=vcas}
N 2140 13070 2140 13070 {lab=n36_54}
C {devices/lab_pin.sym} 2140 13070 0 0 {name=p3093 sig_type=std_logic lab=n36_54}
N 2140 13040 2140 13040 {lab=vss}
C {devices/lab_pin.sym} 2140 13040 0 0 {name=p3094 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13000 0 0 {name=mo36_54
w=8u
l=0.5u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 12970 2300 12970 {lab=out}
C {devices/lab_pin.sym} 2300 12970 0 0 {name=p3095 sig_type=std_logic lab=out}
N 2260 13000 2260 13000 {lab=g36_54}
C {devices/lab_pin.sym} 2260 13000 1 0 {name=p3096 sig_type=std_logic lab=g36_54}
N 2300 13030 2300 13030 {lab=w36_54}
C {devices/lab_pin.sym} 2300 13030 0 0 {name=p3097 sig_type=std_logic lab=w36_54}
N 2300 13000 2300 13000 {lab=vss}
C {devices/lab_pin.sym} 2300 13000 0 0 {name=p3098 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13080 0 0 {name=md36_54
w=8u
l=0.5u
ng=1
m=28
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13050 2300 13050 {lab=dump}
C {devices/lab_pin.sym} 2300 13050 0 0 {name=p3099 sig_type=std_logic lab=dump}
N 2260 13080 2260 13080 {lab=g36_54n}
C {devices/lab_pin.sym} 2260 13080 1 0 {name=p3100 sig_type=std_logic lab=g36_54n}
N 2300 13110 2300 13110 {lab=w36_54}
C {devices/lab_pin.sym} 2300 13110 0 0 {name=p3101 sig_type=std_logic lab=w36_54}
N 2300 13080 2300 13080 {lab=vss}
C {devices/lab_pin.sym} 2300 13080 0 0 {name=p3102 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 13280 0 0 {name=xa36_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 13260 1340 13260 {lab=b55}
C {devices/lab_pin.sym} 1340 13260 0 0 {name=p3103 sig_type=std_logic lab=b55}
N 1340 13300 1340 13300 {lab=ref_36}
C {devices/lab_pin.sym} 1340 13300 0 0 {name=p3104 sig_type=std_logic lab=ref_36}
N 1460 13280 1460 13280 {lab=s36_55}
C {devices/lab_pin.sym} 1460 13280 0 0 {name=p3105 sig_type=std_logic lab=s36_55}
C {sg13g2_buf_16.sym} 1600 13280 0 0 {name=xb36_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 13280 1560 13280 {lab=s36_55}
C {devices/lab_pin.sym} 1560 13280 0 0 {name=p3106 sig_type=std_logic lab=s36_55}
N 1640 13280 1640 13280 {lab=g36_55}
C {devices/lab_pin.sym} 1640 13280 0 0 {name=p3107 sig_type=std_logic lab=g36_55}
C {sg13g2_inv_16.sym} 1760 13280 0 0 {name=xi36_55 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 13280 1720 13280 {lab=g36_55}
C {devices/lab_pin.sym} 1720 13280 0 0 {name=p3108 sig_type=std_logic lab=g36_55}
N 1800 13280 1800 13280 {lab=g36_55n}
C {devices/lab_pin.sym} 1800 13280 0 0 {name=p3109 sig_type=std_logic lab=g36_55n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 13280 0 0 {name=ms36_55
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 13250 1980 13250 {lab=n36_55}
C {devices/lab_pin.sym} 1980 13250 0 0 {name=p3110 sig_type=std_logic lab=n36_55}
N 1940 13280 1940 13280 {lab=vg36}
C {devices/lab_pin.sym} 1940 13280 1 0 {name=p3111 sig_type=std_logic lab=vg36}
N 1980 13310 1980 13310 {lab=vss}
C {devices/lab_pin.sym} 1980 13310 0 0 {name=p3112 sig_type=std_logic lab=vss}
N 1980 13280 1980 13280 {lab=vss}
C {devices/lab_pin.sym} 1980 13280 0 0 {name=p3113 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 13280 0 0 {name=mc36_55
w=8u
l=8u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 13250 2140 13250 {lab=w36_55}
C {devices/lab_pin.sym} 2140 13250 0 0 {name=p3114 sig_type=std_logic lab=w36_55}
N 2100 13280 2100 13280 {lab=vcas}
C {devices/lab_pin.sym} 2100 13280 1 0 {name=p3115 sig_type=std_logic lab=vcas}
N 2140 13310 2140 13310 {lab=n36_55}
C {devices/lab_pin.sym} 2140 13310 0 0 {name=p3116 sig_type=std_logic lab=n36_55}
N 2140 13280 2140 13280 {lab=vss}
C {devices/lab_pin.sym} 2140 13280 0 0 {name=p3117 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13240 0 0 {name=mo36_55
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13210 2300 13210 {lab=out}
C {devices/lab_pin.sym} 2300 13210 0 0 {name=p3118 sig_type=std_logic lab=out}
N 2260 13240 2260 13240 {lab=g36_55}
C {devices/lab_pin.sym} 2260 13240 1 0 {name=p3119 sig_type=std_logic lab=g36_55}
N 2300 13270 2300 13270 {lab=w36_55}
C {devices/lab_pin.sym} 2300 13270 0 0 {name=p3120 sig_type=std_logic lab=w36_55}
N 2300 13240 2300 13240 {lab=vss}
C {devices/lab_pin.sym} 2300 13240 0 0 {name=p3121 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13320 0 0 {name=md36_55
w=8u
l=0.5u
ng=1
m=19
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13290 2300 13290 {lab=dump}
C {devices/lab_pin.sym} 2300 13290 0 0 {name=p3122 sig_type=std_logic lab=dump}
N 2260 13320 2260 13320 {lab=g36_55n}
C {devices/lab_pin.sym} 2260 13320 1 0 {name=p3123 sig_type=std_logic lab=g36_55n}
N 2300 13350 2300 13350 {lab=w36_55}
C {devices/lab_pin.sym} 2300 13350 0 0 {name=p3124 sig_type=std_logic lab=w36_55}
N 2300 13320 2300 13320 {lab=vss}
C {devices/lab_pin.sym} 2300 13320 0 0 {name=p3125 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 13520 0 0 {name=xa36_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 13500 1340 13500 {lab=b56}
C {devices/lab_pin.sym} 1340 13500 0 0 {name=p3126 sig_type=std_logic lab=b56}
N 1340 13540 1340 13540 {lab=ref_36}
C {devices/lab_pin.sym} 1340 13540 0 0 {name=p3127 sig_type=std_logic lab=ref_36}
N 1460 13520 1460 13520 {lab=s36_56}
C {devices/lab_pin.sym} 1460 13520 0 0 {name=p3128 sig_type=std_logic lab=s36_56}
C {sg13g2_buf_16.sym} 1600 13520 0 0 {name=xb36_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 13520 1560 13520 {lab=s36_56}
C {devices/lab_pin.sym} 1560 13520 0 0 {name=p3129 sig_type=std_logic lab=s36_56}
N 1640 13520 1640 13520 {lab=g36_56}
C {devices/lab_pin.sym} 1640 13520 0 0 {name=p3130 sig_type=std_logic lab=g36_56}
C {sg13g2_inv_16.sym} 1760 13520 0 0 {name=xi36_56 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 13520 1720 13520 {lab=g36_56}
C {devices/lab_pin.sym} 1720 13520 0 0 {name=p3131 sig_type=std_logic lab=g36_56}
N 1800 13520 1800 13520 {lab=g36_56n}
C {devices/lab_pin.sym} 1800 13520 0 0 {name=p3132 sig_type=std_logic lab=g36_56n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 13520 0 0 {name=ms36_56
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 13490 1980 13490 {lab=n36_56}
C {devices/lab_pin.sym} 1980 13490 0 0 {name=p3133 sig_type=std_logic lab=n36_56}
N 1940 13520 1940 13520 {lab=vg36}
C {devices/lab_pin.sym} 1940 13520 1 0 {name=p3134 sig_type=std_logic lab=vg36}
N 1980 13550 1980 13550 {lab=vss}
C {devices/lab_pin.sym} 1980 13550 0 0 {name=p3135 sig_type=std_logic lab=vss}
N 1980 13520 1980 13520 {lab=vss}
C {devices/lab_pin.sym} 1980 13520 0 0 {name=p3136 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 13520 0 0 {name=mc36_56
w=8u
l=8u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 13490 2140 13490 {lab=w36_56}
C {devices/lab_pin.sym} 2140 13490 0 0 {name=p3137 sig_type=std_logic lab=w36_56}
N 2100 13520 2100 13520 {lab=vcas}
C {devices/lab_pin.sym} 2100 13520 1 0 {name=p3138 sig_type=std_logic lab=vcas}
N 2140 13550 2140 13550 {lab=n36_56}
C {devices/lab_pin.sym} 2140 13550 0 0 {name=p3139 sig_type=std_logic lab=n36_56}
N 2140 13520 2140 13520 {lab=vss}
C {devices/lab_pin.sym} 2140 13520 0 0 {name=p3140 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13480 0 0 {name=mo36_56
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13450 2300 13450 {lab=out}
C {devices/lab_pin.sym} 2300 13450 0 0 {name=p3141 sig_type=std_logic lab=out}
N 2260 13480 2260 13480 {lab=g36_56}
C {devices/lab_pin.sym} 2260 13480 1 0 {name=p3142 sig_type=std_logic lab=g36_56}
N 2300 13510 2300 13510 {lab=w36_56}
C {devices/lab_pin.sym} 2300 13510 0 0 {name=p3143 sig_type=std_logic lab=w36_56}
N 2300 13480 2300 13480 {lab=vss}
C {devices/lab_pin.sym} 2300 13480 0 0 {name=p3144 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13560 0 0 {name=md36_56
w=8u
l=0.5u
ng=1
m=13
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13530 2300 13530 {lab=dump}
C {devices/lab_pin.sym} 2300 13530 0 0 {name=p3145 sig_type=std_logic lab=dump}
N 2260 13560 2260 13560 {lab=g36_56n}
C {devices/lab_pin.sym} 2260 13560 1 0 {name=p3146 sig_type=std_logic lab=g36_56n}
N 2300 13590 2300 13590 {lab=w36_56}
C {devices/lab_pin.sym} 2300 13590 0 0 {name=p3147 sig_type=std_logic lab=w36_56}
N 2300 13560 2300 13560 {lab=vss}
C {devices/lab_pin.sym} 2300 13560 0 0 {name=p3148 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 13760 0 0 {name=xa36_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 13740 1340 13740 {lab=b57}
C {devices/lab_pin.sym} 1340 13740 0 0 {name=p3149 sig_type=std_logic lab=b57}
N 1340 13780 1340 13780 {lab=ref_36}
C {devices/lab_pin.sym} 1340 13780 0 0 {name=p3150 sig_type=std_logic lab=ref_36}
N 1460 13760 1460 13760 {lab=s36_57}
C {devices/lab_pin.sym} 1460 13760 0 0 {name=p3151 sig_type=std_logic lab=s36_57}
C {sg13g2_buf_16.sym} 1600 13760 0 0 {name=xb36_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 13760 1560 13760 {lab=s36_57}
C {devices/lab_pin.sym} 1560 13760 0 0 {name=p3152 sig_type=std_logic lab=s36_57}
N 1640 13760 1640 13760 {lab=g36_57}
C {devices/lab_pin.sym} 1640 13760 0 0 {name=p3153 sig_type=std_logic lab=g36_57}
C {sg13g2_inv_16.sym} 1760 13760 0 0 {name=xi36_57 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 13760 1720 13760 {lab=g36_57}
C {devices/lab_pin.sym} 1720 13760 0 0 {name=p3154 sig_type=std_logic lab=g36_57}
N 1800 13760 1800 13760 {lab=g36_57n}
C {devices/lab_pin.sym} 1800 13760 0 0 {name=p3155 sig_type=std_logic lab=g36_57n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 13760 0 0 {name=ms36_57
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 13730 1980 13730 {lab=n36_57}
C {devices/lab_pin.sym} 1980 13730 0 0 {name=p3156 sig_type=std_logic lab=n36_57}
N 1940 13760 1940 13760 {lab=vg36}
C {devices/lab_pin.sym} 1940 13760 1 0 {name=p3157 sig_type=std_logic lab=vg36}
N 1980 13790 1980 13790 {lab=vss}
C {devices/lab_pin.sym} 1980 13790 0 0 {name=p3158 sig_type=std_logic lab=vss}
N 1980 13760 1980 13760 {lab=vss}
C {devices/lab_pin.sym} 1980 13760 0 0 {name=p3159 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 13760 0 0 {name=mc36_57
w=8u
l=8u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 13730 2140 13730 {lab=w36_57}
C {devices/lab_pin.sym} 2140 13730 0 0 {name=p3160 sig_type=std_logic lab=w36_57}
N 2100 13760 2100 13760 {lab=vcas}
C {devices/lab_pin.sym} 2100 13760 1 0 {name=p3161 sig_type=std_logic lab=vcas}
N 2140 13790 2140 13790 {lab=n36_57}
C {devices/lab_pin.sym} 2140 13790 0 0 {name=p3162 sig_type=std_logic lab=n36_57}
N 2140 13760 2140 13760 {lab=vss}
C {devices/lab_pin.sym} 2140 13760 0 0 {name=p3163 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13720 0 0 {name=mo36_57
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13690 2300 13690 {lab=out}
C {devices/lab_pin.sym} 2300 13690 0 0 {name=p3164 sig_type=std_logic lab=out}
N 2260 13720 2260 13720 {lab=g36_57}
C {devices/lab_pin.sym} 2260 13720 1 0 {name=p3165 sig_type=std_logic lab=g36_57}
N 2300 13750 2300 13750 {lab=w36_57}
C {devices/lab_pin.sym} 2300 13750 0 0 {name=p3166 sig_type=std_logic lab=w36_57}
N 2300 13720 2300 13720 {lab=vss}
C {devices/lab_pin.sym} 2300 13720 0 0 {name=p3167 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13800 0 0 {name=md36_57
w=8u
l=0.5u
ng=1
m=7
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13770 2300 13770 {lab=dump}
C {devices/lab_pin.sym} 2300 13770 0 0 {name=p3168 sig_type=std_logic lab=dump}
N 2260 13800 2260 13800 {lab=g36_57n}
C {devices/lab_pin.sym} 2260 13800 1 0 {name=p3169 sig_type=std_logic lab=g36_57n}
N 2300 13830 2300 13830 {lab=w36_57}
C {devices/lab_pin.sym} 2300 13830 0 0 {name=p3170 sig_type=std_logic lab=w36_57}
N 2300 13800 2300 13800 {lab=vss}
C {devices/lab_pin.sym} 2300 13800 0 0 {name=p3171 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 14000 0 0 {name=xa36_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 13980 1340 13980 {lab=b58}
C {devices/lab_pin.sym} 1340 13980 0 0 {name=p3172 sig_type=std_logic lab=b58}
N 1340 14020 1340 14020 {lab=ref_36}
C {devices/lab_pin.sym} 1340 14020 0 0 {name=p3173 sig_type=std_logic lab=ref_36}
N 1460 14000 1460 14000 {lab=s36_58}
C {devices/lab_pin.sym} 1460 14000 0 0 {name=p3174 sig_type=std_logic lab=s36_58}
C {sg13g2_buf_16.sym} 1600 14000 0 0 {name=xb36_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 14000 1560 14000 {lab=s36_58}
C {devices/lab_pin.sym} 1560 14000 0 0 {name=p3175 sig_type=std_logic lab=s36_58}
N 1640 14000 1640 14000 {lab=g36_58}
C {devices/lab_pin.sym} 1640 14000 0 0 {name=p3176 sig_type=std_logic lab=g36_58}
C {sg13g2_inv_16.sym} 1760 14000 0 0 {name=xi36_58 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 14000 1720 14000 {lab=g36_58}
C {devices/lab_pin.sym} 1720 14000 0 0 {name=p3177 sig_type=std_logic lab=g36_58}
N 1800 14000 1800 14000 {lab=g36_58n}
C {devices/lab_pin.sym} 1800 14000 0 0 {name=p3178 sig_type=std_logic lab=g36_58n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 14000 0 0 {name=ms36_58
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 13970 1980 13970 {lab=n36_58}
C {devices/lab_pin.sym} 1980 13970 0 0 {name=p3179 sig_type=std_logic lab=n36_58}
N 1940 14000 1940 14000 {lab=vg36}
C {devices/lab_pin.sym} 1940 14000 1 0 {name=p3180 sig_type=std_logic lab=vg36}
N 1980 14030 1980 14030 {lab=vss}
C {devices/lab_pin.sym} 1980 14030 0 0 {name=p3181 sig_type=std_logic lab=vss}
N 1980 14000 1980 14000 {lab=vss}
C {devices/lab_pin.sym} 1980 14000 0 0 {name=p3182 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 14000 0 0 {name=mc36_58
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 13970 2140 13970 {lab=w36_58}
C {devices/lab_pin.sym} 2140 13970 0 0 {name=p3183 sig_type=std_logic lab=w36_58}
N 2100 14000 2100 14000 {lab=vcas}
C {devices/lab_pin.sym} 2100 14000 1 0 {name=p3184 sig_type=std_logic lab=vcas}
N 2140 14030 2140 14030 {lab=n36_58}
C {devices/lab_pin.sym} 2140 14030 0 0 {name=p3185 sig_type=std_logic lab=n36_58}
N 2140 14000 2140 14000 {lab=vss}
C {devices/lab_pin.sym} 2140 14000 0 0 {name=p3186 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 13960 0 0 {name=mo36_58
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 13930 2300 13930 {lab=out}
C {devices/lab_pin.sym} 2300 13930 0 0 {name=p3187 sig_type=std_logic lab=out}
N 2260 13960 2260 13960 {lab=g36_58}
C {devices/lab_pin.sym} 2260 13960 1 0 {name=p3188 sig_type=std_logic lab=g36_58}
N 2300 13990 2300 13990 {lab=w36_58}
C {devices/lab_pin.sym} 2300 13990 0 0 {name=p3189 sig_type=std_logic lab=w36_58}
N 2300 13960 2300 13960 {lab=vss}
C {devices/lab_pin.sym} 2300 13960 0 0 {name=p3190 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14040 0 0 {name=md36_58
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14010 2300 14010 {lab=dump}
C {devices/lab_pin.sym} 2300 14010 0 0 {name=p3191 sig_type=std_logic lab=dump}
N 2260 14040 2260 14040 {lab=g36_58n}
C {devices/lab_pin.sym} 2260 14040 1 0 {name=p3192 sig_type=std_logic lab=g36_58n}
N 2300 14070 2300 14070 {lab=w36_58}
C {devices/lab_pin.sym} 2300 14070 0 0 {name=p3193 sig_type=std_logic lab=w36_58}
N 2300 14040 2300 14040 {lab=vss}
C {devices/lab_pin.sym} 2300 14040 0 0 {name=p3194 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 14480 0 0 {name=xa36_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 14460 1340 14460 {lab=b60n}
C {devices/lab_pin.sym} 1340 14460 0 0 {name=p3195 sig_type=std_logic lab=b60n}
N 1340 14500 1340 14500 {lab=ref_36}
C {devices/lab_pin.sym} 1340 14500 0 0 {name=p3196 sig_type=std_logic lab=ref_36}
N 1460 14480 1460 14480 {lab=s36_60}
C {devices/lab_pin.sym} 1460 14480 0 0 {name=p3197 sig_type=std_logic lab=s36_60}
C {sg13g2_buf_16.sym} 1600 14480 0 0 {name=xb36_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 14480 1560 14480 {lab=s36_60}
C {devices/lab_pin.sym} 1560 14480 0 0 {name=p3198 sig_type=std_logic lab=s36_60}
N 1640 14480 1640 14480 {lab=g36_60}
C {devices/lab_pin.sym} 1640 14480 0 0 {name=p3199 sig_type=std_logic lab=g36_60}
C {sg13g2_inv_16.sym} 1760 14480 0 0 {name=xi36_60 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 14480 1720 14480 {lab=g36_60}
C {devices/lab_pin.sym} 1720 14480 0 0 {name=p3200 sig_type=std_logic lab=g36_60}
N 1800 14480 1800 14480 {lab=g36_60n}
C {devices/lab_pin.sym} 1800 14480 0 0 {name=p3201 sig_type=std_logic lab=g36_60n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 14480 0 0 {name=ms36_60
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 14450 1980 14450 {lab=n36_60}
C {devices/lab_pin.sym} 1980 14450 0 0 {name=p3202 sig_type=std_logic lab=n36_60}
N 1940 14480 1940 14480 {lab=vg36}
C {devices/lab_pin.sym} 1940 14480 1 0 {name=p3203 sig_type=std_logic lab=vg36}
N 1980 14510 1980 14510 {lab=vss}
C {devices/lab_pin.sym} 1980 14510 0 0 {name=p3204 sig_type=std_logic lab=vss}
N 1980 14480 1980 14480 {lab=vss}
C {devices/lab_pin.sym} 1980 14480 0 0 {name=p3205 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 14480 0 0 {name=mc36_60
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 14450 2140 14450 {lab=w36_60}
C {devices/lab_pin.sym} 2140 14450 0 0 {name=p3206 sig_type=std_logic lab=w36_60}
N 2100 14480 2100 14480 {lab=vcas}
C {devices/lab_pin.sym} 2100 14480 1 0 {name=p3207 sig_type=std_logic lab=vcas}
N 2140 14510 2140 14510 {lab=n36_60}
C {devices/lab_pin.sym} 2140 14510 0 0 {name=p3208 sig_type=std_logic lab=n36_60}
N 2140 14480 2140 14480 {lab=vss}
C {devices/lab_pin.sym} 2140 14480 0 0 {name=p3209 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14440 0 0 {name=mo36_60
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14410 2300 14410 {lab=out}
C {devices/lab_pin.sym} 2300 14410 0 0 {name=p3210 sig_type=std_logic lab=out}
N 2260 14440 2260 14440 {lab=g36_60}
C {devices/lab_pin.sym} 2260 14440 1 0 {name=p3211 sig_type=std_logic lab=g36_60}
N 2300 14470 2300 14470 {lab=w36_60}
C {devices/lab_pin.sym} 2300 14470 0 0 {name=p3212 sig_type=std_logic lab=w36_60}
N 2300 14440 2300 14440 {lab=vss}
C {devices/lab_pin.sym} 2300 14440 0 0 {name=p3213 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14520 0 0 {name=md36_60
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14490 2300 14490 {lab=dump}
C {devices/lab_pin.sym} 2300 14490 0 0 {name=p3214 sig_type=std_logic lab=dump}
N 2260 14520 2260 14520 {lab=g36_60n}
C {devices/lab_pin.sym} 2260 14520 1 0 {name=p3215 sig_type=std_logic lab=g36_60n}
N 2300 14550 2300 14550 {lab=w36_60}
C {devices/lab_pin.sym} 2300 14550 0 0 {name=p3216 sig_type=std_logic lab=w36_60}
N 2300 14520 2300 14520 {lab=vss}
C {devices/lab_pin.sym} 2300 14520 0 0 {name=p3217 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 14720 0 0 {name=xa36_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 14700 1340 14700 {lab=b61n}
C {devices/lab_pin.sym} 1340 14700 0 0 {name=p3218 sig_type=std_logic lab=b61n}
N 1340 14740 1340 14740 {lab=ref_36}
C {devices/lab_pin.sym} 1340 14740 0 0 {name=p3219 sig_type=std_logic lab=ref_36}
N 1460 14720 1460 14720 {lab=s36_61}
C {devices/lab_pin.sym} 1460 14720 0 0 {name=p3220 sig_type=std_logic lab=s36_61}
C {sg13g2_buf_16.sym} 1600 14720 0 0 {name=xb36_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 14720 1560 14720 {lab=s36_61}
C {devices/lab_pin.sym} 1560 14720 0 0 {name=p3221 sig_type=std_logic lab=s36_61}
N 1640 14720 1640 14720 {lab=g36_61}
C {devices/lab_pin.sym} 1640 14720 0 0 {name=p3222 sig_type=std_logic lab=g36_61}
C {sg13g2_inv_16.sym} 1760 14720 0 0 {name=xi36_61 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 14720 1720 14720 {lab=g36_61}
C {devices/lab_pin.sym} 1720 14720 0 0 {name=p3223 sig_type=std_logic lab=g36_61}
N 1800 14720 1800 14720 {lab=g36_61n}
C {devices/lab_pin.sym} 1800 14720 0 0 {name=p3224 sig_type=std_logic lab=g36_61n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 14720 0 0 {name=ms36_61
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 14690 1980 14690 {lab=n36_61}
C {devices/lab_pin.sym} 1980 14690 0 0 {name=p3225 sig_type=std_logic lab=n36_61}
N 1940 14720 1940 14720 {lab=vg36}
C {devices/lab_pin.sym} 1940 14720 1 0 {name=p3226 sig_type=std_logic lab=vg36}
N 1980 14750 1980 14750 {lab=vss}
C {devices/lab_pin.sym} 1980 14750 0 0 {name=p3227 sig_type=std_logic lab=vss}
N 1980 14720 1980 14720 {lab=vss}
C {devices/lab_pin.sym} 1980 14720 0 0 {name=p3228 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 14720 0 0 {name=mc36_61
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 14690 2140 14690 {lab=w36_61}
C {devices/lab_pin.sym} 2140 14690 0 0 {name=p3229 sig_type=std_logic lab=w36_61}
N 2100 14720 2100 14720 {lab=vcas}
C {devices/lab_pin.sym} 2100 14720 1 0 {name=p3230 sig_type=std_logic lab=vcas}
N 2140 14750 2140 14750 {lab=n36_61}
C {devices/lab_pin.sym} 2140 14750 0 0 {name=p3231 sig_type=std_logic lab=n36_61}
N 2140 14720 2140 14720 {lab=vss}
C {devices/lab_pin.sym} 2140 14720 0 0 {name=p3232 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14680 0 0 {name=mo36_61
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14650 2300 14650 {lab=out}
C {devices/lab_pin.sym} 2300 14650 0 0 {name=p3233 sig_type=std_logic lab=out}
N 2260 14680 2260 14680 {lab=g36_61}
C {devices/lab_pin.sym} 2260 14680 1 0 {name=p3234 sig_type=std_logic lab=g36_61}
N 2300 14710 2300 14710 {lab=w36_61}
C {devices/lab_pin.sym} 2300 14710 0 0 {name=p3235 sig_type=std_logic lab=w36_61}
N 2300 14680 2300 14680 {lab=vss}
C {devices/lab_pin.sym} 2300 14680 0 0 {name=p3236 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14760 0 0 {name=md36_61
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14730 2300 14730 {lab=dump}
C {devices/lab_pin.sym} 2300 14730 0 0 {name=p3237 sig_type=std_logic lab=dump}
N 2260 14760 2260 14760 {lab=g36_61n}
C {devices/lab_pin.sym} 2260 14760 1 0 {name=p3238 sig_type=std_logic lab=g36_61n}
N 2300 14790 2300 14790 {lab=w36_61}
C {devices/lab_pin.sym} 2300 14790 0 0 {name=p3239 sig_type=std_logic lab=w36_61}
N 2300 14760 2300 14760 {lab=vss}
C {devices/lab_pin.sym} 2300 14760 0 0 {name=p3240 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 14960 0 0 {name=xa36_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 14940 1340 14940 {lab=b62n}
C {devices/lab_pin.sym} 1340 14940 0 0 {name=p3241 sig_type=std_logic lab=b62n}
N 1340 14980 1340 14980 {lab=ref_36}
C {devices/lab_pin.sym} 1340 14980 0 0 {name=p3242 sig_type=std_logic lab=ref_36}
N 1460 14960 1460 14960 {lab=s36_62}
C {devices/lab_pin.sym} 1460 14960 0 0 {name=p3243 sig_type=std_logic lab=s36_62}
C {sg13g2_buf_16.sym} 1600 14960 0 0 {name=xb36_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 14960 1560 14960 {lab=s36_62}
C {devices/lab_pin.sym} 1560 14960 0 0 {name=p3244 sig_type=std_logic lab=s36_62}
N 1640 14960 1640 14960 {lab=g36_62}
C {devices/lab_pin.sym} 1640 14960 0 0 {name=p3245 sig_type=std_logic lab=g36_62}
C {sg13g2_inv_16.sym} 1760 14960 0 0 {name=xi36_62 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 14960 1720 14960 {lab=g36_62}
C {devices/lab_pin.sym} 1720 14960 0 0 {name=p3246 sig_type=std_logic lab=g36_62}
N 1800 14960 1800 14960 {lab=g36_62n}
C {devices/lab_pin.sym} 1800 14960 0 0 {name=p3247 sig_type=std_logic lab=g36_62n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 14960 0 0 {name=ms36_62
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 14930 1980 14930 {lab=n36_62}
C {devices/lab_pin.sym} 1980 14930 0 0 {name=p3248 sig_type=std_logic lab=n36_62}
N 1940 14960 1940 14960 {lab=vg36}
C {devices/lab_pin.sym} 1940 14960 1 0 {name=p3249 sig_type=std_logic lab=vg36}
N 1980 14990 1980 14990 {lab=vss}
C {devices/lab_pin.sym} 1980 14990 0 0 {name=p3250 sig_type=std_logic lab=vss}
N 1980 14960 1980 14960 {lab=vss}
C {devices/lab_pin.sym} 1980 14960 0 0 {name=p3251 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 14960 0 0 {name=mc36_62
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 14930 2140 14930 {lab=w36_62}
C {devices/lab_pin.sym} 2140 14930 0 0 {name=p3252 sig_type=std_logic lab=w36_62}
N 2100 14960 2100 14960 {lab=vcas}
C {devices/lab_pin.sym} 2100 14960 1 0 {name=p3253 sig_type=std_logic lab=vcas}
N 2140 14990 2140 14990 {lab=n36_62}
C {devices/lab_pin.sym} 2140 14990 0 0 {name=p3254 sig_type=std_logic lab=n36_62}
N 2140 14960 2140 14960 {lab=vss}
C {devices/lab_pin.sym} 2140 14960 0 0 {name=p3255 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 14920 0 0 {name=mo36_62
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14890 2300 14890 {lab=out}
C {devices/lab_pin.sym} 2300 14890 0 0 {name=p3256 sig_type=std_logic lab=out}
N 2260 14920 2260 14920 {lab=g36_62}
C {devices/lab_pin.sym} 2260 14920 1 0 {name=p3257 sig_type=std_logic lab=g36_62}
N 2300 14950 2300 14950 {lab=w36_62}
C {devices/lab_pin.sym} 2300 14950 0 0 {name=p3258 sig_type=std_logic lab=w36_62}
N 2300 14920 2300 14920 {lab=vss}
C {devices/lab_pin.sym} 2300 14920 0 0 {name=p3259 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15000 0 0 {name=md36_62
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 14970 2300 14970 {lab=dump}
C {devices/lab_pin.sym} 2300 14970 0 0 {name=p3260 sig_type=std_logic lab=dump}
N 2260 15000 2260 15000 {lab=g36_62n}
C {devices/lab_pin.sym} 2260 15000 1 0 {name=p3261 sig_type=std_logic lab=g36_62n}
N 2300 15030 2300 15030 {lab=w36_62}
C {devices/lab_pin.sym} 2300 15030 0 0 {name=p3262 sig_type=std_logic lab=w36_62}
N 2300 15000 2300 15000 {lab=vss}
C {devices/lab_pin.sym} 2300 15000 0 0 {name=p3263 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 15200 0 0 {name=xa36_63 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 15180 1340 15180 {lab=b63n}
C {devices/lab_pin.sym} 1340 15180 0 0 {name=p3264 sig_type=std_logic lab=b63n}
N 1340 15220 1340 15220 {lab=ref_36}
C {devices/lab_pin.sym} 1340 15220 0 0 {name=p3265 sig_type=std_logic lab=ref_36}
N 1460 15200 1460 15200 {lab=s36_63}
C {devices/lab_pin.sym} 1460 15200 0 0 {name=p3266 sig_type=std_logic lab=s36_63}
C {sg13g2_buf_16.sym} 1600 15200 0 0 {name=xb36_63 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 15200 1560 15200 {lab=s36_63}
C {devices/lab_pin.sym} 1560 15200 0 0 {name=p3267 sig_type=std_logic lab=s36_63}
N 1640 15200 1640 15200 {lab=g36_63}
C {devices/lab_pin.sym} 1640 15200 0 0 {name=p3268 sig_type=std_logic lab=g36_63}
C {sg13g2_inv_16.sym} 1760 15200 0 0 {name=xi36_63 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 15200 1720 15200 {lab=g36_63}
C {devices/lab_pin.sym} 1720 15200 0 0 {name=p3269 sig_type=std_logic lab=g36_63}
N 1800 15200 1800 15200 {lab=g36_63n}
C {devices/lab_pin.sym} 1800 15200 0 0 {name=p3270 sig_type=std_logic lab=g36_63n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 15200 0 0 {name=ms36_63
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 15170 1980 15170 {lab=n36_63}
C {devices/lab_pin.sym} 1980 15170 0 0 {name=p3271 sig_type=std_logic lab=n36_63}
N 1940 15200 1940 15200 {lab=vg36}
C {devices/lab_pin.sym} 1940 15200 1 0 {name=p3272 sig_type=std_logic lab=vg36}
N 1980 15230 1980 15230 {lab=vss}
C {devices/lab_pin.sym} 1980 15230 0 0 {name=p3273 sig_type=std_logic lab=vss}
N 1980 15200 1980 15200 {lab=vss}
C {devices/lab_pin.sym} 1980 15200 0 0 {name=p3274 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 15200 0 0 {name=mc36_63
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 15170 2140 15170 {lab=w36_63}
C {devices/lab_pin.sym} 2140 15170 0 0 {name=p3275 sig_type=std_logic lab=w36_63}
N 2100 15200 2100 15200 {lab=vcas}
C {devices/lab_pin.sym} 2100 15200 1 0 {name=p3276 sig_type=std_logic lab=vcas}
N 2140 15230 2140 15230 {lab=n36_63}
C {devices/lab_pin.sym} 2140 15230 0 0 {name=p3277 sig_type=std_logic lab=n36_63}
N 2140 15200 2140 15200 {lab=vss}
C {devices/lab_pin.sym} 2140 15200 0 0 {name=p3278 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15160 0 0 {name=mo36_63
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15130 2300 15130 {lab=out}
C {devices/lab_pin.sym} 2300 15130 0 0 {name=p3279 sig_type=std_logic lab=out}
N 2260 15160 2260 15160 {lab=g36_63}
C {devices/lab_pin.sym} 2260 15160 1 0 {name=p3280 sig_type=std_logic lab=g36_63}
N 2300 15190 2300 15190 {lab=w36_63}
C {devices/lab_pin.sym} 2300 15190 0 0 {name=p3281 sig_type=std_logic lab=w36_63}
N 2300 15160 2300 15160 {lab=vss}
C {devices/lab_pin.sym} 2300 15160 0 0 {name=p3282 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15240 0 0 {name=md36_63
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15210 2300 15210 {lab=dump}
C {devices/lab_pin.sym} 2300 15210 0 0 {name=p3283 sig_type=std_logic lab=dump}
N 2260 15240 2260 15240 {lab=g36_63n}
C {devices/lab_pin.sym} 2260 15240 1 0 {name=p3284 sig_type=std_logic lab=g36_63n}
N 2300 15270 2300 15270 {lab=w36_63}
C {devices/lab_pin.sym} 2300 15270 0 0 {name=p3285 sig_type=std_logic lab=w36_63}
N 2300 15240 2300 15240 {lab=vss}
C {devices/lab_pin.sym} 2300 15240 0 0 {name=p3286 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 15440 0 0 {name=xa36_64 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 15420 1340 15420 {lab=b64n}
C {devices/lab_pin.sym} 1340 15420 0 0 {name=p3287 sig_type=std_logic lab=b64n}
N 1340 15460 1340 15460 {lab=ref_36}
C {devices/lab_pin.sym} 1340 15460 0 0 {name=p3288 sig_type=std_logic lab=ref_36}
N 1460 15440 1460 15440 {lab=s36_64}
C {devices/lab_pin.sym} 1460 15440 0 0 {name=p3289 sig_type=std_logic lab=s36_64}
C {sg13g2_buf_16.sym} 1600 15440 0 0 {name=xb36_64 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 15440 1560 15440 {lab=s36_64}
C {devices/lab_pin.sym} 1560 15440 0 0 {name=p3290 sig_type=std_logic lab=s36_64}
N 1640 15440 1640 15440 {lab=g36_64}
C {devices/lab_pin.sym} 1640 15440 0 0 {name=p3291 sig_type=std_logic lab=g36_64}
C {sg13g2_inv_16.sym} 1760 15440 0 0 {name=xi36_64 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 15440 1720 15440 {lab=g36_64}
C {devices/lab_pin.sym} 1720 15440 0 0 {name=p3292 sig_type=std_logic lab=g36_64}
N 1800 15440 1800 15440 {lab=g36_64n}
C {devices/lab_pin.sym} 1800 15440 0 0 {name=p3293 sig_type=std_logic lab=g36_64n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 15440 0 0 {name=ms36_64
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 15410 1980 15410 {lab=n36_64}
C {devices/lab_pin.sym} 1980 15410 0 0 {name=p3294 sig_type=std_logic lab=n36_64}
N 1940 15440 1940 15440 {lab=vg36}
C {devices/lab_pin.sym} 1940 15440 1 0 {name=p3295 sig_type=std_logic lab=vg36}
N 1980 15470 1980 15470 {lab=vss}
C {devices/lab_pin.sym} 1980 15470 0 0 {name=p3296 sig_type=std_logic lab=vss}
N 1980 15440 1980 15440 {lab=vss}
C {devices/lab_pin.sym} 1980 15440 0 0 {name=p3297 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 15440 0 0 {name=mc36_64
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 15410 2140 15410 {lab=w36_64}
C {devices/lab_pin.sym} 2140 15410 0 0 {name=p3298 sig_type=std_logic lab=w36_64}
N 2100 15440 2100 15440 {lab=vcas}
C {devices/lab_pin.sym} 2100 15440 1 0 {name=p3299 sig_type=std_logic lab=vcas}
N 2140 15470 2140 15470 {lab=n36_64}
C {devices/lab_pin.sym} 2140 15470 0 0 {name=p3300 sig_type=std_logic lab=n36_64}
N 2140 15440 2140 15440 {lab=vss}
C {devices/lab_pin.sym} 2140 15440 0 0 {name=p3301 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15400 0 0 {name=mo36_64
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15370 2300 15370 {lab=out}
C {devices/lab_pin.sym} 2300 15370 0 0 {name=p3302 sig_type=std_logic lab=out}
N 2260 15400 2260 15400 {lab=g36_64}
C {devices/lab_pin.sym} 2260 15400 1 0 {name=p3303 sig_type=std_logic lab=g36_64}
N 2300 15430 2300 15430 {lab=w36_64}
C {devices/lab_pin.sym} 2300 15430 0 0 {name=p3304 sig_type=std_logic lab=w36_64}
N 2300 15400 2300 15400 {lab=vss}
C {devices/lab_pin.sym} 2300 15400 0 0 {name=p3305 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15480 0 0 {name=md36_64
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15450 2300 15450 {lab=dump}
C {devices/lab_pin.sym} 2300 15450 0 0 {name=p3306 sig_type=std_logic lab=dump}
N 2260 15480 2260 15480 {lab=g36_64n}
C {devices/lab_pin.sym} 2260 15480 1 0 {name=p3307 sig_type=std_logic lab=g36_64n}
N 2300 15510 2300 15510 {lab=w36_64}
C {devices/lab_pin.sym} 2300 15510 0 0 {name=p3308 sig_type=std_logic lab=w36_64}
N 2300 15480 2300 15480 {lab=vss}
C {devices/lab_pin.sym} 2300 15480 0 0 {name=p3309 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 15680 0 0 {name=xa36_65 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 15660 1340 15660 {lab=b65n}
C {devices/lab_pin.sym} 1340 15660 0 0 {name=p3310 sig_type=std_logic lab=b65n}
N 1340 15700 1340 15700 {lab=ref_36}
C {devices/lab_pin.sym} 1340 15700 0 0 {name=p3311 sig_type=std_logic lab=ref_36}
N 1460 15680 1460 15680 {lab=s36_65}
C {devices/lab_pin.sym} 1460 15680 0 0 {name=p3312 sig_type=std_logic lab=s36_65}
C {sg13g2_buf_16.sym} 1600 15680 0 0 {name=xb36_65 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 15680 1560 15680 {lab=s36_65}
C {devices/lab_pin.sym} 1560 15680 0 0 {name=p3313 sig_type=std_logic lab=s36_65}
N 1640 15680 1640 15680 {lab=g36_65}
C {devices/lab_pin.sym} 1640 15680 0 0 {name=p3314 sig_type=std_logic lab=g36_65}
C {sg13g2_inv_16.sym} 1760 15680 0 0 {name=xi36_65 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 15680 1720 15680 {lab=g36_65}
C {devices/lab_pin.sym} 1720 15680 0 0 {name=p3315 sig_type=std_logic lab=g36_65}
N 1800 15680 1800 15680 {lab=g36_65n}
C {devices/lab_pin.sym} 1800 15680 0 0 {name=p3316 sig_type=std_logic lab=g36_65n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 15680 0 0 {name=ms36_65
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 15650 1980 15650 {lab=n36_65}
C {devices/lab_pin.sym} 1980 15650 0 0 {name=p3317 sig_type=std_logic lab=n36_65}
N 1940 15680 1940 15680 {lab=vg36}
C {devices/lab_pin.sym} 1940 15680 1 0 {name=p3318 sig_type=std_logic lab=vg36}
N 1980 15710 1980 15710 {lab=vss}
C {devices/lab_pin.sym} 1980 15710 0 0 {name=p3319 sig_type=std_logic lab=vss}
N 1980 15680 1980 15680 {lab=vss}
C {devices/lab_pin.sym} 1980 15680 0 0 {name=p3320 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 15680 0 0 {name=mc36_65
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 15650 2140 15650 {lab=w36_65}
C {devices/lab_pin.sym} 2140 15650 0 0 {name=p3321 sig_type=std_logic lab=w36_65}
N 2100 15680 2100 15680 {lab=vcas}
C {devices/lab_pin.sym} 2100 15680 1 0 {name=p3322 sig_type=std_logic lab=vcas}
N 2140 15710 2140 15710 {lab=n36_65}
C {devices/lab_pin.sym} 2140 15710 0 0 {name=p3323 sig_type=std_logic lab=n36_65}
N 2140 15680 2140 15680 {lab=vss}
C {devices/lab_pin.sym} 2140 15680 0 0 {name=p3324 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15640 0 0 {name=mo36_65
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15610 2300 15610 {lab=out}
C {devices/lab_pin.sym} 2300 15610 0 0 {name=p3325 sig_type=std_logic lab=out}
N 2260 15640 2260 15640 {lab=g36_65}
C {devices/lab_pin.sym} 2260 15640 1 0 {name=p3326 sig_type=std_logic lab=g36_65}
N 2300 15670 2300 15670 {lab=w36_65}
C {devices/lab_pin.sym} 2300 15670 0 0 {name=p3327 sig_type=std_logic lab=w36_65}
N 2300 15640 2300 15640 {lab=vss}
C {devices/lab_pin.sym} 2300 15640 0 0 {name=p3328 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15720 0 0 {name=md36_65
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15690 2300 15690 {lab=dump}
C {devices/lab_pin.sym} 2300 15690 0 0 {name=p3329 sig_type=std_logic lab=dump}
N 2260 15720 2260 15720 {lab=g36_65n}
C {devices/lab_pin.sym} 2260 15720 1 0 {name=p3330 sig_type=std_logic lab=g36_65n}
N 2300 15750 2300 15750 {lab=w36_65}
C {devices/lab_pin.sym} 2300 15750 0 0 {name=p3331 sig_type=std_logic lab=w36_65}
N 2300 15720 2300 15720 {lab=vss}
C {devices/lab_pin.sym} 2300 15720 0 0 {name=p3332 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 15920 0 0 {name=xa36_66 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 15900 1340 15900 {lab=b66n}
C {devices/lab_pin.sym} 1340 15900 0 0 {name=p3333 sig_type=std_logic lab=b66n}
N 1340 15940 1340 15940 {lab=ref_36}
C {devices/lab_pin.sym} 1340 15940 0 0 {name=p3334 sig_type=std_logic lab=ref_36}
N 1460 15920 1460 15920 {lab=s36_66}
C {devices/lab_pin.sym} 1460 15920 0 0 {name=p3335 sig_type=std_logic lab=s36_66}
C {sg13g2_buf_16.sym} 1600 15920 0 0 {name=xb36_66 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 15920 1560 15920 {lab=s36_66}
C {devices/lab_pin.sym} 1560 15920 0 0 {name=p3336 sig_type=std_logic lab=s36_66}
N 1640 15920 1640 15920 {lab=g36_66}
C {devices/lab_pin.sym} 1640 15920 0 0 {name=p3337 sig_type=std_logic lab=g36_66}
C {sg13g2_inv_16.sym} 1760 15920 0 0 {name=xi36_66 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 15920 1720 15920 {lab=g36_66}
C {devices/lab_pin.sym} 1720 15920 0 0 {name=p3338 sig_type=std_logic lab=g36_66}
N 1800 15920 1800 15920 {lab=g36_66n}
C {devices/lab_pin.sym} 1800 15920 0 0 {name=p3339 sig_type=std_logic lab=g36_66n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 15920 0 0 {name=ms36_66
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 15890 1980 15890 {lab=n36_66}
C {devices/lab_pin.sym} 1980 15890 0 0 {name=p3340 sig_type=std_logic lab=n36_66}
N 1940 15920 1940 15920 {lab=vg36}
C {devices/lab_pin.sym} 1940 15920 1 0 {name=p3341 sig_type=std_logic lab=vg36}
N 1980 15950 1980 15950 {lab=vss}
C {devices/lab_pin.sym} 1980 15950 0 0 {name=p3342 sig_type=std_logic lab=vss}
N 1980 15920 1980 15920 {lab=vss}
C {devices/lab_pin.sym} 1980 15920 0 0 {name=p3343 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 15920 0 0 {name=mc36_66
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 15890 2140 15890 {lab=w36_66}
C {devices/lab_pin.sym} 2140 15890 0 0 {name=p3344 sig_type=std_logic lab=w36_66}
N 2100 15920 2100 15920 {lab=vcas}
C {devices/lab_pin.sym} 2100 15920 1 0 {name=p3345 sig_type=std_logic lab=vcas}
N 2140 15950 2140 15950 {lab=n36_66}
C {devices/lab_pin.sym} 2140 15950 0 0 {name=p3346 sig_type=std_logic lab=n36_66}
N 2140 15920 2140 15920 {lab=vss}
C {devices/lab_pin.sym} 2140 15920 0 0 {name=p3347 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15880 0 0 {name=mo36_66
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15850 2300 15850 {lab=out}
C {devices/lab_pin.sym} 2300 15850 0 0 {name=p3348 sig_type=std_logic lab=out}
N 2260 15880 2260 15880 {lab=g36_66}
C {devices/lab_pin.sym} 2260 15880 1 0 {name=p3349 sig_type=std_logic lab=g36_66}
N 2300 15910 2300 15910 {lab=w36_66}
C {devices/lab_pin.sym} 2300 15910 0 0 {name=p3350 sig_type=std_logic lab=w36_66}
N 2300 15880 2300 15880 {lab=vss}
C {devices/lab_pin.sym} 2300 15880 0 0 {name=p3351 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 15960 0 0 {name=md36_66
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 15930 2300 15930 {lab=dump}
C {devices/lab_pin.sym} 2300 15930 0 0 {name=p3352 sig_type=std_logic lab=dump}
N 2260 15960 2260 15960 {lab=g36_66n}
C {devices/lab_pin.sym} 2260 15960 1 0 {name=p3353 sig_type=std_logic lab=g36_66n}
N 2300 15990 2300 15990 {lab=w36_66}
C {devices/lab_pin.sym} 2300 15990 0 0 {name=p3354 sig_type=std_logic lab=w36_66}
N 2300 15960 2300 15960 {lab=vss}
C {devices/lab_pin.sym} 2300 15960 0 0 {name=p3355 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 16160 0 0 {name=xa36_67 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 16140 1340 16140 {lab=b67n}
C {devices/lab_pin.sym} 1340 16140 0 0 {name=p3356 sig_type=std_logic lab=b67n}
N 1340 16180 1340 16180 {lab=ref_36}
C {devices/lab_pin.sym} 1340 16180 0 0 {name=p3357 sig_type=std_logic lab=ref_36}
N 1460 16160 1460 16160 {lab=s36_67}
C {devices/lab_pin.sym} 1460 16160 0 0 {name=p3358 sig_type=std_logic lab=s36_67}
C {sg13g2_buf_16.sym} 1600 16160 0 0 {name=xb36_67 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 16160 1560 16160 {lab=s36_67}
C {devices/lab_pin.sym} 1560 16160 0 0 {name=p3359 sig_type=std_logic lab=s36_67}
N 1640 16160 1640 16160 {lab=g36_67}
C {devices/lab_pin.sym} 1640 16160 0 0 {name=p3360 sig_type=std_logic lab=g36_67}
C {sg13g2_inv_16.sym} 1760 16160 0 0 {name=xi36_67 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 16160 1720 16160 {lab=g36_67}
C {devices/lab_pin.sym} 1720 16160 0 0 {name=p3361 sig_type=std_logic lab=g36_67}
N 1800 16160 1800 16160 {lab=g36_67n}
C {devices/lab_pin.sym} 1800 16160 0 0 {name=p3362 sig_type=std_logic lab=g36_67n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 16160 0 0 {name=ms36_67
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 16130 1980 16130 {lab=n36_67}
C {devices/lab_pin.sym} 1980 16130 0 0 {name=p3363 sig_type=std_logic lab=n36_67}
N 1940 16160 1940 16160 {lab=vg36}
C {devices/lab_pin.sym} 1940 16160 1 0 {name=p3364 sig_type=std_logic lab=vg36}
N 1980 16190 1980 16190 {lab=vss}
C {devices/lab_pin.sym} 1980 16190 0 0 {name=p3365 sig_type=std_logic lab=vss}
N 1980 16160 1980 16160 {lab=vss}
C {devices/lab_pin.sym} 1980 16160 0 0 {name=p3366 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 16160 0 0 {name=mc36_67
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 16130 2140 16130 {lab=w36_67}
C {devices/lab_pin.sym} 2140 16130 0 0 {name=p3367 sig_type=std_logic lab=w36_67}
N 2100 16160 2100 16160 {lab=vcas}
C {devices/lab_pin.sym} 2100 16160 1 0 {name=p3368 sig_type=std_logic lab=vcas}
N 2140 16190 2140 16190 {lab=n36_67}
C {devices/lab_pin.sym} 2140 16190 0 0 {name=p3369 sig_type=std_logic lab=n36_67}
N 2140 16160 2140 16160 {lab=vss}
C {devices/lab_pin.sym} 2140 16160 0 0 {name=p3370 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16120 0 0 {name=mo36_67
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16090 2300 16090 {lab=out}
C {devices/lab_pin.sym} 2300 16090 0 0 {name=p3371 sig_type=std_logic lab=out}
N 2260 16120 2260 16120 {lab=g36_67}
C {devices/lab_pin.sym} 2260 16120 1 0 {name=p3372 sig_type=std_logic lab=g36_67}
N 2300 16150 2300 16150 {lab=w36_67}
C {devices/lab_pin.sym} 2300 16150 0 0 {name=p3373 sig_type=std_logic lab=w36_67}
N 2300 16120 2300 16120 {lab=vss}
C {devices/lab_pin.sym} 2300 16120 0 0 {name=p3374 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16200 0 0 {name=md36_67
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16170 2300 16170 {lab=dump}
C {devices/lab_pin.sym} 2300 16170 0 0 {name=p3375 sig_type=std_logic lab=dump}
N 2260 16200 2260 16200 {lab=g36_67n}
C {devices/lab_pin.sym} 2260 16200 1 0 {name=p3376 sig_type=std_logic lab=g36_67n}
N 2300 16230 2300 16230 {lab=w36_67}
C {devices/lab_pin.sym} 2300 16230 0 0 {name=p3377 sig_type=std_logic lab=w36_67}
N 2300 16200 2300 16200 {lab=vss}
C {devices/lab_pin.sym} 2300 16200 0 0 {name=p3378 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 16400 0 0 {name=xa36_68 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 16380 1340 16380 {lab=b68n}
C {devices/lab_pin.sym} 1340 16380 0 0 {name=p3379 sig_type=std_logic lab=b68n}
N 1340 16420 1340 16420 {lab=ref_36}
C {devices/lab_pin.sym} 1340 16420 0 0 {name=p3380 sig_type=std_logic lab=ref_36}
N 1460 16400 1460 16400 {lab=s36_68}
C {devices/lab_pin.sym} 1460 16400 0 0 {name=p3381 sig_type=std_logic lab=s36_68}
C {sg13g2_buf_16.sym} 1600 16400 0 0 {name=xb36_68 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 16400 1560 16400 {lab=s36_68}
C {devices/lab_pin.sym} 1560 16400 0 0 {name=p3382 sig_type=std_logic lab=s36_68}
N 1640 16400 1640 16400 {lab=g36_68}
C {devices/lab_pin.sym} 1640 16400 0 0 {name=p3383 sig_type=std_logic lab=g36_68}
C {sg13g2_inv_16.sym} 1760 16400 0 0 {name=xi36_68 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 16400 1720 16400 {lab=g36_68}
C {devices/lab_pin.sym} 1720 16400 0 0 {name=p3384 sig_type=std_logic lab=g36_68}
N 1800 16400 1800 16400 {lab=g36_68n}
C {devices/lab_pin.sym} 1800 16400 0 0 {name=p3385 sig_type=std_logic lab=g36_68n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 16400 0 0 {name=ms36_68
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 16370 1980 16370 {lab=n36_68}
C {devices/lab_pin.sym} 1980 16370 0 0 {name=p3386 sig_type=std_logic lab=n36_68}
N 1940 16400 1940 16400 {lab=vg36}
C {devices/lab_pin.sym} 1940 16400 1 0 {name=p3387 sig_type=std_logic lab=vg36}
N 1980 16430 1980 16430 {lab=vss}
C {devices/lab_pin.sym} 1980 16430 0 0 {name=p3388 sig_type=std_logic lab=vss}
N 1980 16400 1980 16400 {lab=vss}
C {devices/lab_pin.sym} 1980 16400 0 0 {name=p3389 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 16400 0 0 {name=mc36_68
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 16370 2140 16370 {lab=w36_68}
C {devices/lab_pin.sym} 2140 16370 0 0 {name=p3390 sig_type=std_logic lab=w36_68}
N 2100 16400 2100 16400 {lab=vcas}
C {devices/lab_pin.sym} 2100 16400 1 0 {name=p3391 sig_type=std_logic lab=vcas}
N 2140 16430 2140 16430 {lab=n36_68}
C {devices/lab_pin.sym} 2140 16430 0 0 {name=p3392 sig_type=std_logic lab=n36_68}
N 2140 16400 2140 16400 {lab=vss}
C {devices/lab_pin.sym} 2140 16400 0 0 {name=p3393 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16360 0 0 {name=mo36_68
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16330 2300 16330 {lab=out}
C {devices/lab_pin.sym} 2300 16330 0 0 {name=p3394 sig_type=std_logic lab=out}
N 2260 16360 2260 16360 {lab=g36_68}
C {devices/lab_pin.sym} 2260 16360 1 0 {name=p3395 sig_type=std_logic lab=g36_68}
N 2300 16390 2300 16390 {lab=w36_68}
C {devices/lab_pin.sym} 2300 16390 0 0 {name=p3396 sig_type=std_logic lab=w36_68}
N 2300 16360 2300 16360 {lab=vss}
C {devices/lab_pin.sym} 2300 16360 0 0 {name=p3397 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16440 0 0 {name=md36_68
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16410 2300 16410 {lab=dump}
C {devices/lab_pin.sym} 2300 16410 0 0 {name=p3398 sig_type=std_logic lab=dump}
N 2260 16440 2260 16440 {lab=g36_68n}
C {devices/lab_pin.sym} 2260 16440 1 0 {name=p3399 sig_type=std_logic lab=g36_68n}
N 2300 16470 2300 16470 {lab=w36_68}
C {devices/lab_pin.sym} 2300 16470 0 0 {name=p3400 sig_type=std_logic lab=w36_68}
N 2300 16440 2300 16440 {lab=vss}
C {devices/lab_pin.sym} 2300 16440 0 0 {name=p3401 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 16640 0 0 {name=xa36_69 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 16620 1340 16620 {lab=b69n}
C {devices/lab_pin.sym} 1340 16620 0 0 {name=p3402 sig_type=std_logic lab=b69n}
N 1340 16660 1340 16660 {lab=ref_36}
C {devices/lab_pin.sym} 1340 16660 0 0 {name=p3403 sig_type=std_logic lab=ref_36}
N 1460 16640 1460 16640 {lab=s36_69}
C {devices/lab_pin.sym} 1460 16640 0 0 {name=p3404 sig_type=std_logic lab=s36_69}
C {sg13g2_buf_16.sym} 1600 16640 0 0 {name=xb36_69 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 16640 1560 16640 {lab=s36_69}
C {devices/lab_pin.sym} 1560 16640 0 0 {name=p3405 sig_type=std_logic lab=s36_69}
N 1640 16640 1640 16640 {lab=g36_69}
C {devices/lab_pin.sym} 1640 16640 0 0 {name=p3406 sig_type=std_logic lab=g36_69}
C {sg13g2_inv_16.sym} 1760 16640 0 0 {name=xi36_69 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 16640 1720 16640 {lab=g36_69}
C {devices/lab_pin.sym} 1720 16640 0 0 {name=p3407 sig_type=std_logic lab=g36_69}
N 1800 16640 1800 16640 {lab=g36_69n}
C {devices/lab_pin.sym} 1800 16640 0 0 {name=p3408 sig_type=std_logic lab=g36_69n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 16640 0 0 {name=ms36_69
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 16610 1980 16610 {lab=n36_69}
C {devices/lab_pin.sym} 1980 16610 0 0 {name=p3409 sig_type=std_logic lab=n36_69}
N 1940 16640 1940 16640 {lab=vg36}
C {devices/lab_pin.sym} 1940 16640 1 0 {name=p3410 sig_type=std_logic lab=vg36}
N 1980 16670 1980 16670 {lab=vss}
C {devices/lab_pin.sym} 1980 16670 0 0 {name=p3411 sig_type=std_logic lab=vss}
N 1980 16640 1980 16640 {lab=vss}
C {devices/lab_pin.sym} 1980 16640 0 0 {name=p3412 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 16640 0 0 {name=mc36_69
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 16610 2140 16610 {lab=w36_69}
C {devices/lab_pin.sym} 2140 16610 0 0 {name=p3413 sig_type=std_logic lab=w36_69}
N 2100 16640 2100 16640 {lab=vcas}
C {devices/lab_pin.sym} 2100 16640 1 0 {name=p3414 sig_type=std_logic lab=vcas}
N 2140 16670 2140 16670 {lab=n36_69}
C {devices/lab_pin.sym} 2140 16670 0 0 {name=p3415 sig_type=std_logic lab=n36_69}
N 2140 16640 2140 16640 {lab=vss}
C {devices/lab_pin.sym} 2140 16640 0 0 {name=p3416 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16600 0 0 {name=mo36_69
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16570 2300 16570 {lab=out}
C {devices/lab_pin.sym} 2300 16570 0 0 {name=p3417 sig_type=std_logic lab=out}
N 2260 16600 2260 16600 {lab=g36_69}
C {devices/lab_pin.sym} 2260 16600 1 0 {name=p3418 sig_type=std_logic lab=g36_69}
N 2300 16630 2300 16630 {lab=w36_69}
C {devices/lab_pin.sym} 2300 16630 0 0 {name=p3419 sig_type=std_logic lab=w36_69}
N 2300 16600 2300 16600 {lab=vss}
C {devices/lab_pin.sym} 2300 16600 0 0 {name=p3420 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16680 0 0 {name=md36_69
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16650 2300 16650 {lab=dump}
C {devices/lab_pin.sym} 2300 16650 0 0 {name=p3421 sig_type=std_logic lab=dump}
N 2260 16680 2260 16680 {lab=g36_69n}
C {devices/lab_pin.sym} 2260 16680 1 0 {name=p3422 sig_type=std_logic lab=g36_69n}
N 2300 16710 2300 16710 {lab=w36_69}
C {devices/lab_pin.sym} 2300 16710 0 0 {name=p3423 sig_type=std_logic lab=w36_69}
N 2300 16680 2300 16680 {lab=vss}
C {devices/lab_pin.sym} 2300 16680 0 0 {name=p3424 sig_type=std_logic lab=vss}
C {sg13g2_and2_1.sym} 1400 16880 0 0 {name=xa36_70 VDD=vdd VSS=vss prefix=sg13g2_}
N 1340 16860 1340 16860 {lab=b70n}
C {devices/lab_pin.sym} 1340 16860 0 0 {name=p3425 sig_type=std_logic lab=b70n}
N 1340 16900 1340 16900 {lab=ref_36}
C {devices/lab_pin.sym} 1340 16900 0 0 {name=p3426 sig_type=std_logic lab=ref_36}
N 1460 16880 1460 16880 {lab=s36_70}
C {devices/lab_pin.sym} 1460 16880 0 0 {name=p3427 sig_type=std_logic lab=s36_70}
C {sg13g2_buf_16.sym} 1600 16880 0 0 {name=xb36_70 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 16880 1560 16880 {lab=s36_70}
C {devices/lab_pin.sym} 1560 16880 0 0 {name=p3428 sig_type=std_logic lab=s36_70}
N 1640 16880 1640 16880 {lab=g36_70}
C {devices/lab_pin.sym} 1640 16880 0 0 {name=p3429 sig_type=std_logic lab=g36_70}
C {sg13g2_inv_16.sym} 1760 16880 0 0 {name=xi36_70 VDD=vdd VSS=vss prefix=sg13g2_}
N 1720 16880 1720 16880 {lab=g36_70}
C {devices/lab_pin.sym} 1720 16880 0 0 {name=p3430 sig_type=std_logic lab=g36_70}
N 1800 16880 1800 16880 {lab=g36_70n}
C {devices/lab_pin.sym} 1800 16880 0 0 {name=p3431 sig_type=std_logic lab=g36_70n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1960 16880 0 0 {name=ms36_70
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1980 16850 1980 16850 {lab=n36_70}
C {devices/lab_pin.sym} 1980 16850 0 0 {name=p3432 sig_type=std_logic lab=n36_70}
N 1940 16880 1940 16880 {lab=vg36}
C {devices/lab_pin.sym} 1940 16880 1 0 {name=p3433 sig_type=std_logic lab=vg36}
N 1980 16910 1980 16910 {lab=vss}
C {devices/lab_pin.sym} 1980 16910 0 0 {name=p3434 sig_type=std_logic lab=vss}
N 1980 16880 1980 16880 {lab=vss}
C {devices/lab_pin.sym} 1980 16880 0 0 {name=p3435 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2120 16880 0 0 {name=mc36_70
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2140 16850 2140 16850 {lab=w36_70}
C {devices/lab_pin.sym} 2140 16850 0 0 {name=p3436 sig_type=std_logic lab=w36_70}
N 2100 16880 2100 16880 {lab=vcas}
C {devices/lab_pin.sym} 2100 16880 1 0 {name=p3437 sig_type=std_logic lab=vcas}
N 2140 16910 2140 16910 {lab=n36_70}
C {devices/lab_pin.sym} 2140 16910 0 0 {name=p3438 sig_type=std_logic lab=n36_70}
N 2140 16880 2140 16880 {lab=vss}
C {devices/lab_pin.sym} 2140 16880 0 0 {name=p3439 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16840 0 0 {name=mo36_70
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16810 2300 16810 {lab=out}
C {devices/lab_pin.sym} 2300 16810 0 0 {name=p3440 sig_type=std_logic lab=out}
N 2260 16840 2260 16840 {lab=g36_70}
C {devices/lab_pin.sym} 2260 16840 1 0 {name=p3441 sig_type=std_logic lab=g36_70}
N 2300 16870 2300 16870 {lab=w36_70}
C {devices/lab_pin.sym} 2300 16870 0 0 {name=p3442 sig_type=std_logic lab=w36_70}
N 2300 16840 2300 16840 {lab=vss}
C {devices/lab_pin.sym} 2300 16840 0 0 {name=p3443 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 2280 16920 0 0 {name=md36_70
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 2300 16890 2300 16890 {lab=dump}
C {devices/lab_pin.sym} 2300 16890 0 0 {name=p3444 sig_type=std_logic lab=dump}
N 2260 16920 2260 16920 {lab=g36_70n}
C {devices/lab_pin.sym} 2260 16920 1 0 {name=p3445 sig_type=std_logic lab=g36_70n}
N 2300 16950 2300 16950 {lab=w36_70}
C {devices/lab_pin.sym} 2300 16950 0 0 {name=p3446 sig_type=std_logic lab=w36_70}
N 2300 16920 2300 16920 {lab=vss}
C {devices/lab_pin.sym} 2300 16920 0 0 {name=p3447 sig_type=std_logic lab=vss}
