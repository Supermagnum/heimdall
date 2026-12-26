v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.4"}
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
C {sg13g2_inv_8.sym} 0 -280 0 0 {name=xclki VDD=vdd VSS=vss prefix=sg13g2_}
N -40 -280 -40 -280 {lab=clk}
C {devices/lab_pin.sym} -40 -280 0 0 {name=p21 sig_type=std_logic lab=clk}
N 40 -280 40 -280 {lab=clk_b}
C {devices/lab_pin.sym} 40 -280 0 0 {name=p22 sig_type=std_logic lab=clk_b}
C {sg13g2_buf_16.sym} 160 -280 0 0 {name=xclkr VDD=vdd VSS=vss prefix=sg13g2_}
N 120 -280 120 -280 {lab=clk_b}
C {devices/lab_pin.sym} 120 -280 0 0 {name=p23 sig_type=std_logic lab=clk_b}
N 200 -280 200 -280 {lab=clk_r}
C {devices/lab_pin.sym} 200 -280 0 0 {name=p24 sig_type=std_logic lab=clk_r}
C {sg13g2_buf_8.sym} 400 -280 0 0 {name=xclkg0 VDD=vdd VSS=vss prefix=sg13g2_}
N 360 -280 360 -280 {lab=clk_r}
C {devices/lab_pin.sym} 360 -280 0 0 {name=p25 sig_type=std_logic lab=clk_r}
N 440 -280 440 -280 {lab=clk_g0}
C {devices/lab_pin.sym} 440 -280 0 0 {name=p26 sig_type=std_logic lab=clk_g0}
C {sg13g2_buf_8.sym} 800 -280 0 0 {name=xclkg1 VDD=vdd VSS=vss prefix=sg13g2_}
N 760 -280 760 -280 {lab=clk_r}
C {devices/lab_pin.sym} 760 -280 0 0 {name=p27 sig_type=std_logic lab=clk_r}
N 840 -280 840 -280 {lab=clk_g1}
C {devices/lab_pin.sym} 840 -280 0 0 {name=p28 sig_type=std_logic lab=clk_g1}
C {sg13g2_buf_8.sym} 1200 -280 0 0 {name=xclkg2 VDD=vdd VSS=vss prefix=sg13g2_}
N 1160 -280 1160 -280 {lab=clk_r}
C {devices/lab_pin.sym} 1160 -280 0 0 {name=p29 sig_type=std_logic lab=clk_r}
N 1240 -280 1240 -280 {lab=clk_g2}
C {devices/lab_pin.sym} 1240 -280 0 0 {name=p30 sig_type=std_logic lab=clk_g2}
C {sg13g2_buf_8.sym} 1600 -280 0 0 {name=xclkg3 VDD=vdd VSS=vss prefix=sg13g2_}
N 1560 -280 1560 -280 {lab=clk_r}
C {devices/lab_pin.sym} 1560 -280 0 0 {name=p31 sig_type=std_logic lab=clk_r}
N 1640 -280 1640 -280 {lab=clk_g3}
C {devices/lab_pin.sym} 1640 -280 0 0 {name=p32 sig_type=std_logic lab=clk_g3}
C {sg13g2_inv_1.sym} 320 -200 0 0 {name=xref VDD=vdd VSS=vss prefix=sg13g2_}
N 280 -200 280 -200 {lab=ref_36}
C {devices/lab_pin.sym} 280 -200 0 0 {name=p33 sig_type=std_logic lab=ref_36}
N 360 -200 360 -200 {lab=ref_32}
C {devices/lab_pin.sym} 360 -200 0 0 {name=p34 sig_type=std_logic lab=ref_32}
C {sg13g2_dfrbp_1.sym} 400 -200 0 0 {name=xf0 VDD=vdd VSS=vss prefix=sg13g2_}
N 310 -220 310 -220 {lab=clk_g0}
C {devices/lab_pin.sym} 310 -220 0 0 {name=p35 sig_type=std_logic lab=clk_g0}
N 310 -200 310 -200 {lab=din}
C {devices/lab_pin.sym} 310 -200 0 0 {name=p36 sig_type=std_logic lab=din}
N 310 -180 310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 310 -180 0 0 {name=p37 sig_type=std_logic lab=reset_b}
N 490 -220 490 -220 {lab=b0}
C {devices/lab_pin.sym} 490 -220 0 0 {name=p38 sig_type=std_logic lab=b0}
N 490 -200 490 -200 {lab=b0n}
C {devices/lab_pin.sym} 490 -200 0 0 {name=p39 sig_type=std_logic lab=b0n}
C {sg13g2_dfrbp_1.sym} 600 -200 0 0 {name=xf1 VDD=vdd VSS=vss prefix=sg13g2_}
N 510 -220 510 -220 {lab=clk_g0}
C {devices/lab_pin.sym} 510 -220 0 0 {name=p40 sig_type=std_logic lab=clk_g0}
N 510 -200 510 -200 {lab=b0}
C {devices/lab_pin.sym} 510 -200 0 0 {name=p41 sig_type=std_logic lab=b0}
N 510 -180 510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 510 -180 0 0 {name=p42 sig_type=std_logic lab=reset_b}
N 690 -220 690 -220 {lab=b1}
C {devices/lab_pin.sym} 690 -220 0 0 {name=p43 sig_type=std_logic lab=b1}
N 690 -200 690 -200 {lab=b1n}
C {devices/lab_pin.sym} 690 -200 0 0 {name=p44 sig_type=std_logic lab=b1n}
C {sg13g2_dfrbp_1.sym} 800 -200 0 0 {name=xf2 VDD=vdd VSS=vss prefix=sg13g2_}
N 710 -220 710 -220 {lab=clk_g0}
C {devices/lab_pin.sym} 710 -220 0 0 {name=p45 sig_type=std_logic lab=clk_g0}
N 710 -200 710 -200 {lab=b1}
C {devices/lab_pin.sym} 710 -200 0 0 {name=p46 sig_type=std_logic lab=b1}
N 710 -180 710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 710 -180 0 0 {name=p47 sig_type=std_logic lab=reset_b}
N 890 -220 890 -220 {lab=b2}
C {devices/lab_pin.sym} 890 -220 0 0 {name=p48 sig_type=std_logic lab=b2}
N 890 -200 890 -200 {lab=b2n}
C {devices/lab_pin.sym} 890 -200 0 0 {name=p49 sig_type=std_logic lab=b2n}
C {sg13g2_dfrbp_1.sym} 1000 -200 0 0 {name=xf3 VDD=vdd VSS=vss prefix=sg13g2_}
N 910 -220 910 -220 {lab=clk_g0}
C {devices/lab_pin.sym} 910 -220 0 0 {name=p50 sig_type=std_logic lab=clk_g0}
N 910 -200 910 -200 {lab=b2}
C {devices/lab_pin.sym} 910 -200 0 0 {name=p51 sig_type=std_logic lab=b2}
N 910 -180 910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 910 -180 0 0 {name=p52 sig_type=std_logic lab=reset_b}
N 1090 -220 1090 -220 {lab=b3}
C {devices/lab_pin.sym} 1090 -220 0 0 {name=p53 sig_type=std_logic lab=b3}
N 1090 -200 1090 -200 {lab=b3n}
C {devices/lab_pin.sym} 1090 -200 0 0 {name=p54 sig_type=std_logic lab=b3n}
C {sg13g2_dfrbp_1.sym} 1200 -200 0 0 {name=xf4 VDD=vdd VSS=vss prefix=sg13g2_}
N 1110 -220 1110 -220 {lab=clk_g0}
C {devices/lab_pin.sym} 1110 -220 0 0 {name=p55 sig_type=std_logic lab=clk_g0}
N 1110 -200 1110 -200 {lab=b3}
C {devices/lab_pin.sym} 1110 -200 0 0 {name=p56 sig_type=std_logic lab=b3}
N 1110 -180 1110 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1110 -180 0 0 {name=p57 sig_type=std_logic lab=reset_b}
N 1290 -220 1290 -220 {lab=b4}
C {devices/lab_pin.sym} 1290 -220 0 0 {name=p58 sig_type=std_logic lab=b4}
N 1290 -200 1290 -200 {lab=b4n}
C {devices/lab_pin.sym} 1290 -200 0 0 {name=p59 sig_type=std_logic lab=b4n}
C {sg13g2_dfrbp_1.sym} 1400 -200 0 0 {name=xf5 VDD=vdd VSS=vss prefix=sg13g2_}
N 1310 -220 1310 -220 {lab=clk_g1}
C {devices/lab_pin.sym} 1310 -220 0 0 {name=p60 sig_type=std_logic lab=clk_g1}
N 1310 -200 1310 -200 {lab=b4}
C {devices/lab_pin.sym} 1310 -200 0 0 {name=p61 sig_type=std_logic lab=b4}
N 1310 -180 1310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1310 -180 0 0 {name=p62 sig_type=std_logic lab=reset_b}
N 1490 -220 1490 -220 {lab=b5}
C {devices/lab_pin.sym} 1490 -220 0 0 {name=p63 sig_type=std_logic lab=b5}
N 1490 -200 1490 -200 {lab=b5n}
C {devices/lab_pin.sym} 1490 -200 0 0 {name=p64 sig_type=std_logic lab=b5n}
C {sg13g2_dfrbp_1.sym} 1600 -200 0 0 {name=xf6 VDD=vdd VSS=vss prefix=sg13g2_}
N 1510 -220 1510 -220 {lab=clk_g1}
C {devices/lab_pin.sym} 1510 -220 0 0 {name=p65 sig_type=std_logic lab=clk_g1}
N 1510 -200 1510 -200 {lab=b5}
C {devices/lab_pin.sym} 1510 -200 0 0 {name=p66 sig_type=std_logic lab=b5}
N 1510 -180 1510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1510 -180 0 0 {name=p67 sig_type=std_logic lab=reset_b}
N 1690 -220 1690 -220 {lab=b6}
C {devices/lab_pin.sym} 1690 -220 0 0 {name=p68 sig_type=std_logic lab=b6}
N 1690 -200 1690 -200 {lab=b6n}
C {devices/lab_pin.sym} 1690 -200 0 0 {name=p69 sig_type=std_logic lab=b6n}
C {sg13g2_dfrbp_1.sym} 1800 -200 0 0 {name=xf7 VDD=vdd VSS=vss prefix=sg13g2_}
N 1710 -220 1710 -220 {lab=clk_g1}
C {devices/lab_pin.sym} 1710 -220 0 0 {name=p70 sig_type=std_logic lab=clk_g1}
N 1710 -200 1710 -200 {lab=b6}
C {devices/lab_pin.sym} 1710 -200 0 0 {name=p71 sig_type=std_logic lab=b6}
N 1710 -180 1710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1710 -180 0 0 {name=p72 sig_type=std_logic lab=reset_b}
N 1890 -220 1890 -220 {lab=b7}
C {devices/lab_pin.sym} 1890 -220 0 0 {name=p73 sig_type=std_logic lab=b7}
N 1890 -200 1890 -200 {lab=b7n}
C {devices/lab_pin.sym} 1890 -200 0 0 {name=p74 sig_type=std_logic lab=b7n}
C {sg13g2_dfrbp_1.sym} 2000 -200 0 0 {name=xf8 VDD=vdd VSS=vss prefix=sg13g2_}
N 1910 -220 1910 -220 {lab=clk_g1}
C {devices/lab_pin.sym} 1910 -220 0 0 {name=p75 sig_type=std_logic lab=clk_g1}
N 1910 -200 1910 -200 {lab=b7}
C {devices/lab_pin.sym} 1910 -200 0 0 {name=p76 sig_type=std_logic lab=b7}
N 1910 -180 1910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 1910 -180 0 0 {name=p77 sig_type=std_logic lab=reset_b}
N 2090 -220 2090 -220 {lab=b8}
C {devices/lab_pin.sym} 2090 -220 0 0 {name=p78 sig_type=std_logic lab=b8}
N 2090 -200 2090 -200 {lab=b8n}
C {devices/lab_pin.sym} 2090 -200 0 0 {name=p79 sig_type=std_logic lab=b8n}
C {sg13g2_dfrbp_1.sym} 2200 -200 0 0 {name=xf9 VDD=vdd VSS=vss prefix=sg13g2_}
N 2110 -220 2110 -220 {lab=clk_g1}
C {devices/lab_pin.sym} 2110 -220 0 0 {name=p80 sig_type=std_logic lab=clk_g1}
N 2110 -200 2110 -200 {lab=b8}
C {devices/lab_pin.sym} 2110 -200 0 0 {name=p81 sig_type=std_logic lab=b8}
N 2110 -180 2110 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2110 -180 0 0 {name=p82 sig_type=std_logic lab=reset_b}
N 2290 -220 2290 -220 {lab=b9}
C {devices/lab_pin.sym} 2290 -220 0 0 {name=p83 sig_type=std_logic lab=b9}
N 2290 -200 2290 -200 {lab=b9n}
C {devices/lab_pin.sym} 2290 -200 0 0 {name=p84 sig_type=std_logic lab=b9n}
C {sg13g2_dfrbp_1.sym} 2400 -200 0 0 {name=xf10 VDD=vdd VSS=vss prefix=sg13g2_}
N 2310 -220 2310 -220 {lab=clk_g2}
C {devices/lab_pin.sym} 2310 -220 0 0 {name=p85 sig_type=std_logic lab=clk_g2}
N 2310 -200 2310 -200 {lab=b9}
C {devices/lab_pin.sym} 2310 -200 0 0 {name=p86 sig_type=std_logic lab=b9}
N 2310 -180 2310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2310 -180 0 0 {name=p87 sig_type=std_logic lab=reset_b}
N 2490 -220 2490 -220 {lab=b10}
C {devices/lab_pin.sym} 2490 -220 0 0 {name=p88 sig_type=std_logic lab=b10}
N 2490 -200 2490 -200 {lab=b10n}
C {devices/lab_pin.sym} 2490 -200 0 0 {name=p89 sig_type=std_logic lab=b10n}
C {sg13g2_dfrbp_1.sym} 2600 -200 0 0 {name=xf11 VDD=vdd VSS=vss prefix=sg13g2_}
N 2510 -220 2510 -220 {lab=clk_g2}
C {devices/lab_pin.sym} 2510 -220 0 0 {name=p90 sig_type=std_logic lab=clk_g2}
N 2510 -200 2510 -200 {lab=b10}
C {devices/lab_pin.sym} 2510 -200 0 0 {name=p91 sig_type=std_logic lab=b10}
N 2510 -180 2510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2510 -180 0 0 {name=p92 sig_type=std_logic lab=reset_b}
N 2690 -220 2690 -220 {lab=b11}
C {devices/lab_pin.sym} 2690 -220 0 0 {name=p93 sig_type=std_logic lab=b11}
N 2690 -200 2690 -200 {lab=b11n}
C {devices/lab_pin.sym} 2690 -200 0 0 {name=p94 sig_type=std_logic lab=b11n}
C {sg13g2_dfrbp_1.sym} 2800 -200 0 0 {name=xf12 VDD=vdd VSS=vss prefix=sg13g2_}
N 2710 -220 2710 -220 {lab=clk_g2}
C {devices/lab_pin.sym} 2710 -220 0 0 {name=p95 sig_type=std_logic lab=clk_g2}
N 2710 -200 2710 -200 {lab=b11}
C {devices/lab_pin.sym} 2710 -200 0 0 {name=p96 sig_type=std_logic lab=b11}
N 2710 -180 2710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2710 -180 0 0 {name=p97 sig_type=std_logic lab=reset_b}
N 2890 -220 2890 -220 {lab=b12}
C {devices/lab_pin.sym} 2890 -220 0 0 {name=p98 sig_type=std_logic lab=b12}
N 2890 -200 2890 -200 {lab=b12n}
C {devices/lab_pin.sym} 2890 -200 0 0 {name=p99 sig_type=std_logic lab=b12n}
C {sg13g2_dfrbp_1.sym} 3000 -200 0 0 {name=xf13 VDD=vdd VSS=vss prefix=sg13g2_}
N 2910 -220 2910 -220 {lab=clk_g2}
C {devices/lab_pin.sym} 2910 -220 0 0 {name=p100 sig_type=std_logic lab=clk_g2}
N 2910 -200 2910 -200 {lab=b12}
C {devices/lab_pin.sym} 2910 -200 0 0 {name=p101 sig_type=std_logic lab=b12}
N 2910 -180 2910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 2910 -180 0 0 {name=p102 sig_type=std_logic lab=reset_b}
N 3090 -220 3090 -220 {lab=b13}
C {devices/lab_pin.sym} 3090 -220 0 0 {name=p103 sig_type=std_logic lab=b13}
N 3090 -200 3090 -200 {lab=b13n}
C {devices/lab_pin.sym} 3090 -200 0 0 {name=p104 sig_type=std_logic lab=b13n}
C {sg13g2_dfrbp_1.sym} 3200 -200 0 0 {name=xf14 VDD=vdd VSS=vss prefix=sg13g2_}
N 3110 -220 3110 -220 {lab=clk_g2}
C {devices/lab_pin.sym} 3110 -220 0 0 {name=p105 sig_type=std_logic lab=clk_g2}
N 3110 -200 3110 -200 {lab=b13}
C {devices/lab_pin.sym} 3110 -200 0 0 {name=p106 sig_type=std_logic lab=b13}
N 3110 -180 3110 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3110 -180 0 0 {name=p107 sig_type=std_logic lab=reset_b}
N 3290 -220 3290 -220 {lab=b14}
C {devices/lab_pin.sym} 3290 -220 0 0 {name=p108 sig_type=std_logic lab=b14}
N 3290 -200 3290 -200 {lab=b14n}
C {devices/lab_pin.sym} 3290 -200 0 0 {name=p109 sig_type=std_logic lab=b14n}
C {sg13g2_dfrbp_1.sym} 3400 -200 0 0 {name=xf15 VDD=vdd VSS=vss prefix=sg13g2_}
N 3310 -220 3310 -220 {lab=clk_g3}
C {devices/lab_pin.sym} 3310 -220 0 0 {name=p110 sig_type=std_logic lab=clk_g3}
N 3310 -200 3310 -200 {lab=b14}
C {devices/lab_pin.sym} 3310 -200 0 0 {name=p111 sig_type=std_logic lab=b14}
N 3310 -180 3310 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3310 -180 0 0 {name=p112 sig_type=std_logic lab=reset_b}
N 3490 -220 3490 -220 {lab=b15}
C {devices/lab_pin.sym} 3490 -220 0 0 {name=p113 sig_type=std_logic lab=b15}
N 3490 -200 3490 -200 {lab=b15n}
C {devices/lab_pin.sym} 3490 -200 0 0 {name=p114 sig_type=std_logic lab=b15n}
C {sg13g2_dfrbp_1.sym} 3600 -200 0 0 {name=xf16 VDD=vdd VSS=vss prefix=sg13g2_}
N 3510 -220 3510 -220 {lab=clk_g3}
C {devices/lab_pin.sym} 3510 -220 0 0 {name=p115 sig_type=std_logic lab=clk_g3}
N 3510 -200 3510 -200 {lab=b15}
C {devices/lab_pin.sym} 3510 -200 0 0 {name=p116 sig_type=std_logic lab=b15}
N 3510 -180 3510 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3510 -180 0 0 {name=p117 sig_type=std_logic lab=reset_b}
N 3690 -220 3690 -220 {lab=b16}
C {devices/lab_pin.sym} 3690 -220 0 0 {name=p118 sig_type=std_logic lab=b16}
N 3690 -200 3690 -200 {lab=b16n}
C {devices/lab_pin.sym} 3690 -200 0 0 {name=p119 sig_type=std_logic lab=b16n}
C {sg13g2_dfrbp_1.sym} 3800 -200 0 0 {name=xf17 VDD=vdd VSS=vss prefix=sg13g2_}
N 3710 -220 3710 -220 {lab=clk_g3}
C {devices/lab_pin.sym} 3710 -220 0 0 {name=p120 sig_type=std_logic lab=clk_g3}
N 3710 -200 3710 -200 {lab=b16}
C {devices/lab_pin.sym} 3710 -200 0 0 {name=p121 sig_type=std_logic lab=b16}
N 3710 -180 3710 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3710 -180 0 0 {name=p122 sig_type=std_logic lab=reset_b}
N 3890 -220 3890 -220 {lab=b17}
C {devices/lab_pin.sym} 3890 -220 0 0 {name=p123 sig_type=std_logic lab=b17}
N 3890 -200 3890 -200 {lab=b17n}
C {devices/lab_pin.sym} 3890 -200 0 0 {name=p124 sig_type=std_logic lab=b17n}
C {sg13g2_dfrbp_1.sym} 4000 -200 0 0 {name=xf18 VDD=vdd VSS=vss prefix=sg13g2_}
N 3910 -220 3910 -220 {lab=clk_g3}
C {devices/lab_pin.sym} 3910 -220 0 0 {name=p125 sig_type=std_logic lab=clk_g3}
N 3910 -200 3910 -200 {lab=b17}
C {devices/lab_pin.sym} 3910 -200 0 0 {name=p126 sig_type=std_logic lab=b17}
N 3910 -180 3910 -180 {lab=reset_b}
C {devices/lab_pin.sym} 3910 -180 0 0 {name=p127 sig_type=std_logic lab=reset_b}
N 4090 -220 4090 -220 {lab=b18}
C {devices/lab_pin.sym} 4090 -220 0 0 {name=p128 sig_type=std_logic lab=b18}
N 4090 -200 4090 -200 {lab=b18n}
C {devices/lab_pin.sym} 4090 -200 0 0 {name=p129 sig_type=std_logic lab=b18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 120 0 0 {name=msc0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 90 220 90 {lab=nc0}
C {devices/lab_pin.sym} 220 90 0 0 {name=p130 sig_type=std_logic lab=nc0}
N 180 120 180 120 {lab=vg}
C {devices/lab_pin.sym} 180 120 1 0 {name=p131 sig_type=std_logic lab=vg}
N 220 150 220 150 {lab=vss}
C {devices/lab_pin.sym} 220 150 0 0 {name=p132 sig_type=std_logic lab=vss}
N 220 120 220 120 {lab=vss}
C {devices/lab_pin.sym} 220 120 0 0 {name=p133 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 120 0 0 {name=mcc0
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 90 380 90 {lab=wc0}
C {devices/lab_pin.sym} 380 90 0 0 {name=p134 sig_type=std_logic lab=wc0}
N 340 120 340 120 {lab=vcas}
C {devices/lab_pin.sym} 340 120 1 0 {name=p135 sig_type=std_logic lab=vcas}
N 380 150 380 150 {lab=nc0}
C {devices/lab_pin.sym} 380 150 0 0 {name=p136 sig_type=std_logic lab=nc0}
N 380 120 380 120 {lab=vss}
C {devices/lab_pin.sym} 380 120 0 0 {name=p137 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 80 0 0 {name=moc0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 50 540 50 {lab=out}
C {devices/lab_pin.sym} 540 50 0 0 {name=p138 sig_type=std_logic lab=out}
N 500 80 500 80 {lab=gc0}
C {devices/lab_pin.sym} 500 80 1 0 {name=p139 sig_type=std_logic lab=gc0}
N 540 110 540 110 {lab=wc0}
C {devices/lab_pin.sym} 540 110 0 0 {name=p140 sig_type=std_logic lab=wc0}
N 540 80 540 80 {lab=vss}
C {devices/lab_pin.sym} 540 80 0 0 {name=p141 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 160 0 0 {name=mdc0
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 130 540 130 {lab=dump}
C {devices/lab_pin.sym} 540 130 0 0 {name=p142 sig_type=std_logic lab=dump}
N 500 160 500 160 {lab=gc0n}
C {devices/lab_pin.sym} 500 160 1 0 {name=p143 sig_type=std_logic lab=gc0n}
N 540 190 540 190 {lab=wc0}
C {devices/lab_pin.sym} 540 190 0 0 {name=p144 sig_type=std_logic lab=wc0}
N 540 160 540 160 {lab=vss}
C {devices/lab_pin.sym} 540 160 0 0 {name=p145 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 120 0 0 {name=xbc0 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 120 -120 120 {lab=b0}
C {devices/lab_pin.sym} -120 120 0 0 {name=p146 sig_type=std_logic lab=b0}
N -40 120 -40 120 {lab=gc0}
C {devices/lab_pin.sym} -40 120 0 0 {name=p147 sig_type=std_logic lab=gc0}
C {sg13g2_inv_4.sym} 60 120 0 0 {name=xic0 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 120 20 120 {lab=gc0}
C {devices/lab_pin.sym} 20 120 0 0 {name=p148 sig_type=std_logic lab=gc0}
N 100 120 100 120 {lab=gc0n}
C {devices/lab_pin.sym} 100 120 0 0 {name=p149 sig_type=std_logic lab=gc0n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 340 0 0 {name=msc1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 310 220 310 {lab=nc1}
C {devices/lab_pin.sym} 220 310 0 0 {name=p150 sig_type=std_logic lab=nc1}
N 180 340 180 340 {lab=vg}
C {devices/lab_pin.sym} 180 340 1 0 {name=p151 sig_type=std_logic lab=vg}
N 220 370 220 370 {lab=vss}
C {devices/lab_pin.sym} 220 370 0 0 {name=p152 sig_type=std_logic lab=vss}
N 220 340 220 340 {lab=vss}
C {devices/lab_pin.sym} 220 340 0 0 {name=p153 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 340 0 0 {name=mcc1
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 310 380 310 {lab=wc1}
C {devices/lab_pin.sym} 380 310 0 0 {name=p154 sig_type=std_logic lab=wc1}
N 340 340 340 340 {lab=vcas}
C {devices/lab_pin.sym} 340 340 1 0 {name=p155 sig_type=std_logic lab=vcas}
N 380 370 380 370 {lab=nc1}
C {devices/lab_pin.sym} 380 370 0 0 {name=p156 sig_type=std_logic lab=nc1}
N 380 340 380 340 {lab=vss}
C {devices/lab_pin.sym} 380 340 0 0 {name=p157 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 300 0 0 {name=moc1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 270 540 270 {lab=out}
C {devices/lab_pin.sym} 540 270 0 0 {name=p158 sig_type=std_logic lab=out}
N 500 300 500 300 {lab=gc1}
C {devices/lab_pin.sym} 500 300 1 0 {name=p159 sig_type=std_logic lab=gc1}
N 540 330 540 330 {lab=wc1}
C {devices/lab_pin.sym} 540 330 0 0 {name=p160 sig_type=std_logic lab=wc1}
N 540 300 540 300 {lab=vss}
C {devices/lab_pin.sym} 540 300 0 0 {name=p161 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 380 0 0 {name=mdc1
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 350 540 350 {lab=dump}
C {devices/lab_pin.sym} 540 350 0 0 {name=p162 sig_type=std_logic lab=dump}
N 500 380 500 380 {lab=gc1n}
C {devices/lab_pin.sym} 500 380 1 0 {name=p163 sig_type=std_logic lab=gc1n}
N 540 410 540 410 {lab=wc1}
C {devices/lab_pin.sym} 540 410 0 0 {name=p164 sig_type=std_logic lab=wc1}
N 540 380 540 380 {lab=vss}
C {devices/lab_pin.sym} 540 380 0 0 {name=p165 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 340 0 0 {name=xbc1 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 340 -120 340 {lab=b1}
C {devices/lab_pin.sym} -120 340 0 0 {name=p166 sig_type=std_logic lab=b1}
N -40 340 -40 340 {lab=gc1}
C {devices/lab_pin.sym} -40 340 0 0 {name=p167 sig_type=std_logic lab=gc1}
C {sg13g2_inv_4.sym} 60 340 0 0 {name=xic1 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 340 20 340 {lab=gc1}
C {devices/lab_pin.sym} 20 340 0 0 {name=p168 sig_type=std_logic lab=gc1}
N 100 340 100 340 {lab=gc1n}
C {devices/lab_pin.sym} 100 340 0 0 {name=p169 sig_type=std_logic lab=gc1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 560 0 0 {name=msc2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 530 220 530 {lab=nc2}
C {devices/lab_pin.sym} 220 530 0 0 {name=p170 sig_type=std_logic lab=nc2}
N 180 560 180 560 {lab=vg}
C {devices/lab_pin.sym} 180 560 1 0 {name=p171 sig_type=std_logic lab=vg}
N 220 590 220 590 {lab=vss}
C {devices/lab_pin.sym} 220 590 0 0 {name=p172 sig_type=std_logic lab=vss}
N 220 560 220 560 {lab=vss}
C {devices/lab_pin.sym} 220 560 0 0 {name=p173 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 560 0 0 {name=mcc2
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 530 380 530 {lab=wc2}
C {devices/lab_pin.sym} 380 530 0 0 {name=p174 sig_type=std_logic lab=wc2}
N 340 560 340 560 {lab=vcas}
C {devices/lab_pin.sym} 340 560 1 0 {name=p175 sig_type=std_logic lab=vcas}
N 380 590 380 590 {lab=nc2}
C {devices/lab_pin.sym} 380 590 0 0 {name=p176 sig_type=std_logic lab=nc2}
N 380 560 380 560 {lab=vss}
C {devices/lab_pin.sym} 380 560 0 0 {name=p177 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 520 0 0 {name=moc2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 490 540 490 {lab=out}
C {devices/lab_pin.sym} 540 490 0 0 {name=p178 sig_type=std_logic lab=out}
N 500 520 500 520 {lab=gc2}
C {devices/lab_pin.sym} 500 520 1 0 {name=p179 sig_type=std_logic lab=gc2}
N 540 550 540 550 {lab=wc2}
C {devices/lab_pin.sym} 540 550 0 0 {name=p180 sig_type=std_logic lab=wc2}
N 540 520 540 520 {lab=vss}
C {devices/lab_pin.sym} 540 520 0 0 {name=p181 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 600 0 0 {name=mdc2
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 570 540 570 {lab=dump}
C {devices/lab_pin.sym} 540 570 0 0 {name=p182 sig_type=std_logic lab=dump}
N 500 600 500 600 {lab=gc2n}
C {devices/lab_pin.sym} 500 600 1 0 {name=p183 sig_type=std_logic lab=gc2n}
N 540 630 540 630 {lab=wc2}
C {devices/lab_pin.sym} 540 630 0 0 {name=p184 sig_type=std_logic lab=wc2}
N 540 600 540 600 {lab=vss}
C {devices/lab_pin.sym} 540 600 0 0 {name=p185 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 560 0 0 {name=xbc2 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 560 -120 560 {lab=b2}
C {devices/lab_pin.sym} -120 560 0 0 {name=p186 sig_type=std_logic lab=b2}
N -40 560 -40 560 {lab=gc2}
C {devices/lab_pin.sym} -40 560 0 0 {name=p187 sig_type=std_logic lab=gc2}
C {sg13g2_inv_4.sym} 60 560 0 0 {name=xic2 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 560 20 560 {lab=gc2}
C {devices/lab_pin.sym} 20 560 0 0 {name=p188 sig_type=std_logic lab=gc2}
N 100 560 100 560 {lab=gc2n}
C {devices/lab_pin.sym} 100 560 0 0 {name=p189 sig_type=std_logic lab=gc2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 780 0 0 {name=msc3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 750 220 750 {lab=nc3}
C {devices/lab_pin.sym} 220 750 0 0 {name=p190 sig_type=std_logic lab=nc3}
N 180 780 180 780 {lab=vg}
C {devices/lab_pin.sym} 180 780 1 0 {name=p191 sig_type=std_logic lab=vg}
N 220 810 220 810 {lab=vss}
C {devices/lab_pin.sym} 220 810 0 0 {name=p192 sig_type=std_logic lab=vss}
N 220 780 220 780 {lab=vss}
C {devices/lab_pin.sym} 220 780 0 0 {name=p193 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 780 0 0 {name=mcc3
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 750 380 750 {lab=wc3}
C {devices/lab_pin.sym} 380 750 0 0 {name=p194 sig_type=std_logic lab=wc3}
N 340 780 340 780 {lab=vcas}
C {devices/lab_pin.sym} 340 780 1 0 {name=p195 sig_type=std_logic lab=vcas}
N 380 810 380 810 {lab=nc3}
C {devices/lab_pin.sym} 380 810 0 0 {name=p196 sig_type=std_logic lab=nc3}
N 380 780 380 780 {lab=vss}
C {devices/lab_pin.sym} 380 780 0 0 {name=p197 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 740 0 0 {name=moc3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 710 540 710 {lab=out}
C {devices/lab_pin.sym} 540 710 0 0 {name=p198 sig_type=std_logic lab=out}
N 500 740 500 740 {lab=gc3}
C {devices/lab_pin.sym} 500 740 1 0 {name=p199 sig_type=std_logic lab=gc3}
N 540 770 540 770 {lab=wc3}
C {devices/lab_pin.sym} 540 770 0 0 {name=p200 sig_type=std_logic lab=wc3}
N 540 740 540 740 {lab=vss}
C {devices/lab_pin.sym} 540 740 0 0 {name=p201 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 820 0 0 {name=mdc3
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 790 540 790 {lab=dump}
C {devices/lab_pin.sym} 540 790 0 0 {name=p202 sig_type=std_logic lab=dump}
N 500 820 500 820 {lab=gc3n}
C {devices/lab_pin.sym} 500 820 1 0 {name=p203 sig_type=std_logic lab=gc3n}
N 540 850 540 850 {lab=wc3}
C {devices/lab_pin.sym} 540 850 0 0 {name=p204 sig_type=std_logic lab=wc3}
N 540 820 540 820 {lab=vss}
C {devices/lab_pin.sym} 540 820 0 0 {name=p205 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 780 0 0 {name=xbc3 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 780 -120 780 {lab=b3}
C {devices/lab_pin.sym} -120 780 0 0 {name=p206 sig_type=std_logic lab=b3}
N -40 780 -40 780 {lab=gc3}
C {devices/lab_pin.sym} -40 780 0 0 {name=p207 sig_type=std_logic lab=gc3}
C {sg13g2_inv_4.sym} 60 780 0 0 {name=xic3 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 780 20 780 {lab=gc3}
C {devices/lab_pin.sym} 20 780 0 0 {name=p208 sig_type=std_logic lab=gc3}
N 100 780 100 780 {lab=gc3n}
C {devices/lab_pin.sym} 100 780 0 0 {name=p209 sig_type=std_logic lab=gc3n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1000 0 0 {name=msc4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 970 220 970 {lab=nc4}
C {devices/lab_pin.sym} 220 970 0 0 {name=p210 sig_type=std_logic lab=nc4}
N 180 1000 180 1000 {lab=vg}
C {devices/lab_pin.sym} 180 1000 1 0 {name=p211 sig_type=std_logic lab=vg}
N 220 1030 220 1030 {lab=vss}
C {devices/lab_pin.sym} 220 1030 0 0 {name=p212 sig_type=std_logic lab=vss}
N 220 1000 220 1000 {lab=vss}
C {devices/lab_pin.sym} 220 1000 0 0 {name=p213 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 1000 0 0 {name=mcc4
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 970 380 970 {lab=wc4}
C {devices/lab_pin.sym} 380 970 0 0 {name=p214 sig_type=std_logic lab=wc4}
N 340 1000 340 1000 {lab=vcas}
C {devices/lab_pin.sym} 340 1000 1 0 {name=p215 sig_type=std_logic lab=vcas}
N 380 1030 380 1030 {lab=nc4}
C {devices/lab_pin.sym} 380 1030 0 0 {name=p216 sig_type=std_logic lab=nc4}
N 380 1000 380 1000 {lab=vss}
C {devices/lab_pin.sym} 380 1000 0 0 {name=p217 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 960 0 0 {name=moc4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 930 540 930 {lab=out}
C {devices/lab_pin.sym} 540 930 0 0 {name=p218 sig_type=std_logic lab=out}
N 500 960 500 960 {lab=gc4}
C {devices/lab_pin.sym} 500 960 1 0 {name=p219 sig_type=std_logic lab=gc4}
N 540 990 540 990 {lab=wc4}
C {devices/lab_pin.sym} 540 990 0 0 {name=p220 sig_type=std_logic lab=wc4}
N 540 960 540 960 {lab=vss}
C {devices/lab_pin.sym} 540 960 0 0 {name=p221 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1040 0 0 {name=mdc4
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1010 540 1010 {lab=dump}
C {devices/lab_pin.sym} 540 1010 0 0 {name=p222 sig_type=std_logic lab=dump}
N 500 1040 500 1040 {lab=gc4n}
C {devices/lab_pin.sym} 500 1040 1 0 {name=p223 sig_type=std_logic lab=gc4n}
N 540 1070 540 1070 {lab=wc4}
C {devices/lab_pin.sym} 540 1070 0 0 {name=p224 sig_type=std_logic lab=wc4}
N 540 1040 540 1040 {lab=vss}
C {devices/lab_pin.sym} 540 1040 0 0 {name=p225 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 1000 0 0 {name=xbc4 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 1000 -120 1000 {lab=b4}
C {devices/lab_pin.sym} -120 1000 0 0 {name=p226 sig_type=std_logic lab=b4}
N -40 1000 -40 1000 {lab=gc4}
C {devices/lab_pin.sym} -40 1000 0 0 {name=p227 sig_type=std_logic lab=gc4}
C {sg13g2_inv_4.sym} 60 1000 0 0 {name=xic4 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 1000 20 1000 {lab=gc4}
C {devices/lab_pin.sym} 20 1000 0 0 {name=p228 sig_type=std_logic lab=gc4}
N 100 1000 100 1000 {lab=gc4n}
C {devices/lab_pin.sym} 100 1000 0 0 {name=p229 sig_type=std_logic lab=gc4n}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1220 0 0 {name=msc5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 1190 220 1190 {lab=nc5}
C {devices/lab_pin.sym} 220 1190 0 0 {name=p230 sig_type=std_logic lab=nc5}
N 180 1220 180 1220 {lab=vg}
C {devices/lab_pin.sym} 180 1220 1 0 {name=p231 sig_type=std_logic lab=vg}
N 220 1250 220 1250 {lab=vss}
C {devices/lab_pin.sym} 220 1250 0 0 {name=p232 sig_type=std_logic lab=vss}
N 220 1220 220 1220 {lab=vss}
C {devices/lab_pin.sym} 220 1220 0 0 {name=p233 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 1220 0 0 {name=mcc5
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 1190 380 1190 {lab=wc5}
C {devices/lab_pin.sym} 380 1190 0 0 {name=p234 sig_type=std_logic lab=wc5}
N 340 1220 340 1220 {lab=vcas}
C {devices/lab_pin.sym} 340 1220 1 0 {name=p235 sig_type=std_logic lab=vcas}
N 380 1250 380 1250 {lab=nc5}
C {devices/lab_pin.sym} 380 1250 0 0 {name=p236 sig_type=std_logic lab=nc5}
N 380 1220 380 1220 {lab=vss}
C {devices/lab_pin.sym} 380 1220 0 0 {name=p237 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1180 0 0 {name=moc5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1150 540 1150 {lab=out}
C {devices/lab_pin.sym} 540 1150 0 0 {name=p238 sig_type=std_logic lab=out}
N 500 1180 500 1180 {lab=gc5}
C {devices/lab_pin.sym} 500 1180 1 0 {name=p239 sig_type=std_logic lab=gc5}
N 540 1210 540 1210 {lab=wc5}
C {devices/lab_pin.sym} 540 1210 0 0 {name=p240 sig_type=std_logic lab=wc5}
N 540 1180 540 1180 {lab=vss}
C {devices/lab_pin.sym} 540 1180 0 0 {name=p241 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1260 0 0 {name=mdc5
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1230 540 1230 {lab=dump}
C {devices/lab_pin.sym} 540 1230 0 0 {name=p242 sig_type=std_logic lab=dump}
N 500 1260 500 1260 {lab=gc5n}
C {devices/lab_pin.sym} 500 1260 1 0 {name=p243 sig_type=std_logic lab=gc5n}
N 540 1290 540 1290 {lab=wc5}
C {devices/lab_pin.sym} 540 1290 0 0 {name=p244 sig_type=std_logic lab=wc5}
N 540 1260 540 1260 {lab=vss}
C {devices/lab_pin.sym} 540 1260 0 0 {name=p245 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 1220 0 0 {name=xbc5 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 1220 -120 1220 {lab=b5}
C {devices/lab_pin.sym} -120 1220 0 0 {name=p246 sig_type=std_logic lab=b5}
N -40 1220 -40 1220 {lab=gc5}
C {devices/lab_pin.sym} -40 1220 0 0 {name=p247 sig_type=std_logic lab=gc5}
C {sg13g2_inv_4.sym} 60 1220 0 0 {name=xic5 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 1220 20 1220 {lab=gc5}
C {devices/lab_pin.sym} 20 1220 0 0 {name=p248 sig_type=std_logic lab=gc5}
N 100 1220 100 1220 {lab=gc5n}
C {devices/lab_pin.sym} 100 1220 0 0 {name=p249 sig_type=std_logic lab=gc5n}
C {sg13g2_and2_1.sym} 200 1320 0 0 {name=xa5 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1300 140 1300 {lab=b5}
C {devices/lab_pin.sym} 140 1300 0 0 {name=p250 sig_type=std_logic lab=b5}
N 140 1340 140 1340 {lab=ref_36}
C {devices/lab_pin.sym} 140 1340 0 0 {name=p251 sig_type=std_logic lab=ref_36}
N 260 1320 260 1320 {lab=e5}
C {devices/lab_pin.sym} 260 1320 0 0 {name=p252 sig_type=std_logic lab=e5}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 1320 0 0 {name=mse5
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 1290 720 1290 {lab=ne5}
C {devices/lab_pin.sym} 720 1290 0 0 {name=p253 sig_type=std_logic lab=ne5}
N 680 1320 680 1320 {lab=vg}
C {devices/lab_pin.sym} 680 1320 1 0 {name=p254 sig_type=std_logic lab=vg}
N 720 1350 720 1350 {lab=vss}
C {devices/lab_pin.sym} 720 1350 0 0 {name=p255 sig_type=std_logic lab=vss}
N 720 1320 720 1320 {lab=vss}
C {devices/lab_pin.sym} 720 1320 0 0 {name=p256 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 1320 0 0 {name=mce5
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 1290 880 1290 {lab=we5}
C {devices/lab_pin.sym} 880 1290 0 0 {name=p257 sig_type=std_logic lab=we5}
N 840 1320 840 1320 {lab=vcas}
C {devices/lab_pin.sym} 840 1320 1 0 {name=p258 sig_type=std_logic lab=vcas}
N 880 1350 880 1350 {lab=ne5}
C {devices/lab_pin.sym} 880 1350 0 0 {name=p259 sig_type=std_logic lab=ne5}
N 880 1320 880 1320 {lab=vss}
C {devices/lab_pin.sym} 880 1320 0 0 {name=p260 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1280 0 0 {name=moe5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1250 1040 1250 {lab=out}
C {devices/lab_pin.sym} 1040 1250 0 0 {name=p261 sig_type=std_logic lab=out}
N 1000 1280 1000 1280 {lab=ge5}
C {devices/lab_pin.sym} 1000 1280 1 0 {name=p262 sig_type=std_logic lab=ge5}
N 1040 1310 1040 1310 {lab=we5}
C {devices/lab_pin.sym} 1040 1310 0 0 {name=p263 sig_type=std_logic lab=we5}
N 1040 1280 1040 1280 {lab=vss}
C {devices/lab_pin.sym} 1040 1280 0 0 {name=p264 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1360 0 0 {name=mde5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1330 1040 1330 {lab=dx5}
C {devices/lab_pin.sym} 1040 1330 0 0 {name=p265 sig_type=std_logic lab=dx5}
N 1000 1360 1000 1360 {lab=ge5n}
C {devices/lab_pin.sym} 1000 1360 1 0 {name=p266 sig_type=std_logic lab=ge5n}
N 1040 1390 1040 1390 {lab=we5}
C {devices/lab_pin.sym} 1040 1390 0 0 {name=p267 sig_type=std_logic lab=we5}
N 1040 1360 1040 1360 {lab=vss}
C {devices/lab_pin.sym} 1040 1360 0 0 {name=p268 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 1320 0 0 {name=xbe5 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 1320 380 1320 {lab=e5}
C {devices/lab_pin.sym} 380 1320 0 0 {name=p269 sig_type=std_logic lab=e5}
N 460 1320 460 1320 {lab=ge5}
C {devices/lab_pin.sym} 460 1320 0 0 {name=p270 sig_type=std_logic lab=ge5}
C {sg13g2_inv_4.sym} 560 1320 0 0 {name=xie5 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1320 520 1320 {lab=ge5}
C {devices/lab_pin.sym} 520 1320 0 0 {name=p271 sig_type=std_logic lab=ge5}
N 600 1320 600 1320 {lab=ge5n}
C {devices/lab_pin.sym} 600 1320 0 0 {name=p272 sig_type=std_logic lab=ge5n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 1300 0 0 {name=mn5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 1270 1200 1270 {lab=dump}
C {devices/lab_pin.sym} 1200 1270 0 0 {name=p273 sig_type=std_logic lab=dump}
N 1160 1300 1160 1300 {lab=ref_36}
C {devices/lab_pin.sym} 1160 1300 1 0 {name=p274 sig_type=std_logic lab=ref_36}
N 1200 1330 1200 1330 {lab=dx5}
C {devices/lab_pin.sym} 1200 1330 0 0 {name=p275 sig_type=std_logic lab=dx5}
N 1200 1300 1200 1300 {lab=vss}
C {devices/lab_pin.sym} 1200 1300 0 0 {name=p276 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 1360 0 0 {name=mp5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 1390 1200 1390 {lab=dump}
C {devices/lab_pin.sym} 1200 1390 0 0 {name=p277 sig_type=std_logic lab=dump}
N 1160 1360 1160 1360 {lab=ref_32}
C {devices/lab_pin.sym} 1160 1360 1 0 {name=p278 sig_type=std_logic lab=ref_32}
N 1200 1330 1200 1330 {lab=dx5}
C {devices/lab_pin.sym} 1200 1330 0 0 {name=p279 sig_type=std_logic lab=dx5}
N 1200 1360 1200 1360 {lab=vdd}
C {devices/lab_pin.sym} 1200 1360 0 0 {name=p280 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 1300 0 0 {name=mni5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 1270 1360 1270 {lab=vdd}
C {devices/lab_pin.sym} 1360 1270 0 0 {name=p281 sig_type=std_logic lab=vdd}
N 1320 1300 1320 1300 {lab=ref_32}
C {devices/lab_pin.sym} 1320 1300 1 0 {name=p282 sig_type=std_logic lab=ref_32}
N 1360 1330 1360 1330 {lab=dx5}
C {devices/lab_pin.sym} 1360 1330 0 0 {name=p283 sig_type=std_logic lab=dx5}
N 1360 1300 1360 1300 {lab=vss}
C {devices/lab_pin.sym} 1360 1300 0 0 {name=p284 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 1360 0 0 {name=mpi5
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 1390 1360 1390 {lab=vdd}
C {devices/lab_pin.sym} 1360 1390 0 0 {name=p285 sig_type=std_logic lab=vdd}
N 1320 1360 1320 1360 {lab=ref_36}
C {devices/lab_pin.sym} 1320 1360 1 0 {name=p286 sig_type=std_logic lab=ref_36}
N 1360 1330 1360 1330 {lab=dx5}
C {devices/lab_pin.sym} 1360 1330 0 0 {name=p287 sig_type=std_logic lab=dx5}
N 1360 1360 1360 1360 {lab=vdd}
C {devices/lab_pin.sym} 1360 1360 0 0 {name=p288 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1440 0 0 {name=msc6
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 1410 220 1410 {lab=nc6}
C {devices/lab_pin.sym} 220 1410 0 0 {name=p289 sig_type=std_logic lab=nc6}
N 180 1440 180 1440 {lab=vg}
C {devices/lab_pin.sym} 180 1440 1 0 {name=p290 sig_type=std_logic lab=vg}
N 220 1470 220 1470 {lab=vss}
C {devices/lab_pin.sym} 220 1470 0 0 {name=p291 sig_type=std_logic lab=vss}
N 220 1440 220 1440 {lab=vss}
C {devices/lab_pin.sym} 220 1440 0 0 {name=p292 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 1440 0 0 {name=mcc6
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 1410 380 1410 {lab=wc6}
C {devices/lab_pin.sym} 380 1410 0 0 {name=p293 sig_type=std_logic lab=wc6}
N 340 1440 340 1440 {lab=vcas}
C {devices/lab_pin.sym} 340 1440 1 0 {name=p294 sig_type=std_logic lab=vcas}
N 380 1470 380 1470 {lab=nc6}
C {devices/lab_pin.sym} 380 1470 0 0 {name=p295 sig_type=std_logic lab=nc6}
N 380 1440 380 1440 {lab=vss}
C {devices/lab_pin.sym} 380 1440 0 0 {name=p296 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1400 0 0 {name=moc6
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1370 540 1370 {lab=out}
C {devices/lab_pin.sym} 540 1370 0 0 {name=p297 sig_type=std_logic lab=out}
N 500 1400 500 1400 {lab=gc6}
C {devices/lab_pin.sym} 500 1400 1 0 {name=p298 sig_type=std_logic lab=gc6}
N 540 1430 540 1430 {lab=wc6}
C {devices/lab_pin.sym} 540 1430 0 0 {name=p299 sig_type=std_logic lab=wc6}
N 540 1400 540 1400 {lab=vss}
C {devices/lab_pin.sym} 540 1400 0 0 {name=p300 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1480 0 0 {name=mdc6
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1450 540 1450 {lab=dump}
C {devices/lab_pin.sym} 540 1450 0 0 {name=p301 sig_type=std_logic lab=dump}
N 500 1480 500 1480 {lab=gc6n}
C {devices/lab_pin.sym} 500 1480 1 0 {name=p302 sig_type=std_logic lab=gc6n}
N 540 1510 540 1510 {lab=wc6}
C {devices/lab_pin.sym} 540 1510 0 0 {name=p303 sig_type=std_logic lab=wc6}
N 540 1480 540 1480 {lab=vss}
C {devices/lab_pin.sym} 540 1480 0 0 {name=p304 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 1440 0 0 {name=xbc6 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 1440 -120 1440 {lab=b6}
C {devices/lab_pin.sym} -120 1440 0 0 {name=p305 sig_type=std_logic lab=b6}
N -40 1440 -40 1440 {lab=gc6}
C {devices/lab_pin.sym} -40 1440 0 0 {name=p306 sig_type=std_logic lab=gc6}
C {sg13g2_inv_4.sym} 60 1440 0 0 {name=xic6 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 1440 20 1440 {lab=gc6}
C {devices/lab_pin.sym} 20 1440 0 0 {name=p307 sig_type=std_logic lab=gc6}
N 100 1440 100 1440 {lab=gc6n}
C {devices/lab_pin.sym} 100 1440 0 0 {name=p308 sig_type=std_logic lab=gc6n}
C {sg13g2_and2_1.sym} 200 1540 0 0 {name=xa6 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1520 140 1520 {lab=b6}
C {devices/lab_pin.sym} 140 1520 0 0 {name=p309 sig_type=std_logic lab=b6}
N 140 1560 140 1560 {lab=ref_36}
C {devices/lab_pin.sym} 140 1560 0 0 {name=p310 sig_type=std_logic lab=ref_36}
N 260 1540 260 1540 {lab=e6}
C {devices/lab_pin.sym} 260 1540 0 0 {name=p311 sig_type=std_logic lab=e6}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 1540 0 0 {name=mse6
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 1510 720 1510 {lab=ne6}
C {devices/lab_pin.sym} 720 1510 0 0 {name=p312 sig_type=std_logic lab=ne6}
N 680 1540 680 1540 {lab=vg}
C {devices/lab_pin.sym} 680 1540 1 0 {name=p313 sig_type=std_logic lab=vg}
N 720 1570 720 1570 {lab=vss}
C {devices/lab_pin.sym} 720 1570 0 0 {name=p314 sig_type=std_logic lab=vss}
N 720 1540 720 1540 {lab=vss}
C {devices/lab_pin.sym} 720 1540 0 0 {name=p315 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 1540 0 0 {name=mce6
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 1510 880 1510 {lab=we6}
C {devices/lab_pin.sym} 880 1510 0 0 {name=p316 sig_type=std_logic lab=we6}
N 840 1540 840 1540 {lab=vcas}
C {devices/lab_pin.sym} 840 1540 1 0 {name=p317 sig_type=std_logic lab=vcas}
N 880 1570 880 1570 {lab=ne6}
C {devices/lab_pin.sym} 880 1570 0 0 {name=p318 sig_type=std_logic lab=ne6}
N 880 1540 880 1540 {lab=vss}
C {devices/lab_pin.sym} 880 1540 0 0 {name=p319 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1500 0 0 {name=moe6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1470 1040 1470 {lab=out}
C {devices/lab_pin.sym} 1040 1470 0 0 {name=p320 sig_type=std_logic lab=out}
N 1000 1500 1000 1500 {lab=ge6}
C {devices/lab_pin.sym} 1000 1500 1 0 {name=p321 sig_type=std_logic lab=ge6}
N 1040 1530 1040 1530 {lab=we6}
C {devices/lab_pin.sym} 1040 1530 0 0 {name=p322 sig_type=std_logic lab=we6}
N 1040 1500 1040 1500 {lab=vss}
C {devices/lab_pin.sym} 1040 1500 0 0 {name=p323 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1580 0 0 {name=mde6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1550 1040 1550 {lab=dx6}
C {devices/lab_pin.sym} 1040 1550 0 0 {name=p324 sig_type=std_logic lab=dx6}
N 1000 1580 1000 1580 {lab=ge6n}
C {devices/lab_pin.sym} 1000 1580 1 0 {name=p325 sig_type=std_logic lab=ge6n}
N 1040 1610 1040 1610 {lab=we6}
C {devices/lab_pin.sym} 1040 1610 0 0 {name=p326 sig_type=std_logic lab=we6}
N 1040 1580 1040 1580 {lab=vss}
C {devices/lab_pin.sym} 1040 1580 0 0 {name=p327 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 1540 0 0 {name=xbe6 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 1540 380 1540 {lab=e6}
C {devices/lab_pin.sym} 380 1540 0 0 {name=p328 sig_type=std_logic lab=e6}
N 460 1540 460 1540 {lab=ge6}
C {devices/lab_pin.sym} 460 1540 0 0 {name=p329 sig_type=std_logic lab=ge6}
C {sg13g2_inv_4.sym} 560 1540 0 0 {name=xie6 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1540 520 1540 {lab=ge6}
C {devices/lab_pin.sym} 520 1540 0 0 {name=p330 sig_type=std_logic lab=ge6}
N 600 1540 600 1540 {lab=ge6n}
C {devices/lab_pin.sym} 600 1540 0 0 {name=p331 sig_type=std_logic lab=ge6n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 1520 0 0 {name=mn6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 1490 1200 1490 {lab=dump}
C {devices/lab_pin.sym} 1200 1490 0 0 {name=p332 sig_type=std_logic lab=dump}
N 1160 1520 1160 1520 {lab=ref_36}
C {devices/lab_pin.sym} 1160 1520 1 0 {name=p333 sig_type=std_logic lab=ref_36}
N 1200 1550 1200 1550 {lab=dx6}
C {devices/lab_pin.sym} 1200 1550 0 0 {name=p334 sig_type=std_logic lab=dx6}
N 1200 1520 1200 1520 {lab=vss}
C {devices/lab_pin.sym} 1200 1520 0 0 {name=p335 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 1580 0 0 {name=mp6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 1610 1200 1610 {lab=dump}
C {devices/lab_pin.sym} 1200 1610 0 0 {name=p336 sig_type=std_logic lab=dump}
N 1160 1580 1160 1580 {lab=ref_32}
C {devices/lab_pin.sym} 1160 1580 1 0 {name=p337 sig_type=std_logic lab=ref_32}
N 1200 1550 1200 1550 {lab=dx6}
C {devices/lab_pin.sym} 1200 1550 0 0 {name=p338 sig_type=std_logic lab=dx6}
N 1200 1580 1200 1580 {lab=vdd}
C {devices/lab_pin.sym} 1200 1580 0 0 {name=p339 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 1520 0 0 {name=mni6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 1490 1360 1490 {lab=vdd}
C {devices/lab_pin.sym} 1360 1490 0 0 {name=p340 sig_type=std_logic lab=vdd}
N 1320 1520 1320 1520 {lab=ref_32}
C {devices/lab_pin.sym} 1320 1520 1 0 {name=p341 sig_type=std_logic lab=ref_32}
N 1360 1550 1360 1550 {lab=dx6}
C {devices/lab_pin.sym} 1360 1550 0 0 {name=p342 sig_type=std_logic lab=dx6}
N 1360 1520 1360 1520 {lab=vss}
C {devices/lab_pin.sym} 1360 1520 0 0 {name=p343 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 1580 0 0 {name=mpi6
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 1610 1360 1610 {lab=vdd}
C {devices/lab_pin.sym} 1360 1610 0 0 {name=p344 sig_type=std_logic lab=vdd}
N 1320 1580 1320 1580 {lab=ref_36}
C {devices/lab_pin.sym} 1320 1580 1 0 {name=p345 sig_type=std_logic lab=ref_36}
N 1360 1550 1360 1550 {lab=dx6}
C {devices/lab_pin.sym} 1360 1550 0 0 {name=p346 sig_type=std_logic lab=dx6}
N 1360 1580 1360 1580 {lab=vdd}
C {devices/lab_pin.sym} 1360 1580 0 0 {name=p347 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1660 0 0 {name=msc7
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 1630 220 1630 {lab=nc7}
C {devices/lab_pin.sym} 220 1630 0 0 {name=p348 sig_type=std_logic lab=nc7}
N 180 1660 180 1660 {lab=vg}
C {devices/lab_pin.sym} 180 1660 1 0 {name=p349 sig_type=std_logic lab=vg}
N 220 1690 220 1690 {lab=vss}
C {devices/lab_pin.sym} 220 1690 0 0 {name=p350 sig_type=std_logic lab=vss}
N 220 1660 220 1660 {lab=vss}
C {devices/lab_pin.sym} 220 1660 0 0 {name=p351 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 1660 0 0 {name=mcc7
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 1630 380 1630 {lab=wc7}
C {devices/lab_pin.sym} 380 1630 0 0 {name=p352 sig_type=std_logic lab=wc7}
N 340 1660 340 1660 {lab=vcas}
C {devices/lab_pin.sym} 340 1660 1 0 {name=p353 sig_type=std_logic lab=vcas}
N 380 1690 380 1690 {lab=nc7}
C {devices/lab_pin.sym} 380 1690 0 0 {name=p354 sig_type=std_logic lab=nc7}
N 380 1660 380 1660 {lab=vss}
C {devices/lab_pin.sym} 380 1660 0 0 {name=p355 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1620 0 0 {name=moc7
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1590 540 1590 {lab=out}
C {devices/lab_pin.sym} 540 1590 0 0 {name=p356 sig_type=std_logic lab=out}
N 500 1620 500 1620 {lab=gc7}
C {devices/lab_pin.sym} 500 1620 1 0 {name=p357 sig_type=std_logic lab=gc7}
N 540 1650 540 1650 {lab=wc7}
C {devices/lab_pin.sym} 540 1650 0 0 {name=p358 sig_type=std_logic lab=wc7}
N 540 1620 540 1620 {lab=vss}
C {devices/lab_pin.sym} 540 1620 0 0 {name=p359 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1700 0 0 {name=mdc7
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1670 540 1670 {lab=dump}
C {devices/lab_pin.sym} 540 1670 0 0 {name=p360 sig_type=std_logic lab=dump}
N 500 1700 500 1700 {lab=gc7n}
C {devices/lab_pin.sym} 500 1700 1 0 {name=p361 sig_type=std_logic lab=gc7n}
N 540 1730 540 1730 {lab=wc7}
C {devices/lab_pin.sym} 540 1730 0 0 {name=p362 sig_type=std_logic lab=wc7}
N 540 1700 540 1700 {lab=vss}
C {devices/lab_pin.sym} 540 1700 0 0 {name=p363 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 1660 0 0 {name=xbc7 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 1660 -120 1660 {lab=b7}
C {devices/lab_pin.sym} -120 1660 0 0 {name=p364 sig_type=std_logic lab=b7}
N -40 1660 -40 1660 {lab=gc7}
C {devices/lab_pin.sym} -40 1660 0 0 {name=p365 sig_type=std_logic lab=gc7}
C {sg13g2_inv_4.sym} 60 1660 0 0 {name=xic7 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 1660 20 1660 {lab=gc7}
C {devices/lab_pin.sym} 20 1660 0 0 {name=p366 sig_type=std_logic lab=gc7}
N 100 1660 100 1660 {lab=gc7n}
C {devices/lab_pin.sym} 100 1660 0 0 {name=p367 sig_type=std_logic lab=gc7n}
C {sg13g2_and2_1.sym} 200 1760 0 0 {name=xa7 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1740 140 1740 {lab=b7}
C {devices/lab_pin.sym} 140 1740 0 0 {name=p368 sig_type=std_logic lab=b7}
N 140 1780 140 1780 {lab=ref_36}
C {devices/lab_pin.sym} 140 1780 0 0 {name=p369 sig_type=std_logic lab=ref_36}
N 260 1760 260 1760 {lab=e7}
C {devices/lab_pin.sym} 260 1760 0 0 {name=p370 sig_type=std_logic lab=e7}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 1760 0 0 {name=mse7
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 1730 720 1730 {lab=ne7}
C {devices/lab_pin.sym} 720 1730 0 0 {name=p371 sig_type=std_logic lab=ne7}
N 680 1760 680 1760 {lab=vg}
C {devices/lab_pin.sym} 680 1760 1 0 {name=p372 sig_type=std_logic lab=vg}
N 720 1790 720 1790 {lab=vss}
C {devices/lab_pin.sym} 720 1790 0 0 {name=p373 sig_type=std_logic lab=vss}
N 720 1760 720 1760 {lab=vss}
C {devices/lab_pin.sym} 720 1760 0 0 {name=p374 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 1760 0 0 {name=mce7
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 1730 880 1730 {lab=we7}
C {devices/lab_pin.sym} 880 1730 0 0 {name=p375 sig_type=std_logic lab=we7}
N 840 1760 840 1760 {lab=vcas}
C {devices/lab_pin.sym} 840 1760 1 0 {name=p376 sig_type=std_logic lab=vcas}
N 880 1790 880 1790 {lab=ne7}
C {devices/lab_pin.sym} 880 1790 0 0 {name=p377 sig_type=std_logic lab=ne7}
N 880 1760 880 1760 {lab=vss}
C {devices/lab_pin.sym} 880 1760 0 0 {name=p378 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1720 0 0 {name=moe7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1690 1040 1690 {lab=out}
C {devices/lab_pin.sym} 1040 1690 0 0 {name=p379 sig_type=std_logic lab=out}
N 1000 1720 1000 1720 {lab=ge7}
C {devices/lab_pin.sym} 1000 1720 1 0 {name=p380 sig_type=std_logic lab=ge7}
N 1040 1750 1040 1750 {lab=we7}
C {devices/lab_pin.sym} 1040 1750 0 0 {name=p381 sig_type=std_logic lab=we7}
N 1040 1720 1040 1720 {lab=vss}
C {devices/lab_pin.sym} 1040 1720 0 0 {name=p382 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1800 0 0 {name=mde7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1770 1040 1770 {lab=dx7}
C {devices/lab_pin.sym} 1040 1770 0 0 {name=p383 sig_type=std_logic lab=dx7}
N 1000 1800 1000 1800 {lab=ge7n}
C {devices/lab_pin.sym} 1000 1800 1 0 {name=p384 sig_type=std_logic lab=ge7n}
N 1040 1830 1040 1830 {lab=we7}
C {devices/lab_pin.sym} 1040 1830 0 0 {name=p385 sig_type=std_logic lab=we7}
N 1040 1800 1040 1800 {lab=vss}
C {devices/lab_pin.sym} 1040 1800 0 0 {name=p386 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 1760 0 0 {name=xbe7 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 1760 380 1760 {lab=e7}
C {devices/lab_pin.sym} 380 1760 0 0 {name=p387 sig_type=std_logic lab=e7}
N 460 1760 460 1760 {lab=ge7}
C {devices/lab_pin.sym} 460 1760 0 0 {name=p388 sig_type=std_logic lab=ge7}
C {sg13g2_inv_4.sym} 560 1760 0 0 {name=xie7 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1760 520 1760 {lab=ge7}
C {devices/lab_pin.sym} 520 1760 0 0 {name=p389 sig_type=std_logic lab=ge7}
N 600 1760 600 1760 {lab=ge7n}
C {devices/lab_pin.sym} 600 1760 0 0 {name=p390 sig_type=std_logic lab=ge7n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 1740 0 0 {name=mn7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 1710 1200 1710 {lab=dump}
C {devices/lab_pin.sym} 1200 1710 0 0 {name=p391 sig_type=std_logic lab=dump}
N 1160 1740 1160 1740 {lab=ref_36}
C {devices/lab_pin.sym} 1160 1740 1 0 {name=p392 sig_type=std_logic lab=ref_36}
N 1200 1770 1200 1770 {lab=dx7}
C {devices/lab_pin.sym} 1200 1770 0 0 {name=p393 sig_type=std_logic lab=dx7}
N 1200 1740 1200 1740 {lab=vss}
C {devices/lab_pin.sym} 1200 1740 0 0 {name=p394 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 1800 0 0 {name=mp7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 1830 1200 1830 {lab=dump}
C {devices/lab_pin.sym} 1200 1830 0 0 {name=p395 sig_type=std_logic lab=dump}
N 1160 1800 1160 1800 {lab=ref_32}
C {devices/lab_pin.sym} 1160 1800 1 0 {name=p396 sig_type=std_logic lab=ref_32}
N 1200 1770 1200 1770 {lab=dx7}
C {devices/lab_pin.sym} 1200 1770 0 0 {name=p397 sig_type=std_logic lab=dx7}
N 1200 1800 1200 1800 {lab=vdd}
C {devices/lab_pin.sym} 1200 1800 0 0 {name=p398 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 1740 0 0 {name=mni7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 1710 1360 1710 {lab=vdd}
C {devices/lab_pin.sym} 1360 1710 0 0 {name=p399 sig_type=std_logic lab=vdd}
N 1320 1740 1320 1740 {lab=ref_32}
C {devices/lab_pin.sym} 1320 1740 1 0 {name=p400 sig_type=std_logic lab=ref_32}
N 1360 1770 1360 1770 {lab=dx7}
C {devices/lab_pin.sym} 1360 1770 0 0 {name=p401 sig_type=std_logic lab=dx7}
N 1360 1740 1360 1740 {lab=vss}
C {devices/lab_pin.sym} 1360 1740 0 0 {name=p402 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 1800 0 0 {name=mpi7
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 1830 1360 1830 {lab=vdd}
C {devices/lab_pin.sym} 1360 1830 0 0 {name=p403 sig_type=std_logic lab=vdd}
N 1320 1800 1320 1800 {lab=ref_36}
C {devices/lab_pin.sym} 1320 1800 1 0 {name=p404 sig_type=std_logic lab=ref_36}
N 1360 1770 1360 1770 {lab=dx7}
C {devices/lab_pin.sym} 1360 1770 0 0 {name=p405 sig_type=std_logic lab=dx7}
N 1360 1800 1360 1800 {lab=vdd}
C {devices/lab_pin.sym} 1360 1800 0 0 {name=p406 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1880 0 0 {name=msc8
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 1850 220 1850 {lab=nc8}
C {devices/lab_pin.sym} 220 1850 0 0 {name=p407 sig_type=std_logic lab=nc8}
N 180 1880 180 1880 {lab=vg}
C {devices/lab_pin.sym} 180 1880 1 0 {name=p408 sig_type=std_logic lab=vg}
N 220 1910 220 1910 {lab=vss}
C {devices/lab_pin.sym} 220 1910 0 0 {name=p409 sig_type=std_logic lab=vss}
N 220 1880 220 1880 {lab=vss}
C {devices/lab_pin.sym} 220 1880 0 0 {name=p410 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 1880 0 0 {name=mcc8
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 1850 380 1850 {lab=wc8}
C {devices/lab_pin.sym} 380 1850 0 0 {name=p411 sig_type=std_logic lab=wc8}
N 340 1880 340 1880 {lab=vcas}
C {devices/lab_pin.sym} 340 1880 1 0 {name=p412 sig_type=std_logic lab=vcas}
N 380 1910 380 1910 {lab=nc8}
C {devices/lab_pin.sym} 380 1910 0 0 {name=p413 sig_type=std_logic lab=nc8}
N 380 1880 380 1880 {lab=vss}
C {devices/lab_pin.sym} 380 1880 0 0 {name=p414 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1840 0 0 {name=moc8
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1810 540 1810 {lab=out}
C {devices/lab_pin.sym} 540 1810 0 0 {name=p415 sig_type=std_logic lab=out}
N 500 1840 500 1840 {lab=gc8}
C {devices/lab_pin.sym} 500 1840 1 0 {name=p416 sig_type=std_logic lab=gc8}
N 540 1870 540 1870 {lab=wc8}
C {devices/lab_pin.sym} 540 1870 0 0 {name=p417 sig_type=std_logic lab=wc8}
N 540 1840 540 1840 {lab=vss}
C {devices/lab_pin.sym} 540 1840 0 0 {name=p418 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 1920 0 0 {name=mdc8
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 1890 540 1890 {lab=dump}
C {devices/lab_pin.sym} 540 1890 0 0 {name=p419 sig_type=std_logic lab=dump}
N 500 1920 500 1920 {lab=gc8n}
C {devices/lab_pin.sym} 500 1920 1 0 {name=p420 sig_type=std_logic lab=gc8n}
N 540 1950 540 1950 {lab=wc8}
C {devices/lab_pin.sym} 540 1950 0 0 {name=p421 sig_type=std_logic lab=wc8}
N 540 1920 540 1920 {lab=vss}
C {devices/lab_pin.sym} 540 1920 0 0 {name=p422 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 1880 0 0 {name=xbc8 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 1880 -120 1880 {lab=b8}
C {devices/lab_pin.sym} -120 1880 0 0 {name=p423 sig_type=std_logic lab=b8}
N -40 1880 -40 1880 {lab=gc8}
C {devices/lab_pin.sym} -40 1880 0 0 {name=p424 sig_type=std_logic lab=gc8}
C {sg13g2_inv_4.sym} 60 1880 0 0 {name=xic8 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 1880 20 1880 {lab=gc8}
C {devices/lab_pin.sym} 20 1880 0 0 {name=p425 sig_type=std_logic lab=gc8}
N 100 1880 100 1880 {lab=gc8n}
C {devices/lab_pin.sym} 100 1880 0 0 {name=p426 sig_type=std_logic lab=gc8n}
C {sg13g2_and2_1.sym} 200 1980 0 0 {name=xa8 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 1960 140 1960 {lab=b8}
C {devices/lab_pin.sym} 140 1960 0 0 {name=p427 sig_type=std_logic lab=b8}
N 140 2000 140 2000 {lab=ref_36}
C {devices/lab_pin.sym} 140 2000 0 0 {name=p428 sig_type=std_logic lab=ref_36}
N 260 1980 260 1980 {lab=e8}
C {devices/lab_pin.sym} 260 1980 0 0 {name=p429 sig_type=std_logic lab=e8}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 1980 0 0 {name=mse8
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 1950 720 1950 {lab=ne8}
C {devices/lab_pin.sym} 720 1950 0 0 {name=p430 sig_type=std_logic lab=ne8}
N 680 1980 680 1980 {lab=vg}
C {devices/lab_pin.sym} 680 1980 1 0 {name=p431 sig_type=std_logic lab=vg}
N 720 2010 720 2010 {lab=vss}
C {devices/lab_pin.sym} 720 2010 0 0 {name=p432 sig_type=std_logic lab=vss}
N 720 1980 720 1980 {lab=vss}
C {devices/lab_pin.sym} 720 1980 0 0 {name=p433 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 1980 0 0 {name=mce8
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 1950 880 1950 {lab=we8}
C {devices/lab_pin.sym} 880 1950 0 0 {name=p434 sig_type=std_logic lab=we8}
N 840 1980 840 1980 {lab=vcas}
C {devices/lab_pin.sym} 840 1980 1 0 {name=p435 sig_type=std_logic lab=vcas}
N 880 2010 880 2010 {lab=ne8}
C {devices/lab_pin.sym} 880 2010 0 0 {name=p436 sig_type=std_logic lab=ne8}
N 880 1980 880 1980 {lab=vss}
C {devices/lab_pin.sym} 880 1980 0 0 {name=p437 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1940 0 0 {name=moe8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1910 1040 1910 {lab=out}
C {devices/lab_pin.sym} 1040 1910 0 0 {name=p438 sig_type=std_logic lab=out}
N 1000 1940 1000 1940 {lab=ge8}
C {devices/lab_pin.sym} 1000 1940 1 0 {name=p439 sig_type=std_logic lab=ge8}
N 1040 1970 1040 1970 {lab=we8}
C {devices/lab_pin.sym} 1040 1970 0 0 {name=p440 sig_type=std_logic lab=we8}
N 1040 1940 1040 1940 {lab=vss}
C {devices/lab_pin.sym} 1040 1940 0 0 {name=p441 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2020 0 0 {name=mde8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 1990 1040 1990 {lab=dx8}
C {devices/lab_pin.sym} 1040 1990 0 0 {name=p442 sig_type=std_logic lab=dx8}
N 1000 2020 1000 2020 {lab=ge8n}
C {devices/lab_pin.sym} 1000 2020 1 0 {name=p443 sig_type=std_logic lab=ge8n}
N 1040 2050 1040 2050 {lab=we8}
C {devices/lab_pin.sym} 1040 2050 0 0 {name=p444 sig_type=std_logic lab=we8}
N 1040 2020 1040 2020 {lab=vss}
C {devices/lab_pin.sym} 1040 2020 0 0 {name=p445 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 1980 0 0 {name=xbe8 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 1980 380 1980 {lab=e8}
C {devices/lab_pin.sym} 380 1980 0 0 {name=p446 sig_type=std_logic lab=e8}
N 460 1980 460 1980 {lab=ge8}
C {devices/lab_pin.sym} 460 1980 0 0 {name=p447 sig_type=std_logic lab=ge8}
C {sg13g2_inv_4.sym} 560 1980 0 0 {name=xie8 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 1980 520 1980 {lab=ge8}
C {devices/lab_pin.sym} 520 1980 0 0 {name=p448 sig_type=std_logic lab=ge8}
N 600 1980 600 1980 {lab=ge8n}
C {devices/lab_pin.sym} 600 1980 0 0 {name=p449 sig_type=std_logic lab=ge8n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 1960 0 0 {name=mn8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 1930 1200 1930 {lab=dump}
C {devices/lab_pin.sym} 1200 1930 0 0 {name=p450 sig_type=std_logic lab=dump}
N 1160 1960 1160 1960 {lab=ref_36}
C {devices/lab_pin.sym} 1160 1960 1 0 {name=p451 sig_type=std_logic lab=ref_36}
N 1200 1990 1200 1990 {lab=dx8}
C {devices/lab_pin.sym} 1200 1990 0 0 {name=p452 sig_type=std_logic lab=dx8}
N 1200 1960 1200 1960 {lab=vss}
C {devices/lab_pin.sym} 1200 1960 0 0 {name=p453 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 2020 0 0 {name=mp8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 2050 1200 2050 {lab=dump}
C {devices/lab_pin.sym} 1200 2050 0 0 {name=p454 sig_type=std_logic lab=dump}
N 1160 2020 1160 2020 {lab=ref_32}
C {devices/lab_pin.sym} 1160 2020 1 0 {name=p455 sig_type=std_logic lab=ref_32}
N 1200 1990 1200 1990 {lab=dx8}
C {devices/lab_pin.sym} 1200 1990 0 0 {name=p456 sig_type=std_logic lab=dx8}
N 1200 2020 1200 2020 {lab=vdd}
C {devices/lab_pin.sym} 1200 2020 0 0 {name=p457 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 1960 0 0 {name=mni8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 1930 1360 1930 {lab=vdd}
C {devices/lab_pin.sym} 1360 1930 0 0 {name=p458 sig_type=std_logic lab=vdd}
N 1320 1960 1320 1960 {lab=ref_32}
C {devices/lab_pin.sym} 1320 1960 1 0 {name=p459 sig_type=std_logic lab=ref_32}
N 1360 1990 1360 1990 {lab=dx8}
C {devices/lab_pin.sym} 1360 1990 0 0 {name=p460 sig_type=std_logic lab=dx8}
N 1360 1960 1360 1960 {lab=vss}
C {devices/lab_pin.sym} 1360 1960 0 0 {name=p461 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 2020 0 0 {name=mpi8
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 2050 1360 2050 {lab=vdd}
C {devices/lab_pin.sym} 1360 2050 0 0 {name=p462 sig_type=std_logic lab=vdd}
N 1320 2020 1320 2020 {lab=ref_36}
C {devices/lab_pin.sym} 1320 2020 1 0 {name=p463 sig_type=std_logic lab=ref_36}
N 1360 1990 1360 1990 {lab=dx8}
C {devices/lab_pin.sym} 1360 1990 0 0 {name=p464 sig_type=std_logic lab=dx8}
N 1360 2020 1360 2020 {lab=vdd}
C {devices/lab_pin.sym} 1360 2020 0 0 {name=p465 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2100 0 0 {name=msc9
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 2070 220 2070 {lab=nc9}
C {devices/lab_pin.sym} 220 2070 0 0 {name=p466 sig_type=std_logic lab=nc9}
N 180 2100 180 2100 {lab=vg}
C {devices/lab_pin.sym} 180 2100 1 0 {name=p467 sig_type=std_logic lab=vg}
N 220 2130 220 2130 {lab=vss}
C {devices/lab_pin.sym} 220 2130 0 0 {name=p468 sig_type=std_logic lab=vss}
N 220 2100 220 2100 {lab=vss}
C {devices/lab_pin.sym} 220 2100 0 0 {name=p469 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 2100 0 0 {name=mcc9
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 2070 380 2070 {lab=wc9}
C {devices/lab_pin.sym} 380 2070 0 0 {name=p470 sig_type=std_logic lab=wc9}
N 340 2100 340 2100 {lab=vcas}
C {devices/lab_pin.sym} 340 2100 1 0 {name=p471 sig_type=std_logic lab=vcas}
N 380 2130 380 2130 {lab=nc9}
C {devices/lab_pin.sym} 380 2130 0 0 {name=p472 sig_type=std_logic lab=nc9}
N 380 2100 380 2100 {lab=vss}
C {devices/lab_pin.sym} 380 2100 0 0 {name=p473 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2060 0 0 {name=moc9
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2030 540 2030 {lab=out}
C {devices/lab_pin.sym} 540 2030 0 0 {name=p474 sig_type=std_logic lab=out}
N 500 2060 500 2060 {lab=gc9}
C {devices/lab_pin.sym} 500 2060 1 0 {name=p475 sig_type=std_logic lab=gc9}
N 540 2090 540 2090 {lab=wc9}
C {devices/lab_pin.sym} 540 2090 0 0 {name=p476 sig_type=std_logic lab=wc9}
N 540 2060 540 2060 {lab=vss}
C {devices/lab_pin.sym} 540 2060 0 0 {name=p477 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2140 0 0 {name=mdc9
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2110 540 2110 {lab=dump}
C {devices/lab_pin.sym} 540 2110 0 0 {name=p478 sig_type=std_logic lab=dump}
N 500 2140 500 2140 {lab=gc9n}
C {devices/lab_pin.sym} 500 2140 1 0 {name=p479 sig_type=std_logic lab=gc9n}
N 540 2170 540 2170 {lab=wc9}
C {devices/lab_pin.sym} 540 2170 0 0 {name=p480 sig_type=std_logic lab=wc9}
N 540 2140 540 2140 {lab=vss}
C {devices/lab_pin.sym} 540 2140 0 0 {name=p481 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 2100 0 0 {name=xbc9 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 2100 -120 2100 {lab=b9}
C {devices/lab_pin.sym} -120 2100 0 0 {name=p482 sig_type=std_logic lab=b9}
N -40 2100 -40 2100 {lab=gc9}
C {devices/lab_pin.sym} -40 2100 0 0 {name=p483 sig_type=std_logic lab=gc9}
C {sg13g2_inv_4.sym} 60 2100 0 0 {name=xic9 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 2100 20 2100 {lab=gc9}
C {devices/lab_pin.sym} 20 2100 0 0 {name=p484 sig_type=std_logic lab=gc9}
N 100 2100 100 2100 {lab=gc9n}
C {devices/lab_pin.sym} 100 2100 0 0 {name=p485 sig_type=std_logic lab=gc9n}
C {sg13g2_and2_1.sym} 200 2200 0 0 {name=xa9 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2180 140 2180 {lab=b9}
C {devices/lab_pin.sym} 140 2180 0 0 {name=p486 sig_type=std_logic lab=b9}
N 140 2220 140 2220 {lab=ref_36}
C {devices/lab_pin.sym} 140 2220 0 0 {name=p487 sig_type=std_logic lab=ref_36}
N 260 2200 260 2200 {lab=e9}
C {devices/lab_pin.sym} 260 2200 0 0 {name=p488 sig_type=std_logic lab=e9}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 2200 0 0 {name=mse9
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 2170 720 2170 {lab=ne9}
C {devices/lab_pin.sym} 720 2170 0 0 {name=p489 sig_type=std_logic lab=ne9}
N 680 2200 680 2200 {lab=vg}
C {devices/lab_pin.sym} 680 2200 1 0 {name=p490 sig_type=std_logic lab=vg}
N 720 2230 720 2230 {lab=vss}
C {devices/lab_pin.sym} 720 2230 0 0 {name=p491 sig_type=std_logic lab=vss}
N 720 2200 720 2200 {lab=vss}
C {devices/lab_pin.sym} 720 2200 0 0 {name=p492 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 2200 0 0 {name=mce9
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 2170 880 2170 {lab=we9}
C {devices/lab_pin.sym} 880 2170 0 0 {name=p493 sig_type=std_logic lab=we9}
N 840 2200 840 2200 {lab=vcas}
C {devices/lab_pin.sym} 840 2200 1 0 {name=p494 sig_type=std_logic lab=vcas}
N 880 2230 880 2230 {lab=ne9}
C {devices/lab_pin.sym} 880 2230 0 0 {name=p495 sig_type=std_logic lab=ne9}
N 880 2200 880 2200 {lab=vss}
C {devices/lab_pin.sym} 880 2200 0 0 {name=p496 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2160 0 0 {name=moe9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2130 1040 2130 {lab=out}
C {devices/lab_pin.sym} 1040 2130 0 0 {name=p497 sig_type=std_logic lab=out}
N 1000 2160 1000 2160 {lab=ge9}
C {devices/lab_pin.sym} 1000 2160 1 0 {name=p498 sig_type=std_logic lab=ge9}
N 1040 2190 1040 2190 {lab=we9}
C {devices/lab_pin.sym} 1040 2190 0 0 {name=p499 sig_type=std_logic lab=we9}
N 1040 2160 1040 2160 {lab=vss}
C {devices/lab_pin.sym} 1040 2160 0 0 {name=p500 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2240 0 0 {name=mde9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2210 1040 2210 {lab=dx9}
C {devices/lab_pin.sym} 1040 2210 0 0 {name=p501 sig_type=std_logic lab=dx9}
N 1000 2240 1000 2240 {lab=ge9n}
C {devices/lab_pin.sym} 1000 2240 1 0 {name=p502 sig_type=std_logic lab=ge9n}
N 1040 2270 1040 2270 {lab=we9}
C {devices/lab_pin.sym} 1040 2270 0 0 {name=p503 sig_type=std_logic lab=we9}
N 1040 2240 1040 2240 {lab=vss}
C {devices/lab_pin.sym} 1040 2240 0 0 {name=p504 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 2200 0 0 {name=xbe9 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 2200 380 2200 {lab=e9}
C {devices/lab_pin.sym} 380 2200 0 0 {name=p505 sig_type=std_logic lab=e9}
N 460 2200 460 2200 {lab=ge9}
C {devices/lab_pin.sym} 460 2200 0 0 {name=p506 sig_type=std_logic lab=ge9}
C {sg13g2_inv_4.sym} 560 2200 0 0 {name=xie9 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2200 520 2200 {lab=ge9}
C {devices/lab_pin.sym} 520 2200 0 0 {name=p507 sig_type=std_logic lab=ge9}
N 600 2200 600 2200 {lab=ge9n}
C {devices/lab_pin.sym} 600 2200 0 0 {name=p508 sig_type=std_logic lab=ge9n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 2180 0 0 {name=mn9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 2150 1200 2150 {lab=dump}
C {devices/lab_pin.sym} 1200 2150 0 0 {name=p509 sig_type=std_logic lab=dump}
N 1160 2180 1160 2180 {lab=ref_36}
C {devices/lab_pin.sym} 1160 2180 1 0 {name=p510 sig_type=std_logic lab=ref_36}
N 1200 2210 1200 2210 {lab=dx9}
C {devices/lab_pin.sym} 1200 2210 0 0 {name=p511 sig_type=std_logic lab=dx9}
N 1200 2180 1200 2180 {lab=vss}
C {devices/lab_pin.sym} 1200 2180 0 0 {name=p512 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 2240 0 0 {name=mp9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 2270 1200 2270 {lab=dump}
C {devices/lab_pin.sym} 1200 2270 0 0 {name=p513 sig_type=std_logic lab=dump}
N 1160 2240 1160 2240 {lab=ref_32}
C {devices/lab_pin.sym} 1160 2240 1 0 {name=p514 sig_type=std_logic lab=ref_32}
N 1200 2210 1200 2210 {lab=dx9}
C {devices/lab_pin.sym} 1200 2210 0 0 {name=p515 sig_type=std_logic lab=dx9}
N 1200 2240 1200 2240 {lab=vdd}
C {devices/lab_pin.sym} 1200 2240 0 0 {name=p516 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 2180 0 0 {name=mni9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 2150 1360 2150 {lab=vdd}
C {devices/lab_pin.sym} 1360 2150 0 0 {name=p517 sig_type=std_logic lab=vdd}
N 1320 2180 1320 2180 {lab=ref_32}
C {devices/lab_pin.sym} 1320 2180 1 0 {name=p518 sig_type=std_logic lab=ref_32}
N 1360 2210 1360 2210 {lab=dx9}
C {devices/lab_pin.sym} 1360 2210 0 0 {name=p519 sig_type=std_logic lab=dx9}
N 1360 2180 1360 2180 {lab=vss}
C {devices/lab_pin.sym} 1360 2180 0 0 {name=p520 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 2240 0 0 {name=mpi9
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 2270 1360 2270 {lab=vdd}
C {devices/lab_pin.sym} 1360 2270 0 0 {name=p521 sig_type=std_logic lab=vdd}
N 1320 2240 1320 2240 {lab=ref_36}
C {devices/lab_pin.sym} 1320 2240 1 0 {name=p522 sig_type=std_logic lab=ref_36}
N 1360 2210 1360 2210 {lab=dx9}
C {devices/lab_pin.sym} 1360 2210 0 0 {name=p523 sig_type=std_logic lab=dx9}
N 1360 2240 1360 2240 {lab=vdd}
C {devices/lab_pin.sym} 1360 2240 0 0 {name=p524 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2320 0 0 {name=msc10
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 2290 220 2290 {lab=nc10}
C {devices/lab_pin.sym} 220 2290 0 0 {name=p525 sig_type=std_logic lab=nc10}
N 180 2320 180 2320 {lab=vg}
C {devices/lab_pin.sym} 180 2320 1 0 {name=p526 sig_type=std_logic lab=vg}
N 220 2350 220 2350 {lab=vss}
C {devices/lab_pin.sym} 220 2350 0 0 {name=p527 sig_type=std_logic lab=vss}
N 220 2320 220 2320 {lab=vss}
C {devices/lab_pin.sym} 220 2320 0 0 {name=p528 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 2320 0 0 {name=mcc10
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 2290 380 2290 {lab=wc10}
C {devices/lab_pin.sym} 380 2290 0 0 {name=p529 sig_type=std_logic lab=wc10}
N 340 2320 340 2320 {lab=vcas}
C {devices/lab_pin.sym} 340 2320 1 0 {name=p530 sig_type=std_logic lab=vcas}
N 380 2350 380 2350 {lab=nc10}
C {devices/lab_pin.sym} 380 2350 0 0 {name=p531 sig_type=std_logic lab=nc10}
N 380 2320 380 2320 {lab=vss}
C {devices/lab_pin.sym} 380 2320 0 0 {name=p532 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2280 0 0 {name=moc10
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2250 540 2250 {lab=out}
C {devices/lab_pin.sym} 540 2250 0 0 {name=p533 sig_type=std_logic lab=out}
N 500 2280 500 2280 {lab=gc10}
C {devices/lab_pin.sym} 500 2280 1 0 {name=p534 sig_type=std_logic lab=gc10}
N 540 2310 540 2310 {lab=wc10}
C {devices/lab_pin.sym} 540 2310 0 0 {name=p535 sig_type=std_logic lab=wc10}
N 540 2280 540 2280 {lab=vss}
C {devices/lab_pin.sym} 540 2280 0 0 {name=p536 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2360 0 0 {name=mdc10
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2330 540 2330 {lab=dump}
C {devices/lab_pin.sym} 540 2330 0 0 {name=p537 sig_type=std_logic lab=dump}
N 500 2360 500 2360 {lab=gc10n}
C {devices/lab_pin.sym} 500 2360 1 0 {name=p538 sig_type=std_logic lab=gc10n}
N 540 2390 540 2390 {lab=wc10}
C {devices/lab_pin.sym} 540 2390 0 0 {name=p539 sig_type=std_logic lab=wc10}
N 540 2360 540 2360 {lab=vss}
C {devices/lab_pin.sym} 540 2360 0 0 {name=p540 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 2320 0 0 {name=xbc10 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 2320 -120 2320 {lab=b10}
C {devices/lab_pin.sym} -120 2320 0 0 {name=p541 sig_type=std_logic lab=b10}
N -40 2320 -40 2320 {lab=gc10}
C {devices/lab_pin.sym} -40 2320 0 0 {name=p542 sig_type=std_logic lab=gc10}
C {sg13g2_inv_4.sym} 60 2320 0 0 {name=xic10 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 2320 20 2320 {lab=gc10}
C {devices/lab_pin.sym} 20 2320 0 0 {name=p543 sig_type=std_logic lab=gc10}
N 100 2320 100 2320 {lab=gc10n}
C {devices/lab_pin.sym} 100 2320 0 0 {name=p544 sig_type=std_logic lab=gc10n}
C {sg13g2_and2_1.sym} 200 2420 0 0 {name=xa10 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2400 140 2400 {lab=b10}
C {devices/lab_pin.sym} 140 2400 0 0 {name=p545 sig_type=std_logic lab=b10}
N 140 2440 140 2440 {lab=ref_36}
C {devices/lab_pin.sym} 140 2440 0 0 {name=p546 sig_type=std_logic lab=ref_36}
N 260 2420 260 2420 {lab=e10}
C {devices/lab_pin.sym} 260 2420 0 0 {name=p547 sig_type=std_logic lab=e10}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 2420 0 0 {name=mse10
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 2390 720 2390 {lab=ne10}
C {devices/lab_pin.sym} 720 2390 0 0 {name=p548 sig_type=std_logic lab=ne10}
N 680 2420 680 2420 {lab=vg}
C {devices/lab_pin.sym} 680 2420 1 0 {name=p549 sig_type=std_logic lab=vg}
N 720 2450 720 2450 {lab=vss}
C {devices/lab_pin.sym} 720 2450 0 0 {name=p550 sig_type=std_logic lab=vss}
N 720 2420 720 2420 {lab=vss}
C {devices/lab_pin.sym} 720 2420 0 0 {name=p551 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 2420 0 0 {name=mce10
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 2390 880 2390 {lab=we10}
C {devices/lab_pin.sym} 880 2390 0 0 {name=p552 sig_type=std_logic lab=we10}
N 840 2420 840 2420 {lab=vcas}
C {devices/lab_pin.sym} 840 2420 1 0 {name=p553 sig_type=std_logic lab=vcas}
N 880 2450 880 2450 {lab=ne10}
C {devices/lab_pin.sym} 880 2450 0 0 {name=p554 sig_type=std_logic lab=ne10}
N 880 2420 880 2420 {lab=vss}
C {devices/lab_pin.sym} 880 2420 0 0 {name=p555 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2380 0 0 {name=moe10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2350 1040 2350 {lab=out}
C {devices/lab_pin.sym} 1040 2350 0 0 {name=p556 sig_type=std_logic lab=out}
N 1000 2380 1000 2380 {lab=ge10}
C {devices/lab_pin.sym} 1000 2380 1 0 {name=p557 sig_type=std_logic lab=ge10}
N 1040 2410 1040 2410 {lab=we10}
C {devices/lab_pin.sym} 1040 2410 0 0 {name=p558 sig_type=std_logic lab=we10}
N 1040 2380 1040 2380 {lab=vss}
C {devices/lab_pin.sym} 1040 2380 0 0 {name=p559 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2460 0 0 {name=mde10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2430 1040 2430 {lab=dx10}
C {devices/lab_pin.sym} 1040 2430 0 0 {name=p560 sig_type=std_logic lab=dx10}
N 1000 2460 1000 2460 {lab=ge10n}
C {devices/lab_pin.sym} 1000 2460 1 0 {name=p561 sig_type=std_logic lab=ge10n}
N 1040 2490 1040 2490 {lab=we10}
C {devices/lab_pin.sym} 1040 2490 0 0 {name=p562 sig_type=std_logic lab=we10}
N 1040 2460 1040 2460 {lab=vss}
C {devices/lab_pin.sym} 1040 2460 0 0 {name=p563 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 2420 0 0 {name=xbe10 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 2420 380 2420 {lab=e10}
C {devices/lab_pin.sym} 380 2420 0 0 {name=p564 sig_type=std_logic lab=e10}
N 460 2420 460 2420 {lab=ge10}
C {devices/lab_pin.sym} 460 2420 0 0 {name=p565 sig_type=std_logic lab=ge10}
C {sg13g2_inv_4.sym} 560 2420 0 0 {name=xie10 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2420 520 2420 {lab=ge10}
C {devices/lab_pin.sym} 520 2420 0 0 {name=p566 sig_type=std_logic lab=ge10}
N 600 2420 600 2420 {lab=ge10n}
C {devices/lab_pin.sym} 600 2420 0 0 {name=p567 sig_type=std_logic lab=ge10n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 2400 0 0 {name=mn10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 2370 1200 2370 {lab=dump}
C {devices/lab_pin.sym} 1200 2370 0 0 {name=p568 sig_type=std_logic lab=dump}
N 1160 2400 1160 2400 {lab=ref_36}
C {devices/lab_pin.sym} 1160 2400 1 0 {name=p569 sig_type=std_logic lab=ref_36}
N 1200 2430 1200 2430 {lab=dx10}
C {devices/lab_pin.sym} 1200 2430 0 0 {name=p570 sig_type=std_logic lab=dx10}
N 1200 2400 1200 2400 {lab=vss}
C {devices/lab_pin.sym} 1200 2400 0 0 {name=p571 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 2460 0 0 {name=mp10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 2490 1200 2490 {lab=dump}
C {devices/lab_pin.sym} 1200 2490 0 0 {name=p572 sig_type=std_logic lab=dump}
N 1160 2460 1160 2460 {lab=ref_32}
C {devices/lab_pin.sym} 1160 2460 1 0 {name=p573 sig_type=std_logic lab=ref_32}
N 1200 2430 1200 2430 {lab=dx10}
C {devices/lab_pin.sym} 1200 2430 0 0 {name=p574 sig_type=std_logic lab=dx10}
N 1200 2460 1200 2460 {lab=vdd}
C {devices/lab_pin.sym} 1200 2460 0 0 {name=p575 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 2400 0 0 {name=mni10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 2370 1360 2370 {lab=vdd}
C {devices/lab_pin.sym} 1360 2370 0 0 {name=p576 sig_type=std_logic lab=vdd}
N 1320 2400 1320 2400 {lab=ref_32}
C {devices/lab_pin.sym} 1320 2400 1 0 {name=p577 sig_type=std_logic lab=ref_32}
N 1360 2430 1360 2430 {lab=dx10}
C {devices/lab_pin.sym} 1360 2430 0 0 {name=p578 sig_type=std_logic lab=dx10}
N 1360 2400 1360 2400 {lab=vss}
C {devices/lab_pin.sym} 1360 2400 0 0 {name=p579 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 2460 0 0 {name=mpi10
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 2490 1360 2490 {lab=vdd}
C {devices/lab_pin.sym} 1360 2490 0 0 {name=p580 sig_type=std_logic lab=vdd}
N 1320 2460 1320 2460 {lab=ref_36}
C {devices/lab_pin.sym} 1320 2460 1 0 {name=p581 sig_type=std_logic lab=ref_36}
N 1360 2430 1360 2430 {lab=dx10}
C {devices/lab_pin.sym} 1360 2430 0 0 {name=p582 sig_type=std_logic lab=dx10}
N 1360 2460 1360 2460 {lab=vdd}
C {devices/lab_pin.sym} 1360 2460 0 0 {name=p583 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2540 0 0 {name=msc11
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 2510 220 2510 {lab=nc11}
C {devices/lab_pin.sym} 220 2510 0 0 {name=p584 sig_type=std_logic lab=nc11}
N 180 2540 180 2540 {lab=vg}
C {devices/lab_pin.sym} 180 2540 1 0 {name=p585 sig_type=std_logic lab=vg}
N 220 2570 220 2570 {lab=vss}
C {devices/lab_pin.sym} 220 2570 0 0 {name=p586 sig_type=std_logic lab=vss}
N 220 2540 220 2540 {lab=vss}
C {devices/lab_pin.sym} 220 2540 0 0 {name=p587 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 2540 0 0 {name=mcc11
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 2510 380 2510 {lab=wc11}
C {devices/lab_pin.sym} 380 2510 0 0 {name=p588 sig_type=std_logic lab=wc11}
N 340 2540 340 2540 {lab=vcas}
C {devices/lab_pin.sym} 340 2540 1 0 {name=p589 sig_type=std_logic lab=vcas}
N 380 2570 380 2570 {lab=nc11}
C {devices/lab_pin.sym} 380 2570 0 0 {name=p590 sig_type=std_logic lab=nc11}
N 380 2540 380 2540 {lab=vss}
C {devices/lab_pin.sym} 380 2540 0 0 {name=p591 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2500 0 0 {name=moc11
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2470 540 2470 {lab=out}
C {devices/lab_pin.sym} 540 2470 0 0 {name=p592 sig_type=std_logic lab=out}
N 500 2500 500 2500 {lab=gc11}
C {devices/lab_pin.sym} 500 2500 1 0 {name=p593 sig_type=std_logic lab=gc11}
N 540 2530 540 2530 {lab=wc11}
C {devices/lab_pin.sym} 540 2530 0 0 {name=p594 sig_type=std_logic lab=wc11}
N 540 2500 540 2500 {lab=vss}
C {devices/lab_pin.sym} 540 2500 0 0 {name=p595 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2580 0 0 {name=mdc11
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2550 540 2550 {lab=dump}
C {devices/lab_pin.sym} 540 2550 0 0 {name=p596 sig_type=std_logic lab=dump}
N 500 2580 500 2580 {lab=gc11n}
C {devices/lab_pin.sym} 500 2580 1 0 {name=p597 sig_type=std_logic lab=gc11n}
N 540 2610 540 2610 {lab=wc11}
C {devices/lab_pin.sym} 540 2610 0 0 {name=p598 sig_type=std_logic lab=wc11}
N 540 2580 540 2580 {lab=vss}
C {devices/lab_pin.sym} 540 2580 0 0 {name=p599 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 2540 0 0 {name=xbc11 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 2540 -120 2540 {lab=b11}
C {devices/lab_pin.sym} -120 2540 0 0 {name=p600 sig_type=std_logic lab=b11}
N -40 2540 -40 2540 {lab=gc11}
C {devices/lab_pin.sym} -40 2540 0 0 {name=p601 sig_type=std_logic lab=gc11}
C {sg13g2_inv_4.sym} 60 2540 0 0 {name=xic11 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 2540 20 2540 {lab=gc11}
C {devices/lab_pin.sym} 20 2540 0 0 {name=p602 sig_type=std_logic lab=gc11}
N 100 2540 100 2540 {lab=gc11n}
C {devices/lab_pin.sym} 100 2540 0 0 {name=p603 sig_type=std_logic lab=gc11n}
C {sg13g2_and2_1.sym} 200 2640 0 0 {name=xa11 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2620 140 2620 {lab=b11}
C {devices/lab_pin.sym} 140 2620 0 0 {name=p604 sig_type=std_logic lab=b11}
N 140 2660 140 2660 {lab=ref_36}
C {devices/lab_pin.sym} 140 2660 0 0 {name=p605 sig_type=std_logic lab=ref_36}
N 260 2640 260 2640 {lab=e11}
C {devices/lab_pin.sym} 260 2640 0 0 {name=p606 sig_type=std_logic lab=e11}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 2640 0 0 {name=mse11
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 2610 720 2610 {lab=ne11}
C {devices/lab_pin.sym} 720 2610 0 0 {name=p607 sig_type=std_logic lab=ne11}
N 680 2640 680 2640 {lab=vg}
C {devices/lab_pin.sym} 680 2640 1 0 {name=p608 sig_type=std_logic lab=vg}
N 720 2670 720 2670 {lab=vss}
C {devices/lab_pin.sym} 720 2670 0 0 {name=p609 sig_type=std_logic lab=vss}
N 720 2640 720 2640 {lab=vss}
C {devices/lab_pin.sym} 720 2640 0 0 {name=p610 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 2640 0 0 {name=mce11
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 2610 880 2610 {lab=we11}
C {devices/lab_pin.sym} 880 2610 0 0 {name=p611 sig_type=std_logic lab=we11}
N 840 2640 840 2640 {lab=vcas}
C {devices/lab_pin.sym} 840 2640 1 0 {name=p612 sig_type=std_logic lab=vcas}
N 880 2670 880 2670 {lab=ne11}
C {devices/lab_pin.sym} 880 2670 0 0 {name=p613 sig_type=std_logic lab=ne11}
N 880 2640 880 2640 {lab=vss}
C {devices/lab_pin.sym} 880 2640 0 0 {name=p614 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2600 0 0 {name=moe11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2570 1040 2570 {lab=out}
C {devices/lab_pin.sym} 1040 2570 0 0 {name=p615 sig_type=std_logic lab=out}
N 1000 2600 1000 2600 {lab=ge11}
C {devices/lab_pin.sym} 1000 2600 1 0 {name=p616 sig_type=std_logic lab=ge11}
N 1040 2630 1040 2630 {lab=we11}
C {devices/lab_pin.sym} 1040 2630 0 0 {name=p617 sig_type=std_logic lab=we11}
N 1040 2600 1040 2600 {lab=vss}
C {devices/lab_pin.sym} 1040 2600 0 0 {name=p618 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2680 0 0 {name=mde11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2650 1040 2650 {lab=dx11}
C {devices/lab_pin.sym} 1040 2650 0 0 {name=p619 sig_type=std_logic lab=dx11}
N 1000 2680 1000 2680 {lab=ge11n}
C {devices/lab_pin.sym} 1000 2680 1 0 {name=p620 sig_type=std_logic lab=ge11n}
N 1040 2710 1040 2710 {lab=we11}
C {devices/lab_pin.sym} 1040 2710 0 0 {name=p621 sig_type=std_logic lab=we11}
N 1040 2680 1040 2680 {lab=vss}
C {devices/lab_pin.sym} 1040 2680 0 0 {name=p622 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 2640 0 0 {name=xbe11 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 2640 380 2640 {lab=e11}
C {devices/lab_pin.sym} 380 2640 0 0 {name=p623 sig_type=std_logic lab=e11}
N 460 2640 460 2640 {lab=ge11}
C {devices/lab_pin.sym} 460 2640 0 0 {name=p624 sig_type=std_logic lab=ge11}
C {sg13g2_inv_4.sym} 560 2640 0 0 {name=xie11 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2640 520 2640 {lab=ge11}
C {devices/lab_pin.sym} 520 2640 0 0 {name=p625 sig_type=std_logic lab=ge11}
N 600 2640 600 2640 {lab=ge11n}
C {devices/lab_pin.sym} 600 2640 0 0 {name=p626 sig_type=std_logic lab=ge11n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 2620 0 0 {name=mn11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 2590 1200 2590 {lab=dump}
C {devices/lab_pin.sym} 1200 2590 0 0 {name=p627 sig_type=std_logic lab=dump}
N 1160 2620 1160 2620 {lab=ref_36}
C {devices/lab_pin.sym} 1160 2620 1 0 {name=p628 sig_type=std_logic lab=ref_36}
N 1200 2650 1200 2650 {lab=dx11}
C {devices/lab_pin.sym} 1200 2650 0 0 {name=p629 sig_type=std_logic lab=dx11}
N 1200 2620 1200 2620 {lab=vss}
C {devices/lab_pin.sym} 1200 2620 0 0 {name=p630 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 2680 0 0 {name=mp11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 2710 1200 2710 {lab=dump}
C {devices/lab_pin.sym} 1200 2710 0 0 {name=p631 sig_type=std_logic lab=dump}
N 1160 2680 1160 2680 {lab=ref_32}
C {devices/lab_pin.sym} 1160 2680 1 0 {name=p632 sig_type=std_logic lab=ref_32}
N 1200 2650 1200 2650 {lab=dx11}
C {devices/lab_pin.sym} 1200 2650 0 0 {name=p633 sig_type=std_logic lab=dx11}
N 1200 2680 1200 2680 {lab=vdd}
C {devices/lab_pin.sym} 1200 2680 0 0 {name=p634 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 2620 0 0 {name=mni11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 2590 1360 2590 {lab=vdd}
C {devices/lab_pin.sym} 1360 2590 0 0 {name=p635 sig_type=std_logic lab=vdd}
N 1320 2620 1320 2620 {lab=ref_32}
C {devices/lab_pin.sym} 1320 2620 1 0 {name=p636 sig_type=std_logic lab=ref_32}
N 1360 2650 1360 2650 {lab=dx11}
C {devices/lab_pin.sym} 1360 2650 0 0 {name=p637 sig_type=std_logic lab=dx11}
N 1360 2620 1360 2620 {lab=vss}
C {devices/lab_pin.sym} 1360 2620 0 0 {name=p638 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 2680 0 0 {name=mpi11
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 2710 1360 2710 {lab=vdd}
C {devices/lab_pin.sym} 1360 2710 0 0 {name=p639 sig_type=std_logic lab=vdd}
N 1320 2680 1320 2680 {lab=ref_36}
C {devices/lab_pin.sym} 1320 2680 1 0 {name=p640 sig_type=std_logic lab=ref_36}
N 1360 2650 1360 2650 {lab=dx11}
C {devices/lab_pin.sym} 1360 2650 0 0 {name=p641 sig_type=std_logic lab=dx11}
N 1360 2680 1360 2680 {lab=vdd}
C {devices/lab_pin.sym} 1360 2680 0 0 {name=p642 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2760 0 0 {name=msc12
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 2730 220 2730 {lab=nc12}
C {devices/lab_pin.sym} 220 2730 0 0 {name=p643 sig_type=std_logic lab=nc12}
N 180 2760 180 2760 {lab=vg}
C {devices/lab_pin.sym} 180 2760 1 0 {name=p644 sig_type=std_logic lab=vg}
N 220 2790 220 2790 {lab=vss}
C {devices/lab_pin.sym} 220 2790 0 0 {name=p645 sig_type=std_logic lab=vss}
N 220 2760 220 2760 {lab=vss}
C {devices/lab_pin.sym} 220 2760 0 0 {name=p646 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 2760 0 0 {name=mcc12
w=8u
l=8u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 2730 380 2730 {lab=wc12}
C {devices/lab_pin.sym} 380 2730 0 0 {name=p647 sig_type=std_logic lab=wc12}
N 340 2760 340 2760 {lab=vcas}
C {devices/lab_pin.sym} 340 2760 1 0 {name=p648 sig_type=std_logic lab=vcas}
N 380 2790 380 2790 {lab=nc12}
C {devices/lab_pin.sym} 380 2790 0 0 {name=p649 sig_type=std_logic lab=nc12}
N 380 2760 380 2760 {lab=vss}
C {devices/lab_pin.sym} 380 2760 0 0 {name=p650 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2720 0 0 {name=moc12
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2690 540 2690 {lab=out}
C {devices/lab_pin.sym} 540 2690 0 0 {name=p651 sig_type=std_logic lab=out}
N 500 2720 500 2720 {lab=gc12}
C {devices/lab_pin.sym} 500 2720 1 0 {name=p652 sig_type=std_logic lab=gc12}
N 540 2750 540 2750 {lab=wc12}
C {devices/lab_pin.sym} 540 2750 0 0 {name=p653 sig_type=std_logic lab=wc12}
N 540 2720 540 2720 {lab=vss}
C {devices/lab_pin.sym} 540 2720 0 0 {name=p654 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2800 0 0 {name=mdc12
w=8u
l=0.5u
ng=1
m=5
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2770 540 2770 {lab=dump}
C {devices/lab_pin.sym} 540 2770 0 0 {name=p655 sig_type=std_logic lab=dump}
N 500 2800 500 2800 {lab=gc12n}
C {devices/lab_pin.sym} 500 2800 1 0 {name=p656 sig_type=std_logic lab=gc12n}
N 540 2830 540 2830 {lab=wc12}
C {devices/lab_pin.sym} 540 2830 0 0 {name=p657 sig_type=std_logic lab=wc12}
N 540 2800 540 2800 {lab=vss}
C {devices/lab_pin.sym} 540 2800 0 0 {name=p658 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 2760 0 0 {name=xbc12 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 2760 -120 2760 {lab=b12}
C {devices/lab_pin.sym} -120 2760 0 0 {name=p659 sig_type=std_logic lab=b12}
N -40 2760 -40 2760 {lab=gc12}
C {devices/lab_pin.sym} -40 2760 0 0 {name=p660 sig_type=std_logic lab=gc12}
C {sg13g2_inv_4.sym} 60 2760 0 0 {name=xic12 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 2760 20 2760 {lab=gc12}
C {devices/lab_pin.sym} 20 2760 0 0 {name=p661 sig_type=std_logic lab=gc12}
N 100 2760 100 2760 {lab=gc12n}
C {devices/lab_pin.sym} 100 2760 0 0 {name=p662 sig_type=std_logic lab=gc12n}
C {sg13g2_and2_1.sym} 200 2860 0 0 {name=xa12 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 2840 140 2840 {lab=b12}
C {devices/lab_pin.sym} 140 2840 0 0 {name=p663 sig_type=std_logic lab=b12}
N 140 2880 140 2880 {lab=ref_36}
C {devices/lab_pin.sym} 140 2880 0 0 {name=p664 sig_type=std_logic lab=ref_36}
N 260 2860 260 2860 {lab=e12}
C {devices/lab_pin.sym} 260 2860 0 0 {name=p665 sig_type=std_logic lab=e12}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 2860 0 0 {name=mse12
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 2830 720 2830 {lab=ne12}
C {devices/lab_pin.sym} 720 2830 0 0 {name=p666 sig_type=std_logic lab=ne12}
N 680 2860 680 2860 {lab=vg}
C {devices/lab_pin.sym} 680 2860 1 0 {name=p667 sig_type=std_logic lab=vg}
N 720 2890 720 2890 {lab=vss}
C {devices/lab_pin.sym} 720 2890 0 0 {name=p668 sig_type=std_logic lab=vss}
N 720 2860 720 2860 {lab=vss}
C {devices/lab_pin.sym} 720 2860 0 0 {name=p669 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 2860 0 0 {name=mce12
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 2830 880 2830 {lab=we12}
C {devices/lab_pin.sym} 880 2830 0 0 {name=p670 sig_type=std_logic lab=we12}
N 840 2860 840 2860 {lab=vcas}
C {devices/lab_pin.sym} 840 2860 1 0 {name=p671 sig_type=std_logic lab=vcas}
N 880 2890 880 2890 {lab=ne12}
C {devices/lab_pin.sym} 880 2890 0 0 {name=p672 sig_type=std_logic lab=ne12}
N 880 2860 880 2860 {lab=vss}
C {devices/lab_pin.sym} 880 2860 0 0 {name=p673 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2820 0 0 {name=moe12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2790 1040 2790 {lab=out}
C {devices/lab_pin.sym} 1040 2790 0 0 {name=p674 sig_type=std_logic lab=out}
N 1000 2820 1000 2820 {lab=ge12}
C {devices/lab_pin.sym} 1000 2820 1 0 {name=p675 sig_type=std_logic lab=ge12}
N 1040 2850 1040 2850 {lab=we12}
C {devices/lab_pin.sym} 1040 2850 0 0 {name=p676 sig_type=std_logic lab=we12}
N 1040 2820 1040 2820 {lab=vss}
C {devices/lab_pin.sym} 1040 2820 0 0 {name=p677 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 2900 0 0 {name=mde12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 2870 1040 2870 {lab=dx12}
C {devices/lab_pin.sym} 1040 2870 0 0 {name=p678 sig_type=std_logic lab=dx12}
N 1000 2900 1000 2900 {lab=ge12n}
C {devices/lab_pin.sym} 1000 2900 1 0 {name=p679 sig_type=std_logic lab=ge12n}
N 1040 2930 1040 2930 {lab=we12}
C {devices/lab_pin.sym} 1040 2930 0 0 {name=p680 sig_type=std_logic lab=we12}
N 1040 2900 1040 2900 {lab=vss}
C {devices/lab_pin.sym} 1040 2900 0 0 {name=p681 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 2860 0 0 {name=xbe12 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 2860 380 2860 {lab=e12}
C {devices/lab_pin.sym} 380 2860 0 0 {name=p682 sig_type=std_logic lab=e12}
N 460 2860 460 2860 {lab=ge12}
C {devices/lab_pin.sym} 460 2860 0 0 {name=p683 sig_type=std_logic lab=ge12}
C {sg13g2_inv_4.sym} 560 2860 0 0 {name=xie12 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 2860 520 2860 {lab=ge12}
C {devices/lab_pin.sym} 520 2860 0 0 {name=p684 sig_type=std_logic lab=ge12}
N 600 2860 600 2860 {lab=ge12n}
C {devices/lab_pin.sym} 600 2860 0 0 {name=p685 sig_type=std_logic lab=ge12n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 2840 0 0 {name=mn12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 2810 1200 2810 {lab=dump}
C {devices/lab_pin.sym} 1200 2810 0 0 {name=p686 sig_type=std_logic lab=dump}
N 1160 2840 1160 2840 {lab=ref_36}
C {devices/lab_pin.sym} 1160 2840 1 0 {name=p687 sig_type=std_logic lab=ref_36}
N 1200 2870 1200 2870 {lab=dx12}
C {devices/lab_pin.sym} 1200 2870 0 0 {name=p688 sig_type=std_logic lab=dx12}
N 1200 2840 1200 2840 {lab=vss}
C {devices/lab_pin.sym} 1200 2840 0 0 {name=p689 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 2900 0 0 {name=mp12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 2930 1200 2930 {lab=dump}
C {devices/lab_pin.sym} 1200 2930 0 0 {name=p690 sig_type=std_logic lab=dump}
N 1160 2900 1160 2900 {lab=ref_32}
C {devices/lab_pin.sym} 1160 2900 1 0 {name=p691 sig_type=std_logic lab=ref_32}
N 1200 2870 1200 2870 {lab=dx12}
C {devices/lab_pin.sym} 1200 2870 0 0 {name=p692 sig_type=std_logic lab=dx12}
N 1200 2900 1200 2900 {lab=vdd}
C {devices/lab_pin.sym} 1200 2900 0 0 {name=p693 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 2840 0 0 {name=mni12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 2810 1360 2810 {lab=vdd}
C {devices/lab_pin.sym} 1360 2810 0 0 {name=p694 sig_type=std_logic lab=vdd}
N 1320 2840 1320 2840 {lab=ref_32}
C {devices/lab_pin.sym} 1320 2840 1 0 {name=p695 sig_type=std_logic lab=ref_32}
N 1360 2870 1360 2870 {lab=dx12}
C {devices/lab_pin.sym} 1360 2870 0 0 {name=p696 sig_type=std_logic lab=dx12}
N 1360 2840 1360 2840 {lab=vss}
C {devices/lab_pin.sym} 1360 2840 0 0 {name=p697 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 2900 0 0 {name=mpi12
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 2930 1360 2930 {lab=vdd}
C {devices/lab_pin.sym} 1360 2930 0 0 {name=p698 sig_type=std_logic lab=vdd}
N 1320 2900 1320 2900 {lab=ref_36}
C {devices/lab_pin.sym} 1320 2900 1 0 {name=p699 sig_type=std_logic lab=ref_36}
N 1360 2870 1360 2870 {lab=dx12}
C {devices/lab_pin.sym} 1360 2870 0 0 {name=p700 sig_type=std_logic lab=dx12}
N 1360 2900 1360 2900 {lab=vdd}
C {devices/lab_pin.sym} 1360 2900 0 0 {name=p701 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2980 0 0 {name=msc13
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 2950 220 2950 {lab=nc13}
C {devices/lab_pin.sym} 220 2950 0 0 {name=p702 sig_type=std_logic lab=nc13}
N 180 2980 180 2980 {lab=vg}
C {devices/lab_pin.sym} 180 2980 1 0 {name=p703 sig_type=std_logic lab=vg}
N 220 3010 220 3010 {lab=vss}
C {devices/lab_pin.sym} 220 3010 0 0 {name=p704 sig_type=std_logic lab=vss}
N 220 2980 220 2980 {lab=vss}
C {devices/lab_pin.sym} 220 2980 0 0 {name=p705 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 2980 0 0 {name=mcc13
w=8u
l=8u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 2950 380 2950 {lab=wc13}
C {devices/lab_pin.sym} 380 2950 0 0 {name=p706 sig_type=std_logic lab=wc13}
N 340 2980 340 2980 {lab=vcas}
C {devices/lab_pin.sym} 340 2980 1 0 {name=p707 sig_type=std_logic lab=vcas}
N 380 3010 380 3010 {lab=nc13}
C {devices/lab_pin.sym} 380 3010 0 0 {name=p708 sig_type=std_logic lab=nc13}
N 380 2980 380 2980 {lab=vss}
C {devices/lab_pin.sym} 380 2980 0 0 {name=p709 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 2940 0 0 {name=moc13
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2910 540 2910 {lab=out}
C {devices/lab_pin.sym} 540 2910 0 0 {name=p710 sig_type=std_logic lab=out}
N 500 2940 500 2940 {lab=gc13}
C {devices/lab_pin.sym} 500 2940 1 0 {name=p711 sig_type=std_logic lab=gc13}
N 540 2970 540 2970 {lab=wc13}
C {devices/lab_pin.sym} 540 2970 0 0 {name=p712 sig_type=std_logic lab=wc13}
N 540 2940 540 2940 {lab=vss}
C {devices/lab_pin.sym} 540 2940 0 0 {name=p713 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3020 0 0 {name=mdc13
w=8u
l=0.5u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 2990 540 2990 {lab=dump}
C {devices/lab_pin.sym} 540 2990 0 0 {name=p714 sig_type=std_logic lab=dump}
N 500 3020 500 3020 {lab=gc13n}
C {devices/lab_pin.sym} 500 3020 1 0 {name=p715 sig_type=std_logic lab=gc13n}
N 540 3050 540 3050 {lab=wc13}
C {devices/lab_pin.sym} 540 3050 0 0 {name=p716 sig_type=std_logic lab=wc13}
N 540 3020 540 3020 {lab=vss}
C {devices/lab_pin.sym} 540 3020 0 0 {name=p717 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 2980 0 0 {name=xbc13 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 2980 -120 2980 {lab=b13}
C {devices/lab_pin.sym} -120 2980 0 0 {name=p718 sig_type=std_logic lab=b13}
N -40 2980 -40 2980 {lab=gc13}
C {devices/lab_pin.sym} -40 2980 0 0 {name=p719 sig_type=std_logic lab=gc13}
C {sg13g2_inv_4.sym} 60 2980 0 0 {name=xic13 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 2980 20 2980 {lab=gc13}
C {devices/lab_pin.sym} 20 2980 0 0 {name=p720 sig_type=std_logic lab=gc13}
N 100 2980 100 2980 {lab=gc13n}
C {devices/lab_pin.sym} 100 2980 0 0 {name=p721 sig_type=std_logic lab=gc13n}
C {sg13g2_and2_1.sym} 200 3080 0 0 {name=xa13 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3060 140 3060 {lab=b13}
C {devices/lab_pin.sym} 140 3060 0 0 {name=p722 sig_type=std_logic lab=b13}
N 140 3100 140 3100 {lab=ref_36}
C {devices/lab_pin.sym} 140 3100 0 0 {name=p723 sig_type=std_logic lab=ref_36}
N 260 3080 260 3080 {lab=e13}
C {devices/lab_pin.sym} 260 3080 0 0 {name=p724 sig_type=std_logic lab=e13}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 3080 0 0 {name=mse13
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 3050 720 3050 {lab=ne13}
C {devices/lab_pin.sym} 720 3050 0 0 {name=p725 sig_type=std_logic lab=ne13}
N 680 3080 680 3080 {lab=vg}
C {devices/lab_pin.sym} 680 3080 1 0 {name=p726 sig_type=std_logic lab=vg}
N 720 3110 720 3110 {lab=vss}
C {devices/lab_pin.sym} 720 3110 0 0 {name=p727 sig_type=std_logic lab=vss}
N 720 3080 720 3080 {lab=vss}
C {devices/lab_pin.sym} 720 3080 0 0 {name=p728 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 3080 0 0 {name=mce13
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 3050 880 3050 {lab=we13}
C {devices/lab_pin.sym} 880 3050 0 0 {name=p729 sig_type=std_logic lab=we13}
N 840 3080 840 3080 {lab=vcas}
C {devices/lab_pin.sym} 840 3080 1 0 {name=p730 sig_type=std_logic lab=vcas}
N 880 3110 880 3110 {lab=ne13}
C {devices/lab_pin.sym} 880 3110 0 0 {name=p731 sig_type=std_logic lab=ne13}
N 880 3080 880 3080 {lab=vss}
C {devices/lab_pin.sym} 880 3080 0 0 {name=p732 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3040 0 0 {name=moe13
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3010 1040 3010 {lab=out}
C {devices/lab_pin.sym} 1040 3010 0 0 {name=p733 sig_type=std_logic lab=out}
N 1000 3040 1000 3040 {lab=ge13}
C {devices/lab_pin.sym} 1000 3040 1 0 {name=p734 sig_type=std_logic lab=ge13}
N 1040 3070 1040 3070 {lab=we13}
C {devices/lab_pin.sym} 1040 3070 0 0 {name=p735 sig_type=std_logic lab=we13}
N 1040 3040 1040 3040 {lab=vss}
C {devices/lab_pin.sym} 1040 3040 0 0 {name=p736 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3120 0 0 {name=mde13
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3090 1040 3090 {lab=dx13}
C {devices/lab_pin.sym} 1040 3090 0 0 {name=p737 sig_type=std_logic lab=dx13}
N 1000 3120 1000 3120 {lab=ge13n}
C {devices/lab_pin.sym} 1000 3120 1 0 {name=p738 sig_type=std_logic lab=ge13n}
N 1040 3150 1040 3150 {lab=we13}
C {devices/lab_pin.sym} 1040 3150 0 0 {name=p739 sig_type=std_logic lab=we13}
N 1040 3120 1040 3120 {lab=vss}
C {devices/lab_pin.sym} 1040 3120 0 0 {name=p740 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 3080 0 0 {name=xbe13 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 3080 380 3080 {lab=e13}
C {devices/lab_pin.sym} 380 3080 0 0 {name=p741 sig_type=std_logic lab=e13}
N 460 3080 460 3080 {lab=ge13}
C {devices/lab_pin.sym} 460 3080 0 0 {name=p742 sig_type=std_logic lab=ge13}
C {sg13g2_inv_4.sym} 560 3080 0 0 {name=xie13 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3080 520 3080 {lab=ge13}
C {devices/lab_pin.sym} 520 3080 0 0 {name=p743 sig_type=std_logic lab=ge13}
N 600 3080 600 3080 {lab=ge13n}
C {devices/lab_pin.sym} 600 3080 0 0 {name=p744 sig_type=std_logic lab=ge13n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 3060 0 0 {name=mn13
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 3030 1200 3030 {lab=dump}
C {devices/lab_pin.sym} 1200 3030 0 0 {name=p745 sig_type=std_logic lab=dump}
N 1160 3060 1160 3060 {lab=ref_36}
C {devices/lab_pin.sym} 1160 3060 1 0 {name=p746 sig_type=std_logic lab=ref_36}
N 1200 3090 1200 3090 {lab=dx13}
C {devices/lab_pin.sym} 1200 3090 0 0 {name=p747 sig_type=std_logic lab=dx13}
N 1200 3060 1200 3060 {lab=vss}
C {devices/lab_pin.sym} 1200 3060 0 0 {name=p748 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 3120 0 0 {name=mp13
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 3150 1200 3150 {lab=dump}
C {devices/lab_pin.sym} 1200 3150 0 0 {name=p749 sig_type=std_logic lab=dump}
N 1160 3120 1160 3120 {lab=ref_32}
C {devices/lab_pin.sym} 1160 3120 1 0 {name=p750 sig_type=std_logic lab=ref_32}
N 1200 3090 1200 3090 {lab=dx13}
C {devices/lab_pin.sym} 1200 3090 0 0 {name=p751 sig_type=std_logic lab=dx13}
N 1200 3120 1200 3120 {lab=vdd}
C {devices/lab_pin.sym} 1200 3120 0 0 {name=p752 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 3060 0 0 {name=mni13
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 3030 1360 3030 {lab=vdd}
C {devices/lab_pin.sym} 1360 3030 0 0 {name=p753 sig_type=std_logic lab=vdd}
N 1320 3060 1320 3060 {lab=ref_32}
C {devices/lab_pin.sym} 1320 3060 1 0 {name=p754 sig_type=std_logic lab=ref_32}
N 1360 3090 1360 3090 {lab=dx13}
C {devices/lab_pin.sym} 1360 3090 0 0 {name=p755 sig_type=std_logic lab=dx13}
N 1360 3060 1360 3060 {lab=vss}
C {devices/lab_pin.sym} 1360 3060 0 0 {name=p756 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 3120 0 0 {name=mpi13
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 3150 1360 3150 {lab=vdd}
C {devices/lab_pin.sym} 1360 3150 0 0 {name=p757 sig_type=std_logic lab=vdd}
N 1320 3120 1320 3120 {lab=ref_36}
C {devices/lab_pin.sym} 1320 3120 1 0 {name=p758 sig_type=std_logic lab=ref_36}
N 1360 3090 1360 3090 {lab=dx13}
C {devices/lab_pin.sym} 1360 3090 0 0 {name=p759 sig_type=std_logic lab=dx13}
N 1360 3120 1360 3120 {lab=vdd}
C {devices/lab_pin.sym} 1360 3120 0 0 {name=p760 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3200 0 0 {name=msc14
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 3170 220 3170 {lab=nc14}
C {devices/lab_pin.sym} 220 3170 0 0 {name=p761 sig_type=std_logic lab=nc14}
N 180 3200 180 3200 {lab=vg}
C {devices/lab_pin.sym} 180 3200 1 0 {name=p762 sig_type=std_logic lab=vg}
N 220 3230 220 3230 {lab=vss}
C {devices/lab_pin.sym} 220 3230 0 0 {name=p763 sig_type=std_logic lab=vss}
N 220 3200 220 3200 {lab=vss}
C {devices/lab_pin.sym} 220 3200 0 0 {name=p764 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 3200 0 0 {name=mcc14
w=8u
l=8u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 3170 380 3170 {lab=wc14}
C {devices/lab_pin.sym} 380 3170 0 0 {name=p765 sig_type=std_logic lab=wc14}
N 340 3200 340 3200 {lab=vcas}
C {devices/lab_pin.sym} 340 3200 1 0 {name=p766 sig_type=std_logic lab=vcas}
N 380 3230 380 3230 {lab=nc14}
C {devices/lab_pin.sym} 380 3230 0 0 {name=p767 sig_type=std_logic lab=nc14}
N 380 3200 380 3200 {lab=vss}
C {devices/lab_pin.sym} 380 3200 0 0 {name=p768 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3160 0 0 {name=moc14
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3130 540 3130 {lab=out}
C {devices/lab_pin.sym} 540 3130 0 0 {name=p769 sig_type=std_logic lab=out}
N 500 3160 500 3160 {lab=gc14}
C {devices/lab_pin.sym} 500 3160 1 0 {name=p770 sig_type=std_logic lab=gc14}
N 540 3190 540 3190 {lab=wc14}
C {devices/lab_pin.sym} 540 3190 0 0 {name=p771 sig_type=std_logic lab=wc14}
N 540 3160 540 3160 {lab=vss}
C {devices/lab_pin.sym} 540 3160 0 0 {name=p772 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3240 0 0 {name=mdc14
w=8u
l=0.5u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3210 540 3210 {lab=dump}
C {devices/lab_pin.sym} 540 3210 0 0 {name=p773 sig_type=std_logic lab=dump}
N 500 3240 500 3240 {lab=gc14n}
C {devices/lab_pin.sym} 500 3240 1 0 {name=p774 sig_type=std_logic lab=gc14n}
N 540 3270 540 3270 {lab=wc14}
C {devices/lab_pin.sym} 540 3270 0 0 {name=p775 sig_type=std_logic lab=wc14}
N 540 3240 540 3240 {lab=vss}
C {devices/lab_pin.sym} 540 3240 0 0 {name=p776 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 3200 0 0 {name=xbc14 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 3200 -120 3200 {lab=b14}
C {devices/lab_pin.sym} -120 3200 0 0 {name=p777 sig_type=std_logic lab=b14}
N -40 3200 -40 3200 {lab=gc14}
C {devices/lab_pin.sym} -40 3200 0 0 {name=p778 sig_type=std_logic lab=gc14}
C {sg13g2_inv_4.sym} 60 3200 0 0 {name=xic14 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 3200 20 3200 {lab=gc14}
C {devices/lab_pin.sym} 20 3200 0 0 {name=p779 sig_type=std_logic lab=gc14}
N 100 3200 100 3200 {lab=gc14n}
C {devices/lab_pin.sym} 100 3200 0 0 {name=p780 sig_type=std_logic lab=gc14n}
C {sg13g2_and2_1.sym} 200 3300 0 0 {name=xa14 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3280 140 3280 {lab=b14}
C {devices/lab_pin.sym} 140 3280 0 0 {name=p781 sig_type=std_logic lab=b14}
N 140 3320 140 3320 {lab=ref_36}
C {devices/lab_pin.sym} 140 3320 0 0 {name=p782 sig_type=std_logic lab=ref_36}
N 260 3300 260 3300 {lab=e14}
C {devices/lab_pin.sym} 260 3300 0 0 {name=p783 sig_type=std_logic lab=e14}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 3300 0 0 {name=mse14
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 3270 720 3270 {lab=ne14}
C {devices/lab_pin.sym} 720 3270 0 0 {name=p784 sig_type=std_logic lab=ne14}
N 680 3300 680 3300 {lab=vg}
C {devices/lab_pin.sym} 680 3300 1 0 {name=p785 sig_type=std_logic lab=vg}
N 720 3330 720 3330 {lab=vss}
C {devices/lab_pin.sym} 720 3330 0 0 {name=p786 sig_type=std_logic lab=vss}
N 720 3300 720 3300 {lab=vss}
C {devices/lab_pin.sym} 720 3300 0 0 {name=p787 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 3300 0 0 {name=mce14
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 3270 880 3270 {lab=we14}
C {devices/lab_pin.sym} 880 3270 0 0 {name=p788 sig_type=std_logic lab=we14}
N 840 3300 840 3300 {lab=vcas}
C {devices/lab_pin.sym} 840 3300 1 0 {name=p789 sig_type=std_logic lab=vcas}
N 880 3330 880 3330 {lab=ne14}
C {devices/lab_pin.sym} 880 3330 0 0 {name=p790 sig_type=std_logic lab=ne14}
N 880 3300 880 3300 {lab=vss}
C {devices/lab_pin.sym} 880 3300 0 0 {name=p791 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3260 0 0 {name=moe14
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3230 1040 3230 {lab=out}
C {devices/lab_pin.sym} 1040 3230 0 0 {name=p792 sig_type=std_logic lab=out}
N 1000 3260 1000 3260 {lab=ge14}
C {devices/lab_pin.sym} 1000 3260 1 0 {name=p793 sig_type=std_logic lab=ge14}
N 1040 3290 1040 3290 {lab=we14}
C {devices/lab_pin.sym} 1040 3290 0 0 {name=p794 sig_type=std_logic lab=we14}
N 1040 3260 1040 3260 {lab=vss}
C {devices/lab_pin.sym} 1040 3260 0 0 {name=p795 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3340 0 0 {name=mde14
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3310 1040 3310 {lab=dx14}
C {devices/lab_pin.sym} 1040 3310 0 0 {name=p796 sig_type=std_logic lab=dx14}
N 1000 3340 1000 3340 {lab=ge14n}
C {devices/lab_pin.sym} 1000 3340 1 0 {name=p797 sig_type=std_logic lab=ge14n}
N 1040 3370 1040 3370 {lab=we14}
C {devices/lab_pin.sym} 1040 3370 0 0 {name=p798 sig_type=std_logic lab=we14}
N 1040 3340 1040 3340 {lab=vss}
C {devices/lab_pin.sym} 1040 3340 0 0 {name=p799 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 3300 0 0 {name=xbe14 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 3300 380 3300 {lab=e14}
C {devices/lab_pin.sym} 380 3300 0 0 {name=p800 sig_type=std_logic lab=e14}
N 460 3300 460 3300 {lab=ge14}
C {devices/lab_pin.sym} 460 3300 0 0 {name=p801 sig_type=std_logic lab=ge14}
C {sg13g2_inv_4.sym} 560 3300 0 0 {name=xie14 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3300 520 3300 {lab=ge14}
C {devices/lab_pin.sym} 520 3300 0 0 {name=p802 sig_type=std_logic lab=ge14}
N 600 3300 600 3300 {lab=ge14n}
C {devices/lab_pin.sym} 600 3300 0 0 {name=p803 sig_type=std_logic lab=ge14n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 3280 0 0 {name=mn14
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 3250 1200 3250 {lab=dump}
C {devices/lab_pin.sym} 1200 3250 0 0 {name=p804 sig_type=std_logic lab=dump}
N 1160 3280 1160 3280 {lab=ref_36}
C {devices/lab_pin.sym} 1160 3280 1 0 {name=p805 sig_type=std_logic lab=ref_36}
N 1200 3310 1200 3310 {lab=dx14}
C {devices/lab_pin.sym} 1200 3310 0 0 {name=p806 sig_type=std_logic lab=dx14}
N 1200 3280 1200 3280 {lab=vss}
C {devices/lab_pin.sym} 1200 3280 0 0 {name=p807 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 3340 0 0 {name=mp14
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 3370 1200 3370 {lab=dump}
C {devices/lab_pin.sym} 1200 3370 0 0 {name=p808 sig_type=std_logic lab=dump}
N 1160 3340 1160 3340 {lab=ref_32}
C {devices/lab_pin.sym} 1160 3340 1 0 {name=p809 sig_type=std_logic lab=ref_32}
N 1200 3310 1200 3310 {lab=dx14}
C {devices/lab_pin.sym} 1200 3310 0 0 {name=p810 sig_type=std_logic lab=dx14}
N 1200 3340 1200 3340 {lab=vdd}
C {devices/lab_pin.sym} 1200 3340 0 0 {name=p811 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 3280 0 0 {name=mni14
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 3250 1360 3250 {lab=vdd}
C {devices/lab_pin.sym} 1360 3250 0 0 {name=p812 sig_type=std_logic lab=vdd}
N 1320 3280 1320 3280 {lab=ref_32}
C {devices/lab_pin.sym} 1320 3280 1 0 {name=p813 sig_type=std_logic lab=ref_32}
N 1360 3310 1360 3310 {lab=dx14}
C {devices/lab_pin.sym} 1360 3310 0 0 {name=p814 sig_type=std_logic lab=dx14}
N 1360 3280 1360 3280 {lab=vss}
C {devices/lab_pin.sym} 1360 3280 0 0 {name=p815 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 3340 0 0 {name=mpi14
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 3370 1360 3370 {lab=vdd}
C {devices/lab_pin.sym} 1360 3370 0 0 {name=p816 sig_type=std_logic lab=vdd}
N 1320 3340 1320 3340 {lab=ref_36}
C {devices/lab_pin.sym} 1320 3340 1 0 {name=p817 sig_type=std_logic lab=ref_36}
N 1360 3310 1360 3310 {lab=dx14}
C {devices/lab_pin.sym} 1360 3310 0 0 {name=p818 sig_type=std_logic lab=dx14}
N 1360 3340 1360 3340 {lab=vdd}
C {devices/lab_pin.sym} 1360 3340 0 0 {name=p819 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3420 0 0 {name=msc15
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 3390 220 3390 {lab=nc15}
C {devices/lab_pin.sym} 220 3390 0 0 {name=p820 sig_type=std_logic lab=nc15}
N 180 3420 180 3420 {lab=vg}
C {devices/lab_pin.sym} 180 3420 1 0 {name=p821 sig_type=std_logic lab=vg}
N 220 3450 220 3450 {lab=vss}
C {devices/lab_pin.sym} 220 3450 0 0 {name=p822 sig_type=std_logic lab=vss}
N 220 3420 220 3420 {lab=vss}
C {devices/lab_pin.sym} 220 3420 0 0 {name=p823 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 3420 0 0 {name=mcc15
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 3390 380 3390 {lab=wc15}
C {devices/lab_pin.sym} 380 3390 0 0 {name=p824 sig_type=std_logic lab=wc15}
N 340 3420 340 3420 {lab=vcas}
C {devices/lab_pin.sym} 340 3420 1 0 {name=p825 sig_type=std_logic lab=vcas}
N 380 3450 380 3450 {lab=nc15}
C {devices/lab_pin.sym} 380 3450 0 0 {name=p826 sig_type=std_logic lab=nc15}
N 380 3420 380 3420 {lab=vss}
C {devices/lab_pin.sym} 380 3420 0 0 {name=p827 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3380 0 0 {name=moc15
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3350 540 3350 {lab=out}
C {devices/lab_pin.sym} 540 3350 0 0 {name=p828 sig_type=std_logic lab=out}
N 500 3380 500 3380 {lab=gc15}
C {devices/lab_pin.sym} 500 3380 1 0 {name=p829 sig_type=std_logic lab=gc15}
N 540 3410 540 3410 {lab=wc15}
C {devices/lab_pin.sym} 540 3410 0 0 {name=p830 sig_type=std_logic lab=wc15}
N 540 3380 540 3380 {lab=vss}
C {devices/lab_pin.sym} 540 3380 0 0 {name=p831 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3460 0 0 {name=mdc15
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3430 540 3430 {lab=dump}
C {devices/lab_pin.sym} 540 3430 0 0 {name=p832 sig_type=std_logic lab=dump}
N 500 3460 500 3460 {lab=gc15n}
C {devices/lab_pin.sym} 500 3460 1 0 {name=p833 sig_type=std_logic lab=gc15n}
N 540 3490 540 3490 {lab=wc15}
C {devices/lab_pin.sym} 540 3490 0 0 {name=p834 sig_type=std_logic lab=wc15}
N 540 3460 540 3460 {lab=vss}
C {devices/lab_pin.sym} 540 3460 0 0 {name=p835 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 3420 0 0 {name=xbc15 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 3420 -120 3420 {lab=b15}
C {devices/lab_pin.sym} -120 3420 0 0 {name=p836 sig_type=std_logic lab=b15}
N -40 3420 -40 3420 {lab=gc15}
C {devices/lab_pin.sym} -40 3420 0 0 {name=p837 sig_type=std_logic lab=gc15}
C {sg13g2_inv_4.sym} 60 3420 0 0 {name=xic15 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 3420 20 3420 {lab=gc15}
C {devices/lab_pin.sym} 20 3420 0 0 {name=p838 sig_type=std_logic lab=gc15}
N 100 3420 100 3420 {lab=gc15n}
C {devices/lab_pin.sym} 100 3420 0 0 {name=p839 sig_type=std_logic lab=gc15n}
C {sg13g2_and2_1.sym} 200 3520 0 0 {name=xa15 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3500 140 3500 {lab=b15}
C {devices/lab_pin.sym} 140 3500 0 0 {name=p840 sig_type=std_logic lab=b15}
N 140 3540 140 3540 {lab=ref_36}
C {devices/lab_pin.sym} 140 3540 0 0 {name=p841 sig_type=std_logic lab=ref_36}
N 260 3520 260 3520 {lab=e15}
C {devices/lab_pin.sym} 260 3520 0 0 {name=p842 sig_type=std_logic lab=e15}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 3520 0 0 {name=mse15
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 3490 720 3490 {lab=ne15}
C {devices/lab_pin.sym} 720 3490 0 0 {name=p843 sig_type=std_logic lab=ne15}
N 680 3520 680 3520 {lab=vg}
C {devices/lab_pin.sym} 680 3520 1 0 {name=p844 sig_type=std_logic lab=vg}
N 720 3550 720 3550 {lab=vss}
C {devices/lab_pin.sym} 720 3550 0 0 {name=p845 sig_type=std_logic lab=vss}
N 720 3520 720 3520 {lab=vss}
C {devices/lab_pin.sym} 720 3520 0 0 {name=p846 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 3520 0 0 {name=mce15
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 3490 880 3490 {lab=we15}
C {devices/lab_pin.sym} 880 3490 0 0 {name=p847 sig_type=std_logic lab=we15}
N 840 3520 840 3520 {lab=vcas}
C {devices/lab_pin.sym} 840 3520 1 0 {name=p848 sig_type=std_logic lab=vcas}
N 880 3550 880 3550 {lab=ne15}
C {devices/lab_pin.sym} 880 3550 0 0 {name=p849 sig_type=std_logic lab=ne15}
N 880 3520 880 3520 {lab=vss}
C {devices/lab_pin.sym} 880 3520 0 0 {name=p850 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3480 0 0 {name=moe15
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3450 1040 3450 {lab=out}
C {devices/lab_pin.sym} 1040 3450 0 0 {name=p851 sig_type=std_logic lab=out}
N 1000 3480 1000 3480 {lab=ge15}
C {devices/lab_pin.sym} 1000 3480 1 0 {name=p852 sig_type=std_logic lab=ge15}
N 1040 3510 1040 3510 {lab=we15}
C {devices/lab_pin.sym} 1040 3510 0 0 {name=p853 sig_type=std_logic lab=we15}
N 1040 3480 1040 3480 {lab=vss}
C {devices/lab_pin.sym} 1040 3480 0 0 {name=p854 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3560 0 0 {name=mde15
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3530 1040 3530 {lab=dx15}
C {devices/lab_pin.sym} 1040 3530 0 0 {name=p855 sig_type=std_logic lab=dx15}
N 1000 3560 1000 3560 {lab=ge15n}
C {devices/lab_pin.sym} 1000 3560 1 0 {name=p856 sig_type=std_logic lab=ge15n}
N 1040 3590 1040 3590 {lab=we15}
C {devices/lab_pin.sym} 1040 3590 0 0 {name=p857 sig_type=std_logic lab=we15}
N 1040 3560 1040 3560 {lab=vss}
C {devices/lab_pin.sym} 1040 3560 0 0 {name=p858 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 3520 0 0 {name=xbe15 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 3520 380 3520 {lab=e15}
C {devices/lab_pin.sym} 380 3520 0 0 {name=p859 sig_type=std_logic lab=e15}
N 460 3520 460 3520 {lab=ge15}
C {devices/lab_pin.sym} 460 3520 0 0 {name=p860 sig_type=std_logic lab=ge15}
C {sg13g2_inv_4.sym} 560 3520 0 0 {name=xie15 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3520 520 3520 {lab=ge15}
C {devices/lab_pin.sym} 520 3520 0 0 {name=p861 sig_type=std_logic lab=ge15}
N 600 3520 600 3520 {lab=ge15n}
C {devices/lab_pin.sym} 600 3520 0 0 {name=p862 sig_type=std_logic lab=ge15n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 3500 0 0 {name=mn15
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 3470 1200 3470 {lab=dump}
C {devices/lab_pin.sym} 1200 3470 0 0 {name=p863 sig_type=std_logic lab=dump}
N 1160 3500 1160 3500 {lab=ref_36}
C {devices/lab_pin.sym} 1160 3500 1 0 {name=p864 sig_type=std_logic lab=ref_36}
N 1200 3530 1200 3530 {lab=dx15}
C {devices/lab_pin.sym} 1200 3530 0 0 {name=p865 sig_type=std_logic lab=dx15}
N 1200 3500 1200 3500 {lab=vss}
C {devices/lab_pin.sym} 1200 3500 0 0 {name=p866 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 3560 0 0 {name=mp15
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 3590 1200 3590 {lab=dump}
C {devices/lab_pin.sym} 1200 3590 0 0 {name=p867 sig_type=std_logic lab=dump}
N 1160 3560 1160 3560 {lab=ref_32}
C {devices/lab_pin.sym} 1160 3560 1 0 {name=p868 sig_type=std_logic lab=ref_32}
N 1200 3530 1200 3530 {lab=dx15}
C {devices/lab_pin.sym} 1200 3530 0 0 {name=p869 sig_type=std_logic lab=dx15}
N 1200 3560 1200 3560 {lab=vdd}
C {devices/lab_pin.sym} 1200 3560 0 0 {name=p870 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 3500 0 0 {name=mni15
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 3470 1360 3470 {lab=vdd}
C {devices/lab_pin.sym} 1360 3470 0 0 {name=p871 sig_type=std_logic lab=vdd}
N 1320 3500 1320 3500 {lab=ref_32}
C {devices/lab_pin.sym} 1320 3500 1 0 {name=p872 sig_type=std_logic lab=ref_32}
N 1360 3530 1360 3530 {lab=dx15}
C {devices/lab_pin.sym} 1360 3530 0 0 {name=p873 sig_type=std_logic lab=dx15}
N 1360 3500 1360 3500 {lab=vss}
C {devices/lab_pin.sym} 1360 3500 0 0 {name=p874 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 3560 0 0 {name=mpi15
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 3590 1360 3590 {lab=vdd}
C {devices/lab_pin.sym} 1360 3590 0 0 {name=p875 sig_type=std_logic lab=vdd}
N 1320 3560 1320 3560 {lab=ref_36}
C {devices/lab_pin.sym} 1320 3560 1 0 {name=p876 sig_type=std_logic lab=ref_36}
N 1360 3530 1360 3530 {lab=dx15}
C {devices/lab_pin.sym} 1360 3530 0 0 {name=p877 sig_type=std_logic lab=dx15}
N 1360 3560 1360 3560 {lab=vdd}
C {devices/lab_pin.sym} 1360 3560 0 0 {name=p878 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3640 0 0 {name=msc16
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 3610 220 3610 {lab=nc16}
C {devices/lab_pin.sym} 220 3610 0 0 {name=p879 sig_type=std_logic lab=nc16}
N 180 3640 180 3640 {lab=vg}
C {devices/lab_pin.sym} 180 3640 1 0 {name=p880 sig_type=std_logic lab=vg}
N 220 3670 220 3670 {lab=vss}
C {devices/lab_pin.sym} 220 3670 0 0 {name=p881 sig_type=std_logic lab=vss}
N 220 3640 220 3640 {lab=vss}
C {devices/lab_pin.sym} 220 3640 0 0 {name=p882 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 360 3640 0 0 {name=mcc16
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 380 3610 380 3610 {lab=wc16}
C {devices/lab_pin.sym} 380 3610 0 0 {name=p883 sig_type=std_logic lab=wc16}
N 340 3640 340 3640 {lab=vcas}
C {devices/lab_pin.sym} 340 3640 1 0 {name=p884 sig_type=std_logic lab=vcas}
N 380 3670 380 3670 {lab=nc16}
C {devices/lab_pin.sym} 380 3670 0 0 {name=p885 sig_type=std_logic lab=nc16}
N 380 3640 380 3640 {lab=vss}
C {devices/lab_pin.sym} 380 3640 0 0 {name=p886 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3600 0 0 {name=moc16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3570 540 3570 {lab=out}
C {devices/lab_pin.sym} 540 3570 0 0 {name=p887 sig_type=std_logic lab=out}
N 500 3600 500 3600 {lab=gc16}
C {devices/lab_pin.sym} 500 3600 1 0 {name=p888 sig_type=std_logic lab=gc16}
N 540 3630 540 3630 {lab=wc16}
C {devices/lab_pin.sym} 540 3630 0 0 {name=p889 sig_type=std_logic lab=wc16}
N 540 3600 540 3600 {lab=vss}
C {devices/lab_pin.sym} 540 3600 0 0 {name=p890 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 3680 0 0 {name=mdc16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 540 3650 540 3650 {lab=dump}
C {devices/lab_pin.sym} 540 3650 0 0 {name=p891 sig_type=std_logic lab=dump}
N 500 3680 500 3680 {lab=gc16n}
C {devices/lab_pin.sym} 500 3680 1 0 {name=p892 sig_type=std_logic lab=gc16n}
N 540 3710 540 3710 {lab=wc16}
C {devices/lab_pin.sym} 540 3710 0 0 {name=p893 sig_type=std_logic lab=wc16}
N 540 3680 540 3680 {lab=vss}
C {devices/lab_pin.sym} 540 3680 0 0 {name=p894 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} -80 3640 0 0 {name=xbc16 VDD=vdd VSS=vss prefix=sg13g2_}
N -120 3640 -120 3640 {lab=b16}
C {devices/lab_pin.sym} -120 3640 0 0 {name=p895 sig_type=std_logic lab=b16}
N -40 3640 -40 3640 {lab=gc16}
C {devices/lab_pin.sym} -40 3640 0 0 {name=p896 sig_type=std_logic lab=gc16}
C {sg13g2_inv_4.sym} 60 3640 0 0 {name=xic16 VDD=vdd VSS=vss prefix=sg13g2_}
N 20 3640 20 3640 {lab=gc16}
C {devices/lab_pin.sym} 20 3640 0 0 {name=p897 sig_type=std_logic lab=gc16}
N 100 3640 100 3640 {lab=gc16n}
C {devices/lab_pin.sym} 100 3640 0 0 {name=p898 sig_type=std_logic lab=gc16n}
C {sg13g2_and2_1.sym} 200 3740 0 0 {name=xa16 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3720 140 3720 {lab=b16}
C {devices/lab_pin.sym} 140 3720 0 0 {name=p899 sig_type=std_logic lab=b16}
N 140 3760 140 3760 {lab=ref_36}
C {devices/lab_pin.sym} 140 3760 0 0 {name=p900 sig_type=std_logic lab=ref_36}
N 260 3740 260 3740 {lab=e16}
C {devices/lab_pin.sym} 260 3740 0 0 {name=p901 sig_type=std_logic lab=e16}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 3740 0 0 {name=mse16
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 3710 720 3710 {lab=ne16}
C {devices/lab_pin.sym} 720 3710 0 0 {name=p902 sig_type=std_logic lab=ne16}
N 680 3740 680 3740 {lab=vg}
C {devices/lab_pin.sym} 680 3740 1 0 {name=p903 sig_type=std_logic lab=vg}
N 720 3770 720 3770 {lab=vss}
C {devices/lab_pin.sym} 720 3770 0 0 {name=p904 sig_type=std_logic lab=vss}
N 720 3740 720 3740 {lab=vss}
C {devices/lab_pin.sym} 720 3740 0 0 {name=p905 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 3740 0 0 {name=mce16
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 3710 880 3710 {lab=we16}
C {devices/lab_pin.sym} 880 3710 0 0 {name=p906 sig_type=std_logic lab=we16}
N 840 3740 840 3740 {lab=vcas}
C {devices/lab_pin.sym} 840 3740 1 0 {name=p907 sig_type=std_logic lab=vcas}
N 880 3770 880 3770 {lab=ne16}
C {devices/lab_pin.sym} 880 3770 0 0 {name=p908 sig_type=std_logic lab=ne16}
N 880 3740 880 3740 {lab=vss}
C {devices/lab_pin.sym} 880 3740 0 0 {name=p909 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3700 0 0 {name=moe16
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3670 1040 3670 {lab=out}
C {devices/lab_pin.sym} 1040 3670 0 0 {name=p910 sig_type=std_logic lab=out}
N 1000 3700 1000 3700 {lab=ge16}
C {devices/lab_pin.sym} 1000 3700 1 0 {name=p911 sig_type=std_logic lab=ge16}
N 1040 3730 1040 3730 {lab=we16}
C {devices/lab_pin.sym} 1040 3730 0 0 {name=p912 sig_type=std_logic lab=we16}
N 1040 3700 1040 3700 {lab=vss}
C {devices/lab_pin.sym} 1040 3700 0 0 {name=p913 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3780 0 0 {name=mde16
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3750 1040 3750 {lab=dx16}
C {devices/lab_pin.sym} 1040 3750 0 0 {name=p914 sig_type=std_logic lab=dx16}
N 1000 3780 1000 3780 {lab=ge16n}
C {devices/lab_pin.sym} 1000 3780 1 0 {name=p915 sig_type=std_logic lab=ge16n}
N 1040 3810 1040 3810 {lab=we16}
C {devices/lab_pin.sym} 1040 3810 0 0 {name=p916 sig_type=std_logic lab=we16}
N 1040 3780 1040 3780 {lab=vss}
C {devices/lab_pin.sym} 1040 3780 0 0 {name=p917 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 3740 0 0 {name=xbe16 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 3740 380 3740 {lab=e16}
C {devices/lab_pin.sym} 380 3740 0 0 {name=p918 sig_type=std_logic lab=e16}
N 460 3740 460 3740 {lab=ge16}
C {devices/lab_pin.sym} 460 3740 0 0 {name=p919 sig_type=std_logic lab=ge16}
C {sg13g2_inv_4.sym} 560 3740 0 0 {name=xie16 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3740 520 3740 {lab=ge16}
C {devices/lab_pin.sym} 520 3740 0 0 {name=p920 sig_type=std_logic lab=ge16}
N 600 3740 600 3740 {lab=ge16n}
C {devices/lab_pin.sym} 600 3740 0 0 {name=p921 sig_type=std_logic lab=ge16n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 3720 0 0 {name=mn16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 3690 1200 3690 {lab=dump}
C {devices/lab_pin.sym} 1200 3690 0 0 {name=p922 sig_type=std_logic lab=dump}
N 1160 3720 1160 3720 {lab=ref_36}
C {devices/lab_pin.sym} 1160 3720 1 0 {name=p923 sig_type=std_logic lab=ref_36}
N 1200 3750 1200 3750 {lab=dx16}
C {devices/lab_pin.sym} 1200 3750 0 0 {name=p924 sig_type=std_logic lab=dx16}
N 1200 3720 1200 3720 {lab=vss}
C {devices/lab_pin.sym} 1200 3720 0 0 {name=p925 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 3780 0 0 {name=mp16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 3810 1200 3810 {lab=dump}
C {devices/lab_pin.sym} 1200 3810 0 0 {name=p926 sig_type=std_logic lab=dump}
N 1160 3780 1160 3780 {lab=ref_32}
C {devices/lab_pin.sym} 1160 3780 1 0 {name=p927 sig_type=std_logic lab=ref_32}
N 1200 3750 1200 3750 {lab=dx16}
C {devices/lab_pin.sym} 1200 3750 0 0 {name=p928 sig_type=std_logic lab=dx16}
N 1200 3780 1200 3780 {lab=vdd}
C {devices/lab_pin.sym} 1200 3780 0 0 {name=p929 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 3720 0 0 {name=mni16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 3690 1360 3690 {lab=vdd}
C {devices/lab_pin.sym} 1360 3690 0 0 {name=p930 sig_type=std_logic lab=vdd}
N 1320 3720 1320 3720 {lab=ref_32}
C {devices/lab_pin.sym} 1320 3720 1 0 {name=p931 sig_type=std_logic lab=ref_32}
N 1360 3750 1360 3750 {lab=dx16}
C {devices/lab_pin.sym} 1360 3750 0 0 {name=p932 sig_type=std_logic lab=dx16}
N 1360 3720 1360 3720 {lab=vss}
C {devices/lab_pin.sym} 1360 3720 0 0 {name=p933 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 3780 0 0 {name=mpi16
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 3810 1360 3810 {lab=vdd}
C {devices/lab_pin.sym} 1360 3810 0 0 {name=p934 sig_type=std_logic lab=vdd}
N 1320 3780 1320 3780 {lab=ref_36}
C {devices/lab_pin.sym} 1320 3780 1 0 {name=p935 sig_type=std_logic lab=ref_36}
N 1360 3750 1360 3750 {lab=dx16}
C {devices/lab_pin.sym} 1360 3750 0 0 {name=p936 sig_type=std_logic lab=dx16}
N 1360 3780 1360 3780 {lab=vdd}
C {devices/lab_pin.sym} 1360 3780 0 0 {name=p937 sig_type=std_logic lab=vdd}
C {sg13g2_and2_1.sym} 200 3960 0 0 {name=xa17 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 3940 140 3940 {lab=b17}
C {devices/lab_pin.sym} 140 3940 0 0 {name=p938 sig_type=std_logic lab=b17}
N 140 3980 140 3980 {lab=ref_36}
C {devices/lab_pin.sym} 140 3980 0 0 {name=p939 sig_type=std_logic lab=ref_36}
N 260 3960 260 3960 {lab=e17}
C {devices/lab_pin.sym} 260 3960 0 0 {name=p940 sig_type=std_logic lab=e17}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 3960 0 0 {name=mse17
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 3930 720 3930 {lab=ne17}
C {devices/lab_pin.sym} 720 3930 0 0 {name=p941 sig_type=std_logic lab=ne17}
N 680 3960 680 3960 {lab=vg}
C {devices/lab_pin.sym} 680 3960 1 0 {name=p942 sig_type=std_logic lab=vg}
N 720 3990 720 3990 {lab=vss}
C {devices/lab_pin.sym} 720 3990 0 0 {name=p943 sig_type=std_logic lab=vss}
N 720 3960 720 3960 {lab=vss}
C {devices/lab_pin.sym} 720 3960 0 0 {name=p944 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 3960 0 0 {name=mce17
w=8u
l=8u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 3930 880 3930 {lab=we17}
C {devices/lab_pin.sym} 880 3930 0 0 {name=p945 sig_type=std_logic lab=we17}
N 840 3960 840 3960 {lab=vcas}
C {devices/lab_pin.sym} 840 3960 1 0 {name=p946 sig_type=std_logic lab=vcas}
N 880 3990 880 3990 {lab=ne17}
C {devices/lab_pin.sym} 880 3990 0 0 {name=p947 sig_type=std_logic lab=ne17}
N 880 3960 880 3960 {lab=vss}
C {devices/lab_pin.sym} 880 3960 0 0 {name=p948 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 3920 0 0 {name=moe17
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3890 1040 3890 {lab=out}
C {devices/lab_pin.sym} 1040 3890 0 0 {name=p949 sig_type=std_logic lab=out}
N 1000 3920 1000 3920 {lab=ge17}
C {devices/lab_pin.sym} 1000 3920 1 0 {name=p950 sig_type=std_logic lab=ge17}
N 1040 3950 1040 3950 {lab=we17}
C {devices/lab_pin.sym} 1040 3950 0 0 {name=p951 sig_type=std_logic lab=we17}
N 1040 3920 1040 3920 {lab=vss}
C {devices/lab_pin.sym} 1040 3920 0 0 {name=p952 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 4000 0 0 {name=mde17
w=8u
l=0.5u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 3970 1040 3970 {lab=dx17}
C {devices/lab_pin.sym} 1040 3970 0 0 {name=p953 sig_type=std_logic lab=dx17}
N 1000 4000 1000 4000 {lab=ge17n}
C {devices/lab_pin.sym} 1000 4000 1 0 {name=p954 sig_type=std_logic lab=ge17n}
N 1040 4030 1040 4030 {lab=we17}
C {devices/lab_pin.sym} 1040 4030 0 0 {name=p955 sig_type=std_logic lab=we17}
N 1040 4000 1040 4000 {lab=vss}
C {devices/lab_pin.sym} 1040 4000 0 0 {name=p956 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 3960 0 0 {name=xbe17 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 3960 380 3960 {lab=e17}
C {devices/lab_pin.sym} 380 3960 0 0 {name=p957 sig_type=std_logic lab=e17}
N 460 3960 460 3960 {lab=ge17}
C {devices/lab_pin.sym} 460 3960 0 0 {name=p958 sig_type=std_logic lab=ge17}
C {sg13g2_inv_4.sym} 560 3960 0 0 {name=xie17 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 3960 520 3960 {lab=ge17}
C {devices/lab_pin.sym} 520 3960 0 0 {name=p959 sig_type=std_logic lab=ge17}
N 600 3960 600 3960 {lab=ge17n}
C {devices/lab_pin.sym} 600 3960 0 0 {name=p960 sig_type=std_logic lab=ge17n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 3940 0 0 {name=mn17
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 3910 1200 3910 {lab=dump}
C {devices/lab_pin.sym} 1200 3910 0 0 {name=p961 sig_type=std_logic lab=dump}
N 1160 3940 1160 3940 {lab=ref_36}
C {devices/lab_pin.sym} 1160 3940 1 0 {name=p962 sig_type=std_logic lab=ref_36}
N 1200 3970 1200 3970 {lab=dx17}
C {devices/lab_pin.sym} 1200 3970 0 0 {name=p963 sig_type=std_logic lab=dx17}
N 1200 3940 1200 3940 {lab=vss}
C {devices/lab_pin.sym} 1200 3940 0 0 {name=p964 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 4000 0 0 {name=mp17
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 4030 1200 4030 {lab=dump}
C {devices/lab_pin.sym} 1200 4030 0 0 {name=p965 sig_type=std_logic lab=dump}
N 1160 4000 1160 4000 {lab=ref_32}
C {devices/lab_pin.sym} 1160 4000 1 0 {name=p966 sig_type=std_logic lab=ref_32}
N 1200 3970 1200 3970 {lab=dx17}
C {devices/lab_pin.sym} 1200 3970 0 0 {name=p967 sig_type=std_logic lab=dx17}
N 1200 4000 1200 4000 {lab=vdd}
C {devices/lab_pin.sym} 1200 4000 0 0 {name=p968 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 3940 0 0 {name=mni17
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 3910 1360 3910 {lab=vdd}
C {devices/lab_pin.sym} 1360 3910 0 0 {name=p969 sig_type=std_logic lab=vdd}
N 1320 3940 1320 3940 {lab=ref_32}
C {devices/lab_pin.sym} 1320 3940 1 0 {name=p970 sig_type=std_logic lab=ref_32}
N 1360 3970 1360 3970 {lab=dx17}
C {devices/lab_pin.sym} 1360 3970 0 0 {name=p971 sig_type=std_logic lab=dx17}
N 1360 3940 1360 3940 {lab=vss}
C {devices/lab_pin.sym} 1360 3940 0 0 {name=p972 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 4000 0 0 {name=mpi17
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 4030 1360 4030 {lab=vdd}
C {devices/lab_pin.sym} 1360 4030 0 0 {name=p973 sig_type=std_logic lab=vdd}
N 1320 4000 1320 4000 {lab=ref_36}
C {devices/lab_pin.sym} 1320 4000 1 0 {name=p974 sig_type=std_logic lab=ref_36}
N 1360 3970 1360 3970 {lab=dx17}
C {devices/lab_pin.sym} 1360 3970 0 0 {name=p975 sig_type=std_logic lab=dx17}
N 1360 4000 1360 4000 {lab=vdd}
C {devices/lab_pin.sym} 1360 4000 0 0 {name=p976 sig_type=std_logic lab=vdd}
C {sg13g2_and2_1.sym} 200 4180 0 0 {name=xa18 VDD=vdd VSS=vss prefix=sg13g2_}
N 140 4160 140 4160 {lab=b18}
C {devices/lab_pin.sym} 140 4160 0 0 {name=p977 sig_type=std_logic lab=b18}
N 140 4200 140 4200 {lab=ref_36}
C {devices/lab_pin.sym} 140 4200 0 0 {name=p978 sig_type=std_logic lab=ref_36}
N 260 4180 260 4180 {lab=e18}
C {devices/lab_pin.sym} 260 4180 0 0 {name=p979 sig_type=std_logic lab=e18}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 4180 0 0 {name=mse18
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 4150 720 4150 {lab=ne18}
C {devices/lab_pin.sym} 720 4150 0 0 {name=p980 sig_type=std_logic lab=ne18}
N 680 4180 680 4180 {lab=vg}
C {devices/lab_pin.sym} 680 4180 1 0 {name=p981 sig_type=std_logic lab=vg}
N 720 4210 720 4210 {lab=vss}
C {devices/lab_pin.sym} 720 4210 0 0 {name=p982 sig_type=std_logic lab=vss}
N 720 4180 720 4180 {lab=vss}
C {devices/lab_pin.sym} 720 4180 0 0 {name=p983 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 860 4180 0 0 {name=mce18
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 880 4150 880 4150 {lab=we18}
C {devices/lab_pin.sym} 880 4150 0 0 {name=p984 sig_type=std_logic lab=we18}
N 840 4180 840 4180 {lab=vcas}
C {devices/lab_pin.sym} 840 4180 1 0 {name=p985 sig_type=std_logic lab=vcas}
N 880 4210 880 4210 {lab=ne18}
C {devices/lab_pin.sym} 880 4210 0 0 {name=p986 sig_type=std_logic lab=ne18}
N 880 4180 880 4180 {lab=vss}
C {devices/lab_pin.sym} 880 4180 0 0 {name=p987 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 4140 0 0 {name=moe18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 4110 1040 4110 {lab=out}
C {devices/lab_pin.sym} 1040 4110 0 0 {name=p988 sig_type=std_logic lab=out}
N 1000 4140 1000 4140 {lab=ge18}
C {devices/lab_pin.sym} 1000 4140 1 0 {name=p989 sig_type=std_logic lab=ge18}
N 1040 4170 1040 4170 {lab=we18}
C {devices/lab_pin.sym} 1040 4170 0 0 {name=p990 sig_type=std_logic lab=we18}
N 1040 4140 1040 4140 {lab=vss}
C {devices/lab_pin.sym} 1040 4140 0 0 {name=p991 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 4220 0 0 {name=mde18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1040 4190 1040 4190 {lab=dx18}
C {devices/lab_pin.sym} 1040 4190 0 0 {name=p992 sig_type=std_logic lab=dx18}
N 1000 4220 1000 4220 {lab=ge18n}
C {devices/lab_pin.sym} 1000 4220 1 0 {name=p993 sig_type=std_logic lab=ge18n}
N 1040 4250 1040 4250 {lab=we18}
C {devices/lab_pin.sym} 1040 4250 0 0 {name=p994 sig_type=std_logic lab=we18}
N 1040 4220 1040 4220 {lab=vss}
C {devices/lab_pin.sym} 1040 4220 0 0 {name=p995 sig_type=std_logic lab=vss}
C {sg13g2_buf_4.sym} 420 4180 0 0 {name=xbe18 VDD=vdd VSS=vss prefix=sg13g2_}
N 380 4180 380 4180 {lab=e18}
C {devices/lab_pin.sym} 380 4180 0 0 {name=p996 sig_type=std_logic lab=e18}
N 460 4180 460 4180 {lab=ge18}
C {devices/lab_pin.sym} 460 4180 0 0 {name=p997 sig_type=std_logic lab=ge18}
C {sg13g2_inv_4.sym} 560 4180 0 0 {name=xie18 VDD=vdd VSS=vss prefix=sg13g2_}
N 520 4180 520 4180 {lab=ge18}
C {devices/lab_pin.sym} 520 4180 0 0 {name=p998 sig_type=std_logic lab=ge18}
N 600 4180 600 4180 {lab=ge18n}
C {devices/lab_pin.sym} 600 4180 0 0 {name=p999 sig_type=std_logic lab=ge18n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 4160 0 0 {name=mn18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1200 4130 1200 4130 {lab=dump}
C {devices/lab_pin.sym} 1200 4130 0 0 {name=p1000 sig_type=std_logic lab=dump}
N 1160 4160 1160 4160 {lab=ref_36}
C {devices/lab_pin.sym} 1160 4160 1 0 {name=p1001 sig_type=std_logic lab=ref_36}
N 1200 4190 1200 4190 {lab=dx18}
C {devices/lab_pin.sym} 1200 4190 0 0 {name=p1002 sig_type=std_logic lab=dx18}
N 1200 4160 1200 4160 {lab=vss}
C {devices/lab_pin.sym} 1200 4160 0 0 {name=p1003 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 4220 0 0 {name=mp18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1200 4250 1200 4250 {lab=dump}
C {devices/lab_pin.sym} 1200 4250 0 0 {name=p1004 sig_type=std_logic lab=dump}
N 1160 4220 1160 4220 {lab=ref_32}
C {devices/lab_pin.sym} 1160 4220 1 0 {name=p1005 sig_type=std_logic lab=ref_32}
N 1200 4190 1200 4190 {lab=dx18}
C {devices/lab_pin.sym} 1200 4190 0 0 {name=p1006 sig_type=std_logic lab=dx18}
N 1200 4220 1200 4220 {lab=vdd}
C {devices/lab_pin.sym} 1200 4220 0 0 {name=p1007 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1340 4160 0 0 {name=mni18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1360 4130 1360 4130 {lab=vdd}
C {devices/lab_pin.sym} 1360 4130 0 0 {name=p1008 sig_type=std_logic lab=vdd}
N 1320 4160 1320 4160 {lab=ref_32}
C {devices/lab_pin.sym} 1320 4160 1 0 {name=p1009 sig_type=std_logic lab=ref_32}
N 1360 4190 1360 4190 {lab=dx18}
C {devices/lab_pin.sym} 1360 4190 0 0 {name=p1010 sig_type=std_logic lab=dx18}
N 1360 4160 1360 4160 {lab=vss}
C {devices/lab_pin.sym} 1360 4160 0 0 {name=p1011 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1340 4220 0 0 {name=mpi18
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1360 4250 1360 4250 {lab=vdd}
C {devices/lab_pin.sym} 1360 4250 0 0 {name=p1012 sig_type=std_logic lab=vdd}
N 1320 4220 1320 4220 {lab=ref_36}
C {devices/lab_pin.sym} 1320 4220 1 0 {name=p1013 sig_type=std_logic lab=ref_36}
N 1360 4190 1360 4190 {lab=dx18}
C {devices/lab_pin.sym} 1360 4190 0 0 {name=p1014 sig_type=std_logic lab=dx18}
N 1360 4220 1360 4220 {lab=vdd}
C {devices/lab_pin.sym} 1360 4220 0 0 {name=p1015 sig_type=std_logic lab=vdd}
