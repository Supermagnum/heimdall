v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.3"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_bias}
C {devices/iopin.sym} -240 0 0 0 {name=io1 lab=vref}
N -240 0 -240 0 {lab=vref}
C {devices/lab_pin.sym} -240 0 0 0 {name=p2 sig_type=std_logic lab=vref}
C {devices/iopin.sym} -240 -40 0 0 {name=io3 lab=ref_36}
N -240 -40 -240 -40 {lab=ref_36}
C {devices/lab_pin.sym} -240 -40 0 0 {name=p4 sig_type=std_logic lab=ref_36}
C {devices/iopin.sym} -240 -80 0 0 {name=io5 lab=vg}
N -240 -80 -240 -80 {lab=vg}
C {devices/lab_pin.sym} -240 -80 0 0 {name=p6 sig_type=std_logic lab=vg}
C {devices/iopin.sym} -240 -120 0 0 {name=io7 lab=vcas}
N -240 -120 -240 -120 {lab=vcas}
C {devices/lab_pin.sym} -240 -120 0 0 {name=p8 sig_type=std_logic lab=vcas}
C {devices/iopin.sym} -240 -160 0 0 {name=io9 lab=vdd}
N -240 -160 -240 -160 {lab=vdd}
C {devices/lab_pin.sym} -240 -160 0 0 {name=p10 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -240 -200 0 0 {name=io11 lab=vss}
N -240 -200 -240 -200 {lab=vss}
C {devices/lab_pin.sym} -240 -200 0 0 {name=p12 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} -40 40 0 0 {name=rrep
w=2u
l=2.76u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -40 10 -40 10 {lab=vsense}
C {devices/lab_pin.sym} -40 10 0 0 {name=p13 sig_type=std_logic lab=vsense}
N -40 70 -40 70 {lab=vss}
C {devices/lab_pin.sym} -40 70 0 0 {name=p14 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 80 40 0 0 {name=mps
w=20u
l=1u
ng=2
m=8
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 100 70 100 70 {lab=vsense}
C {devices/lab_pin.sym} 100 70 0 0 {name=p15 sig_type=std_logic lab=vsense}
N 60 40 60 40 {lab=vgp}
C {devices/lab_pin.sym} 60 40 1 0 {name=p16 sig_type=std_logic lab=vgp}
N 100 10 100 10 {lab=vdd}
C {devices/lab_pin.sym} 100 10 0 0 {name=p17 sig_type=std_logic lab=vdd}
N 100 40 100 40 {lab=vdd}
C {devices/lab_pin.sym} 100 40 0 0 {name=p18 sig_type=std_logic lab=vdd}
C {sg13g2_pr/rhigh.sym} -160 80 0 0 {name=rdiva
w=2u
l=80u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -160 50 -160 50 {lab=vsense}
C {devices/lab_pin.sym} -160 50 0 0 {name=p19 sig_type=std_logic lab=vsense}
N -160 110 -160 110 {lab=vdiv}
C {devices/lab_pin.sym} -160 110 0 0 {name=p20 sig_type=std_logic lab=vdiv}
C {sg13g2_pr/rhigh.sym} -160 160 0 0 {name=rdivb
w=2u
l=80u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -160 130 -160 130 {lab=vdiv}
C {devices/lab_pin.sym} -160 130 0 0 {name=p21 sig_type=std_logic lab=vdiv}
N -160 190 -160 190 {lab=vss}
C {devices/lab_pin.sym} -160 190 0 0 {name=p22 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} -160 240 0 0 {name=rrefa
w=2u
l=80u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -160 210 -160 210 {lab=vref}
C {devices/lab_pin.sym} -160 210 0 0 {name=p23 sig_type=std_logic lab=vref}
N -160 270 -160 270 {lab=vrd}
C {devices/lab_pin.sym} -160 270 0 0 {name=p24 sig_type=std_logic lab=vrd}
C {sg13g2_pr/rhigh.sym} -160 320 0 0 {name=rrefb
w=2u
l=80u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -160 290 -160 290 {lab=vrd}
C {devices/lab_pin.sym} -160 290 0 0 {name=p25 sig_type=std_logic lab=vrd}
N -160 350 -160 350 {lab=vss}
C {devices/lab_pin.sym} -160 350 0 0 {name=p26 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 240 80 0 0 {name=md32
w=8u
l=8u
ng=1
m=4700
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 260 50 260 50 {lab=vg32}
C {devices/lab_pin.sym} 260 50 0 0 {name=p27 sig_type=std_logic lab=vg32}
N 220 80 220 80 {lab=vg32}
C {devices/lab_pin.sym} 220 80 1 0 {name=p28 sig_type=std_logic lab=vg32}
N 260 110 260 110 {lab=vss}
C {devices/lab_pin.sym} 260 110 0 0 {name=p29 sig_type=std_logic lab=vss}
N 260 80 260 80 {lab=vss}
C {devices/lab_pin.sym} 260 80 0 0 {name=p30 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 240 200 0 0 {name=md36
w=8u
l=8u
ng=1
m=5914
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 260 170 260 170 {lab=vg36}
C {devices/lab_pin.sym} 260 170 0 0 {name=p31 sig_type=std_logic lab=vg36}
N 220 200 220 200 {lab=vg36}
C {devices/lab_pin.sym} 220 200 1 0 {name=p32 sig_type=std_logic lab=vg36}
N 260 230 260 230 {lab=vss}
C {devices/lab_pin.sym} 260 230 0 0 {name=p33 sig_type=std_logic lab=vss}
N 260 200 260 200 {lab=vss}
C {devices/lab_pin.sym} 260 200 0 0 {name=p34 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 240 -40 0 0 {name=mpc32
w=20u
l=1u
ng=2
m=8
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 260 -10 260 -10 {lab=vg32}
C {devices/lab_pin.sym} 260 -10 0 0 {name=p35 sig_type=std_logic lab=vg32}
N 220 -40 220 -40 {lab=vgp32}
C {devices/lab_pin.sym} 220 -40 1 0 {name=p36 sig_type=std_logic lab=vgp32}
N 260 -70 260 -70 {lab=vdd}
C {devices/lab_pin.sym} 260 -70 0 0 {name=p37 sig_type=std_logic lab=vdd}
N 260 -40 260 -40 {lab=vdd}
C {devices/lab_pin.sym} 260 -40 0 0 {name=p38 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 -40 0 0 {name=mpc36
w=20u
l=1u
ng=2
m=8
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 420 -10 420 -10 {lab=vg36}
C {devices/lab_pin.sym} 420 -10 0 0 {name=p39 sig_type=std_logic lab=vg36}
N 380 -40 380 -40 {lab=vgp36}
C {devices/lab_pin.sym} 380 -40 1 0 {name=p40 sig_type=std_logic lab=vgp36}
N 420 -70 420 -70 {lab=vdd}
C {devices/lab_pin.sym} 420 -70 0 0 {name=p41 sig_type=std_logic lab=vdd}
N 420 -40 420 -40 {lab=vdd}
C {devices/lab_pin.sym} 420 -40 0 0 {name=p42 sig_type=std_logic lab=vdd}
C {sg13g2_inv_1.sym} 40 280 0 0 {name=xrefi VDD=vdd VSS=vss prefix=sg13g2_}
N 0 280 0 280 {lab=ref_36}
C {devices/lab_pin.sym} 0 280 0 0 {name=p43 sig_type=std_logic lab=ref_36}
N 80 280 80 280 {lab=ref_32}
C {devices/lab_pin.sym} 80 280 0 0 {name=p44 sig_type=std_logic lab=ref_32}
C {sg13g2_pr/sg13_lv_nmos.sym} 40 360 0 0 {name=mg32
w=2u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 60 330 60 330 {lab=vgp32}
C {devices/lab_pin.sym} 60 330 0 0 {name=p45 sig_type=std_logic lab=vgp32}
N 20 360 20 360 {lab=ref_32}
C {devices/lab_pin.sym} 20 360 1 0 {name=p46 sig_type=std_logic lab=ref_32}
N 60 390 60 390 {lab=vgp}
C {devices/lab_pin.sym} 60 390 0 0 {name=p47 sig_type=std_logic lab=vgp}
N 60 360 60 360 {lab=vss}
C {devices/lab_pin.sym} 60 360 0 0 {name=p48 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 40 440 0 0 {name=mg32b
w=2u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 60 470 60 470 {lab=vgp32}
C {devices/lab_pin.sym} 60 470 0 0 {name=p49 sig_type=std_logic lab=vgp32}
N 20 440 20 440 {lab=ref_32}
C {devices/lab_pin.sym} 20 440 1 0 {name=p50 sig_type=std_logic lab=ref_32}
N 60 410 60 410 {lab=vdd}
C {devices/lab_pin.sym} 60 410 0 0 {name=p51 sig_type=std_logic lab=vdd}
N 60 440 60 440 {lab=vdd}
C {devices/lab_pin.sym} 60 440 0 0 {name=p52 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 40 520 0 0 {name=mg36
w=2u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 60 490 60 490 {lab=vgp36}
C {devices/lab_pin.sym} 60 490 0 0 {name=p53 sig_type=std_logic lab=vgp36}
N 20 520 20 520 {lab=ref_36}
C {devices/lab_pin.sym} 20 520 1 0 {name=p54 sig_type=std_logic lab=ref_36}
N 60 550 60 550 {lab=vgp}
C {devices/lab_pin.sym} 60 550 0 0 {name=p55 sig_type=std_logic lab=vgp}
N 60 520 60 520 {lab=vss}
C {devices/lab_pin.sym} 60 520 0 0 {name=p56 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 40 600 0 0 {name=mg36b
w=2u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 60 630 60 630 {lab=vgp36}
C {devices/lab_pin.sym} 60 630 0 0 {name=p57 sig_type=std_logic lab=vgp36}
N 20 600 20 600 {lab=ref_36}
C {devices/lab_pin.sym} 20 600 1 0 {name=p58 sig_type=std_logic lab=ref_36}
N 60 570 60 570 {lab=vdd}
C {devices/lab_pin.sym} 60 570 0 0 {name=p59 sig_type=std_logic lab=vdd}
N 60 600 60 600 {lab=vdd}
C {devices/lab_pin.sym} 60 600 0 0 {name=p60 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 160 320 0 0 {name=ms32
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 180 290 180 290 {lab=vg}
C {devices/lab_pin.sym} 180 290 0 0 {name=p61 sig_type=std_logic lab=vg}
N 140 320 140 320 {lab=ref_32}
C {devices/lab_pin.sym} 140 320 1 0 {name=p62 sig_type=std_logic lab=ref_32}
N 180 350 180 350 {lab=vg32}
C {devices/lab_pin.sym} 180 350 0 0 {name=p63 sig_type=std_logic lab=vg32}
N 180 320 180 320 {lab=vss}
C {devices/lab_pin.sym} 180 320 0 0 {name=p64 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 160 400 0 0 {name=ms36
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 180 370 180 370 {lab=vg}
C {devices/lab_pin.sym} 180 370 0 0 {name=p65 sig_type=std_logic lab=vg}
N 140 400 140 400 {lab=ref_36}
C {devices/lab_pin.sym} 140 400 1 0 {name=p66 sig_type=std_logic lab=ref_36}
N 180 430 180 430 {lab=vg36}
C {devices/lab_pin.sym} 180 430 0 0 {name=p67 sig_type=std_logic lab=vg36}
N 180 400 180 400 {lab=vss}
C {devices/lab_pin.sym} 180 400 0 0 {name=p68 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 280 320 0 0 {name=mh32
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 300 290 300 290 {lab=vg32}
C {devices/lab_pin.sym} 300 290 0 0 {name=p69 sig_type=std_logic lab=vg32}
N 260 320 260 320 {lab=ref_36}
C {devices/lab_pin.sym} 260 320 1 0 {name=p70 sig_type=std_logic lab=ref_36}
N 300 350 300 350 {lab=vss}
C {devices/lab_pin.sym} 300 350 0 0 {name=p71 sig_type=std_logic lab=vss}
N 300 320 300 320 {lab=vss}
C {devices/lab_pin.sym} 300 320 0 0 {name=p72 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 280 400 0 0 {name=mh36
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 300 370 300 370 {lab=vg36}
C {devices/lab_pin.sym} 300 370 0 0 {name=p73 sig_type=std_logic lab=vg36}
N 260 400 260 400 {lab=ref_32}
C {devices/lab_pin.sym} 260 400 1 0 {name=p74 sig_type=std_logic lab=ref_32}
N 300 430 300 430 {lab=vss}
C {devices/lab_pin.sym} 300 430 0 0 {name=p75 sig_type=std_logic lab=vss}
N 300 400 300 400 {lab=vss}
C {devices/lab_pin.sym} 300 400 0 0 {name=p76 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 560 200 0 0 {name=mtail
w=4u
l=2u
ng=1
m=2
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 580 170 580 170 {lab=nt}
C {devices/lab_pin.sym} 580 170 0 0 {name=p77 sig_type=std_logic lab=nt}
N 540 200 540 200 {lab=vb}
C {devices/lab_pin.sym} 540 200 1 0 {name=p78 sig_type=std_logic lab=vb}
N 580 230 580 230 {lab=vss}
C {devices/lab_pin.sym} 580 230 0 0 {name=p79 sig_type=std_logic lab=vss}
N 580 200 580 200 {lab=vss}
C {devices/lab_pin.sym} 580 200 0 0 {name=p80 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 560 280 0 0 {name=mbias
w=4u
l=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 580 250 580 250 {lab=vb}
C {devices/lab_pin.sym} 580 250 0 0 {name=p81 sig_type=std_logic lab=vb}
N 540 280 540 280 {lab=vb}
C {devices/lab_pin.sym} 540 280 1 0 {name=p82 sig_type=std_logic lab=vb}
N 580 310 580 310 {lab=vss}
C {devices/lab_pin.sym} 580 310 0 0 {name=p83 sig_type=std_logic lab=vss}
N 580 280 580 280 {lab=vss}
C {devices/lab_pin.sym} 580 280 0 0 {name=p84 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} 560 360 0 0 {name=rbias
w=2u
l=8u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N 560 330 560 330 {lab=vdd}
C {devices/lab_pin.sym} 560 330 0 0 {name=p85 sig_type=std_logic lab=vdd}
N 560 390 560 390 {lab=vb}
C {devices/lab_pin.sym} 560 390 0 0 {name=p86 sig_type=std_logic lab=vb}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 160 0 0 {name=minp
w=8u
l=1u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 130 720 130 {lab=na}
C {devices/lab_pin.sym} 720 130 0 0 {name=p87 sig_type=std_logic lab=na}
N 680 160 680 160 {lab=vdiv}
C {devices/lab_pin.sym} 680 160 1 0 {name=p88 sig_type=std_logic lab=vdiv}
N 720 190 720 190 {lab=nt}
C {devices/lab_pin.sym} 720 190 0 0 {name=p89 sig_type=std_logic lab=nt}
N 720 160 720 160 {lab=vss}
C {devices/lab_pin.sym} 720 160 0 0 {name=p90 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 700 240 0 0 {name=minn
w=8u
l=1u
ng=1
m=4
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 720 210 720 210 {lab=vgp}
C {devices/lab_pin.sym} 720 210 0 0 {name=p91 sig_type=std_logic lab=vgp}
N 680 240 680 240 {lab=vrd}
C {devices/lab_pin.sym} 680 240 1 0 {name=p92 sig_type=std_logic lab=vrd}
N 720 270 720 270 {lab=nt}
C {devices/lab_pin.sym} 720 270 0 0 {name=p93 sig_type=std_logic lab=nt}
N 720 240 720 240 {lab=vss}
C {devices/lab_pin.sym} 720 240 0 0 {name=p94 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 700 40 0 0 {name=mpl
w=8u
l=1u
ng=1
m=2
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 720 70 720 70 {lab=na}
C {devices/lab_pin.sym} 720 70 0 0 {name=p95 sig_type=std_logic lab=na}
N 680 40 680 40 {lab=na}
C {devices/lab_pin.sym} 680 40 1 0 {name=p96 sig_type=std_logic lab=na}
N 720 10 720 10 {lab=vdd}
C {devices/lab_pin.sym} 720 10 0 0 {name=p97 sig_type=std_logic lab=vdd}
N 720 40 720 40 {lab=vdd}
C {devices/lab_pin.sym} 720 40 0 0 {name=p98 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 840 40 0 0 {name=mpr
w=8u
l=1u
ng=1
m=2
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 860 70 860 70 {lab=vgp}
C {devices/lab_pin.sym} 860 70 0 0 {name=p99 sig_type=std_logic lab=vgp}
N 820 40 820 40 {lab=na}
C {devices/lab_pin.sym} 820 40 1 0 {name=p100 sig_type=std_logic lab=na}
N 860 10 860 10 {lab=vdd}
C {devices/lab_pin.sym} 860 10 0 0 {name=p101 sig_type=std_logic lab=vdd}
N 860 40 860 40 {lab=vdd}
C {devices/lab_pin.sym} 860 40 0 0 {name=p102 sig_type=std_logic lab=vdd}
C {sg13g2_pr/cap_rfcmim.sym} 840 160 0 0 {name=cc
w=20u
l=33u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 840 130 840 130 {lab=vgp}
C {devices/lab_pin.sym} 840 130 0 0 {name=p103 sig_type=std_logic lab=vgp}
N 840 190 840 190 {lab=na}
C {devices/lab_pin.sym} 840 190 0 0 {name=p104 sig_type=std_logic lab=na}
N 810 160 810 160 {lab=vss}
C {devices/lab_pin.sym} 810 160 1 0 {name=p105 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 80 0 0 {name=mcs32
w=8u
l=8u
ng=1
m=4700
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1020 50 1020 50 {lab=ncs32}
C {devices/lab_pin.sym} 1020 50 0 0 {name=p106 sig_type=std_logic lab=ncs32}
N 980 80 980 80 {lab=vg32}
C {devices/lab_pin.sym} 980 80 1 0 {name=p107 sig_type=std_logic lab=vg32}
N 1020 110 1020 110 {lab=vss}
C {devices/lab_pin.sym} 1020 110 0 0 {name=p108 sig_type=std_logic lab=vss}
N 1020 80 1020 80 {lab=vss}
C {devices/lab_pin.sym} 1020 80 0 0 {name=p109 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 200 0 0 {name=mcc32
w=8u
l=8u
ng=1
m=4700
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1020 170 1020 170 {lab=vcas32}
C {devices/lab_pin.sym} 1020 170 0 0 {name=p110 sig_type=std_logic lab=vcas32}
N 980 200 980 200 {lab=vcas32}
C {devices/lab_pin.sym} 980 200 1 0 {name=p111 sig_type=std_logic lab=vcas32}
N 1020 230 1020 230 {lab=ncs32}
C {devices/lab_pin.sym} 1020 230 0 0 {name=p112 sig_type=std_logic lab=ncs32}
N 1020 200 1020 200 {lab=vss}
C {devices/lab_pin.sym} 1020 200 0 0 {name=p113 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 -40 0 0 {name=mpc_c32
w=20u
l=1u
ng=2
m=8
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1020 -10 1020 -10 {lab=vcas32}
C {devices/lab_pin.sym} 1020 -10 0 0 {name=p114 sig_type=std_logic lab=vcas32}
N 980 -40 980 -40 {lab=vgp32}
C {devices/lab_pin.sym} 980 -40 1 0 {name=p115 sig_type=std_logic lab=vgp32}
N 1020 -70 1020 -70 {lab=vdd}
C {devices/lab_pin.sym} 1020 -70 0 0 {name=p116 sig_type=std_logic lab=vdd}
N 1020 -40 1020 -40 {lab=vdd}
C {devices/lab_pin.sym} 1020 -40 0 0 {name=p117 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1160 80 0 0 {name=mcs36
w=8u
l=8u
ng=1
m=5914
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1180 50 1180 50 {lab=ncs36}
C {devices/lab_pin.sym} 1180 50 0 0 {name=p118 sig_type=std_logic lab=ncs36}
N 1140 80 1140 80 {lab=vg36}
C {devices/lab_pin.sym} 1140 80 1 0 {name=p119 sig_type=std_logic lab=vg36}
N 1180 110 1180 110 {lab=vss}
C {devices/lab_pin.sym} 1180 110 0 0 {name=p120 sig_type=std_logic lab=vss}
N 1180 80 1180 80 {lab=vss}
C {devices/lab_pin.sym} 1180 80 0 0 {name=p121 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1160 200 0 0 {name=mcc36
w=8u
l=8u
ng=1
m=5914
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1180 170 1180 170 {lab=vcas36}
C {devices/lab_pin.sym} 1180 170 0 0 {name=p122 sig_type=std_logic lab=vcas36}
N 1140 200 1140 200 {lab=vcas36}
C {devices/lab_pin.sym} 1140 200 1 0 {name=p123 sig_type=std_logic lab=vcas36}
N 1180 230 1180 230 {lab=ncs36}
C {devices/lab_pin.sym} 1180 230 0 0 {name=p124 sig_type=std_logic lab=ncs36}
N 1180 200 1180 200 {lab=vss}
C {devices/lab_pin.sym} 1180 200 0 0 {name=p125 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1160 -40 0 0 {name=mpc_c36
w=20u
l=1u
ng=2
m=8
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 1180 -10 1180 -10 {lab=vcas36}
C {devices/lab_pin.sym} 1180 -10 0 0 {name=p126 sig_type=std_logic lab=vcas36}
N 1140 -40 1140 -40 {lab=vgp36}
C {devices/lab_pin.sym} 1140 -40 1 0 {name=p127 sig_type=std_logic lab=vgp36}
N 1180 -70 1180 -70 {lab=vdd}
C {devices/lab_pin.sym} 1180 -70 0 0 {name=p128 sig_type=std_logic lab=vdd}
N 1180 -40 1180 -40 {lab=vdd}
C {devices/lab_pin.sym} 1180 -40 0 0 {name=p129 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1320 80 0 0 {name=mc32
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1340 50 1340 50 {lab=vcas}
C {devices/lab_pin.sym} 1340 50 0 0 {name=p130 sig_type=std_logic lab=vcas}
N 1300 80 1300 80 {lab=ref_32}
C {devices/lab_pin.sym} 1300 80 1 0 {name=p131 sig_type=std_logic lab=ref_32}
N 1340 110 1340 110 {lab=vcas32}
C {devices/lab_pin.sym} 1340 110 0 0 {name=p132 sig_type=std_logic lab=vcas32}
N 1340 80 1340 80 {lab=vss}
C {devices/lab_pin.sym} 1340 80 0 0 {name=p133 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1320 160 0 0 {name=mc36
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 1340 130 1340 130 {lab=vcas}
C {devices/lab_pin.sym} 1340 130 0 0 {name=p134 sig_type=std_logic lab=vcas}
N 1300 160 1300 160 {lab=ref_36}
C {devices/lab_pin.sym} 1300 160 1 0 {name=p135 sig_type=std_logic lab=ref_36}
N 1340 190 1340 190 {lab=vcas36}
C {devices/lab_pin.sym} 1340 190 0 0 {name=p136 sig_type=std_logic lab=vcas36}
N 1340 160 1340 160 {lab=vss}
C {devices/lab_pin.sym} 1340 160 0 0 {name=p137 sig_type=std_logic lab=vss}
