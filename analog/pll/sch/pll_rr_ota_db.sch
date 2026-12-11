v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=inp lab=inp}
C {devices/iopin.sym} -200 -80 0 0 {name=inn lab=inn}
C {devices/iopin.sym} -200 -120 0 0 {name=out lab=out}
C {devices/iopin.sym} -200 -160 0 0 {name=ibn lab=ibn}
C {devices/iopin.sym} -200 -200 0 0 {name=ibp lab=ibp}
C {devices/iopin.sym} -200 -240 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -280 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a rail-to-rail OTA dummy b=3 (layout matched step-2)}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mbn
w=2u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=ibn}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=ibn}
N -20 0 -20 0 {lab=ibn}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=ibn}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mtn
w=2u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=tn}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=tn}
N 200 0 200 0 {lab=ibn}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=ibn}
N 240 30 240 30 {lab=gnd}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=gnd}
N 240 0 240 0 {lab=gnd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mn1
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=a1}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=a1}
N 420 0 420 0 {lab=inp}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=inp}
N 460 30 460 30 {lab=tn}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=tn}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=mn2
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=a2}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=a2}
N 640 0 640 0 {lab=inn}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=inn}
N 680 30 680 30 {lab=tn}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=tn}
N 680 0 680 0 {lab=gnd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 0 0 0 {name=mpa1
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 30 900 30 {lab=a1}
C {devices/lab_pin.sym} 900 30 0 0 {name=p17 sig_type=std_logic lab=a1}
N 860 0 860 0 {lab=a1}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=a1}
N 900 -30 900 -30 {lab=vdd}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p19 sig_type=std_logic lab=vdd}
N 900 0 900 0 {lab=vdd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=mpa1o
w=6u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=out}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=out}
N 1080 0 1080 0 {lab=a1}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=a1}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=mpa2
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=a2}
C {devices/lab_pin.sym} 20 150 0 0 {name=p25 sig_type=std_logic lab=a2}
N -20 120 -20 120 {lab=a2}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=a2}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=mpa2o
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=c2}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=c2}
N 200 120 200 120 {lab=a2}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=a2}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=mnc2
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=c2}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=c2}
N 420 120 420 120 {lab=c2}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=c2}
N 460 150 460 150 {lab=gnd}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=gnd}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=mnc2o
w=3u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=out}
C {devices/lab_pin.sym} 680 90 0 0 {name=p37 sig_type=std_logic lab=out}
N 640 120 640 120 {lab=c2}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=c2}
N 680 150 680 150 {lab=gnd}
C {devices/lab_pin.sym} 680 150 0 0 {name=p39 sig_type=std_logic lab=gnd}
N 680 120 680 120 {lab=gnd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 120 0 0 {name=mbp
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 150 900 150 {lab=ibp}
C {devices/lab_pin.sym} 900 150 0 0 {name=p41 sig_type=std_logic lab=ibp}
N 860 120 860 120 {lab=ibp}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=ibp}
N 900 90 900 90 {lab=vdd}
C {devices/lab_pin.sym} 900 90 0 0 {name=p43 sig_type=std_logic lab=vdd}
N 900 120 900 120 {lab=vdd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=mtp
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=tp}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=tp}
N 1080 120 1080 120 {lab=ibp}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=ibp}
N 1120 90 1120 90 {lab=vdd}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=vdd}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 240 0 0 {name=mp1
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 270 20 270 {lab=b1}
C {devices/lab_pin.sym} 20 270 0 0 {name=p49 sig_type=std_logic lab=b1}
N -20 240 -20 240 {lab=inp}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=inp}
N 20 210 20 210 {lab=tp}
C {devices/lab_pin.sym} 20 210 0 0 {name=p51 sig_type=std_logic lab=tp}
N 20 240 20 240 {lab=vdd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=mp2
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=b2}
C {devices/lab_pin.sym} 240 270 0 0 {name=p53 sig_type=std_logic lab=b2}
N 200 240 200 240 {lab=inn}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=inn}
N 240 210 240 210 {lab=tp}
C {devices/lab_pin.sym} 240 210 0 0 {name=p55 sig_type=std_logic lab=tp}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=mnb1
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=b1}
C {devices/lab_pin.sym} 460 210 0 0 {name=p57 sig_type=std_logic lab=b1}
N 420 240 420 240 {lab=b1}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=b1}
N 460 270 460 270 {lab=gnd}
C {devices/lab_pin.sym} 460 270 0 0 {name=p59 sig_type=std_logic lab=gnd}
N 460 240 460 240 {lab=gnd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 240 0 0 {name=mnb1o
w=3u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 210 680 210 {lab=out}
C {devices/lab_pin.sym} 680 210 0 0 {name=p61 sig_type=std_logic lab=out}
N 640 240 640 240 {lab=b1}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=b1}
N 680 270 680 270 {lab=gnd}
C {devices/lab_pin.sym} 680 270 0 0 {name=p63 sig_type=std_logic lab=gnd}
N 680 240 680 240 {lab=gnd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=mnb2
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=b2}
C {devices/lab_pin.sym} 900 210 0 0 {name=p65 sig_type=std_logic lab=b2}
N 860 240 860 240 {lab=b2}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=b2}
N 900 270 900 270 {lab=gnd}
C {devices/lab_pin.sym} 900 270 0 0 {name=p67 sig_type=std_logic lab=gnd}
N 900 240 900 240 {lab=gnd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 240 0 0 {name=mnb2o
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 210 1120 210 {lab=d2}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p69 sig_type=std_logic lab=d2}
N 1080 240 1080 240 {lab=b2}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=b2}
N 1120 270 1120 270 {lab=gnd}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p71 sig_type=std_logic lab=gnd}
N 1120 240 1120 240 {lab=gnd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 360 0 0 {name=mpd2
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 390 20 390 {lab=d2}
C {devices/lab_pin.sym} 20 390 0 0 {name=p73 sig_type=std_logic lab=d2}
N -20 360 -20 360 {lab=d2}
C {devices/lab_pin.sym} -20 360 0 1 {name=p74 sig_type=std_logic lab=d2}
N 20 330 20 330 {lab=vdd}
C {devices/lab_pin.sym} 20 330 0 0 {name=p75 sig_type=std_logic lab=vdd}
N 20 360 20 360 {lab=vdd}
C {devices/lab_pin.sym} 20 360 0 0 {name=p76 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=mpd2o
w=6u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=out}
C {devices/lab_pin.sym} 240 390 0 0 {name=p77 sig_type=std_logic lab=out}
N 200 360 200 360 {lab=d2}
C {devices/lab_pin.sym} 200 360 0 1 {name=p78 sig_type=std_logic lab=d2}
N 240 330 240 330 {lab=vdd}
C {devices/lab_pin.sym} 240 330 0 0 {name=p79 sig_type=std_logic lab=vdd}
N 240 360 240 360 {lab=vdd}
C {devices/lab_pin.sym} 240 360 0 0 {name=p80 sig_type=std_logic lab=vdd}
