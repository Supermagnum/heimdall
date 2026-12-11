v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -80 0 0 {name=vlo lab=vlo}
C {devices/iopin.sym} -200 -120 0 0 {name=vhi lab=vhi}
C {devices/iopin.sym} -200 -160 0 0 {name=vlo_out lab=vlo_out}
C {devices/iopin.sym} -200 -200 0 0 {name=vhi_out lab=vhi_out}
C {devices/iopin.sym} -200 -240 0 0 {name=tlo lab=tlo}
C {devices/iopin.sym} -200 -280 0 0 {name=thi lab=thi}
C {devices/iopin.sym} -200 -320 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -360 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a vtune window comparators}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=lo1
w=8u
l=0.5u
ng=2
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=loa}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=loa}
N -20 0 -20 0 {lab=losoft}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=losoft}
N 20 -30 20 -30 {lab=tlo}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=tlo}
N 20 0 20 0 {lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=lo2
w=8u
l=0.5u
ng=2
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=lob}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=lob}
N 200 0 200 0 {lab=vin}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=vin}
N 240 -30 240 -30 {lab=tlo}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=tlo}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=lon1
w=1u
l=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=loa}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=loa}
N 420 0 420 0 {lab=loa}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=loa}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=lon2
w=1u
l=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=lob}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=lob}
N 640 0 640 0 {lab=loa}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=loa}
N 680 30 680 30 {lab=gnd}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=gnd}
N 680 0 680 0 {lab=gnd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 0 0 0 {name=loip
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 30 900 30 {lab=lox}
C {devices/lab_pin.sym} 900 30 0 0 {name=p17 sig_type=std_logic lab=lox}
N 860 0 860 0 {lab=lob}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=lob}
N 900 -30 900 -30 {lab=vdd}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p19 sig_type=std_logic lab=vdd}
N 900 0 900 0 {lab=vdd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 0 0 0 {name=loin
w=1.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 -30 1120 -30 {lab=lox}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p21 sig_type=std_logic lab=lox}
N 1080 0 1080 0 {lab=lob}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=lob}
N 1120 30 1120 30 {lab=gnd}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p23 sig_type=std_logic lab=gnd}
N 1120 0 1120 0 {lab=gnd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=lobp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=vlo_out}
C {devices/lab_pin.sym} 20 150 0 0 {name=p25 sig_type=std_logic lab=vlo_out}
N -20 120 -20 120 {lab=lox}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=lox}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 120 0 0 {name=lobn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 90 240 90 {lab=vlo_out}
C {devices/lab_pin.sym} 240 90 0 0 {name=p29 sig_type=std_logic lab=vlo_out}
N 200 120 200 120 {lab=lox}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=lox}
N 240 150 240 150 {lab=gnd}
C {devices/lab_pin.sym} 240 150 0 0 {name=p31 sig_type=std_logic lab=gnd}
N 240 120 240 120 {lab=gnd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=hi1
w=4u
l=0.5u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=hia}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=hia}
N 420 120 420 120 {lab=hivin}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=hivin}
N 460 150 460 150 {lab=thi}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=thi}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=hi2
w=4u
l=0.5u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=hib}
C {devices/lab_pin.sym} 680 90 0 0 {name=p37 sig_type=std_logic lab=hib}
N 640 120 640 120 {lab=hithd}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=hithd}
N 680 150 680 150 {lab=thi}
C {devices/lab_pin.sym} 680 150 0 0 {name=p39 sig_type=std_logic lab=thi}
N 680 120 680 120 {lab=gnd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 120 0 0 {name=hip1
w=2u
l=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 150 900 150 {lab=hia}
C {devices/lab_pin.sym} 900 150 0 0 {name=p41 sig_type=std_logic lab=hia}
N 860 120 860 120 {lab=hia}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=hia}
N 900 90 900 90 {lab=vdd}
C {devices/lab_pin.sym} 900 90 0 0 {name=p43 sig_type=std_logic lab=vdd}
N 900 120 900 120 {lab=vdd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=hip2
w=2u
l=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=hib}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=hib}
N 1080 120 1080 120 {lab=hia}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=hia}
N 1120 90 1120 90 {lab=vdd}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=vdd}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 240 0 0 {name=hiip
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 270 20 270 {lab=hix}
C {devices/lab_pin.sym} 20 270 0 0 {name=p49 sig_type=std_logic lab=hix}
N -20 240 -20 240 {lab=hib}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=hib}
N 20 210 20 210 {lab=vdd}
C {devices/lab_pin.sym} 20 210 0 0 {name=p51 sig_type=std_logic lab=vdd}
N 20 240 20 240 {lab=vdd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 240 0 0 {name=hiin
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 210 240 210 {lab=hix}
C {devices/lab_pin.sym} 240 210 0 0 {name=p53 sig_type=std_logic lab=hix}
N 200 240 200 240 {lab=hib}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=hib}
N 240 270 240 270 {lab=gnd}
C {devices/lab_pin.sym} 240 270 0 0 {name=p55 sig_type=std_logic lab=gnd}
N 240 240 240 240 {lab=gnd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 240 0 0 {name=hibp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 270 460 270 {lab=vhi_out}
C {devices/lab_pin.sym} 460 270 0 0 {name=p57 sig_type=std_logic lab=vhi_out}
N 420 240 420 240 {lab=hix}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=hix}
N 460 210 460 210 {lab=vdd}
C {devices/lab_pin.sym} 460 210 0 0 {name=p59 sig_type=std_logic lab=vdd}
N 460 240 460 240 {lab=vdd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 240 0 0 {name=hibn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 210 680 210 {lab=vhi_out}
C {devices/lab_pin.sym} 680 210 0 0 {name=p61 sig_type=std_logic lab=vhi_out}
N 640 240 640 240 {lab=hix}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=hix}
N 680 270 680 270 {lab=gnd}
C {devices/lab_pin.sym} 680 270 0 0 {name=p63 sig_type=std_logic lab=gnd}
N 680 240 680 240 {lab=gnd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 240 0 0 {name=hifbp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 270 900 270 {lab=hifb}
C {devices/lab_pin.sym} 900 270 0 0 {name=p65 sig_type=std_logic lab=hifb}
N 860 240 860 240 {lab=vhi_out}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=vhi_out}
N 900 210 900 210 {lab=vdd}
C {devices/lab_pin.sym} 900 210 0 0 {name=p67 sig_type=std_logic lab=vdd}
N 900 240 900 240 {lab=vdd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 240 0 0 {name=hifbn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 210 1120 210 {lab=hifb}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p69 sig_type=std_logic lab=hifb}
N 1080 240 1080 240 {lab=vhi_out}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=vhi_out}
N 1120 270 1120 270 {lab=gnd}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p71 sig_type=std_logic lab=gnd}
N 1120 240 1120 240 {lab=gnd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=gnd}
C {sg13g2_pr/rhigh.sym} 0 360 0 0 {name=los
w=5.000000e-07
l=2.819000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 330 0 330 {lab=losoft}
C {devices/lab_pin.sym} 0 330 0 0 {name=p73 sig_type=std_logic lab=losoft}
N 0 390 0 390 {lab=vlo}
C {devices/lab_pin.sym} 0 390 0 0 {name=p74 sig_type=std_logic lab=vlo}
C {sg13g2_pr/rhigh.sym} 220 360 0 0 {name=lof
w=5.000000e-07
l=2.194500e-05
b=32
m=1
ps=1.800000e-07
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 220 330 220 330 {lab=losoft}
C {devices/lab_pin.sym} 220 330 0 0 {name=p75 sig_type=std_logic lab=losoft}
N 220 390 220 390 {lab=vlo_out}
C {devices/lab_pin.sym} 220 390 0 0 {name=p76 sig_type=std_logic lab=vlo_out}
C {sg13g2_pr/rhigh.sym} 440 360 0 0 {name=hiv1
w=5.000000e-07
l=7.066000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 440 330 440 330 {lab=vin}
C {devices/lab_pin.sym} 440 330 0 0 {name=p77 sig_type=std_logic lab=vin}
N 440 390 440 390 {lab=hivin}
C {devices/lab_pin.sym} 440 390 0 0 {name=p78 sig_type=std_logic lab=hivin}
C {sg13g2_pr/rhigh.sym} 660 360 0 0 {name=hiv2
w=5.000000e-07
l=7.066000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 660 330 660 330 {lab=hivin}
C {devices/lab_pin.sym} 660 330 0 0 {name=p79 sig_type=std_logic lab=hivin}
N 660 390 660 390 {lab=gnd}
C {devices/lab_pin.sym} 660 390 0 0 {name=p80 sig_type=std_logic lab=gnd}
C {sg13g2_pr/rhigh.sym} 880 360 0 0 {name=hit1
w=5.000000e-07
l=7.066000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 880 330 880 330 {lab=vhi}
C {devices/lab_pin.sym} 880 330 0 0 {name=p81 sig_type=std_logic lab=vhi}
N 880 390 880 390 {lab=hithd}
C {devices/lab_pin.sym} 880 390 0 0 {name=p82 sig_type=std_logic lab=hithd}
C {sg13g2_pr/rhigh.sym} 1100 360 0 0 {name=hit2
w=5.000000e-07
l=7.066000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 1100 330 1100 330 {lab=hithd}
C {devices/lab_pin.sym} 1100 330 0 0 {name=p83 sig_type=std_logic lab=hithd}
N 1100 390 1100 390 {lab=gnd}
C {devices/lab_pin.sym} 1100 390 0 0 {name=p84 sig_type=std_logic lab=gnd}
C {sg13g2_pr/rhigh.sym} 0 480 0 0 {name=hif
w=5.000000e-07
l=3.661000e-05
b=48
m=1
ps=1.800000e-07
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 450 0 450 {lab=hithd}
C {devices/lab_pin.sym} 0 450 0 0 {name=p85 sig_type=std_logic lab=hithd}
N 0 510 0 510 {lab=hifb}
C {devices/lab_pin.sym} 0 510 0 0 {name=p86 sig_type=std_logic lab=hifb}
C {sg13g2_pr/cap_cmim.sym} 220 480 0 0 {name=lox
model=cap_cmim
lvs_model=cmim
w=3.590000e-06
l=3.590000e-06
m=1
mm_ok=1
spiceprefix=X
}
N 220 450 220 450 {lab=lox}
C {devices/lab_pin.sym} 220 450 0 0 {name=p87 sig_type=std_logic lab=lox}
N 220 510 220 510 {lab=gnd}
C {devices/lab_pin.sym} 220 510 0 0 {name=p88 sig_type=std_logic lab=gnd}
C {sg13g2_pr/cap_cmim.sym} 440 480 0 0 {name=hout
model=cap_cmim
lvs_model=cmim
w=3.590000e-06
l=3.590000e-06
m=1
mm_ok=1
spiceprefix=X
}
N 440 450 440 450 {lab=vhi_out}
C {devices/lab_pin.sym} 440 450 0 0 {name=p89 sig_type=std_logic lab=vhi_out}
N 440 510 440 510 {lab=gnd}
C {devices/lab_pin.sym} 440 510 0 0 {name=p90 sig_type=std_logic lab=gnd}
