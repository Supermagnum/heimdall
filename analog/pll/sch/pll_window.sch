v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=inp lab=inp}
C {devices/iopin.sym} -200 -80 0 0 {name=strobe lab=strobe}
C {devices/iopin.sym} -200 -120 0 0 {name=pbias lab=pbias}
C {devices/iopin.sym} -200 -160 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -200 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a lock window}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=b1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=i1}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=i1}
N -20 0 -20 0 {lab=inp}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=inp}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=b1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=i1}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=i1}
N 200 0 200 0 {lab=inp}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=inp}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=b2n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=ib}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=ib}
N 420 0 420 0 {lab=i1}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=i1}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=b2p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=ib}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=ib}
N 640 0 640 0 {lab=i1}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=i1}
N 680 -30 680 -30 {lab=vdd}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=vdd}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=fc1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=x_fcb}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=x_fcb}
N 860 0 860 0 {lab=ib}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=ib}
N 900 30 900 30 {lab=gnd}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=gnd}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=fc1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=x_fcb}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=x_fcb}
N 1080 0 1080 0 {lab=ib}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=ib}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=fc2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 90 20 90 {lab=x_fc}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=x_fc}
N -20 120 -20 120 {lab=x_fcb}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=x_fcb}
N 20 150 20 150 {lab=gnd}
C {devices/lab_pin.sym} 20 150 0 0 {name=p27 sig_type=std_logic lab=gnd}
N 20 120 20 120 {lab=gnd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=fc2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=x_fc}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=x_fc}
N 200 120 200 120 {lab=x_fcb}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=x_fcb}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=ft1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=vdd}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=vdd}
N 420 120 420 120 {lab=x_fcb}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=x_fcb}
N 460 150 460 150 {lab=x_fx}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=x_fx}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=ft1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=vdd}
C {devices/lab_pin.sym} 680 150 0 0 {name=p37 sig_type=std_logic lab=vdd}
N 640 120 640 120 {lab=x_fc}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=x_fc}
N 680 90 680 90 {lab=x_fx}
C {devices/lab_pin.sym} 680 90 0 0 {name=p39 sig_type=std_logic lab=x_fx}
N 680 120 680 120 {lab=vdd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=ft2n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=x_fv}
C {devices/lab_pin.sym} 900 90 0 0 {name=p41 sig_type=std_logic lab=x_fv}
N 860 120 860 120 {lab=x_fc}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=x_fc}
N 900 150 900 150 {lab=x_fx}
C {devices/lab_pin.sym} 900 150 0 0 {name=p43 sig_type=std_logic lab=x_fx}
N 900 120 900 120 {lab=gnd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=ft2p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=x_fv}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=x_fv}
N 1080 120 1080 120 {lab=x_fcb}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=x_fcb}
N 1120 90 1120 90 {lab=x_fx}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=x_fx}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=fi1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=x_fxb}
C {devices/lab_pin.sym} 20 210 0 0 {name=p49 sig_type=std_logic lab=x_fxb}
N -20 240 -20 240 {lab=x_fx}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=x_fx}
N 20 270 20 270 {lab=gnd}
C {devices/lab_pin.sym} 20 270 0 0 {name=p51 sig_type=std_logic lab=gnd}
N 20 240 20 240 {lab=gnd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=fi1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=x_fxb}
C {devices/lab_pin.sym} 240 270 0 0 {name=p53 sig_type=std_logic lab=x_fxb}
N 200 240 200 240 {lab=x_fx}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=x_fx}
N 240 210 240 210 {lab=vdd}
C {devices/lab_pin.sym} 240 210 0 0 {name=p55 sig_type=std_logic lab=vdd}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 240 0 0 {name=fn1pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 270 460 270 {lab=x_fn1m}
C {devices/lab_pin.sym} 460 270 0 0 {name=p57 sig_type=std_logic lab=x_fn1m}
N 420 240 420 240 {lab=x_fxb}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=x_fxb}
N 460 210 460 210 {lab=vdd}
C {devices/lab_pin.sym} 460 210 0 0 {name=p59 sig_type=std_logic lab=vdd}
N 460 240 460 240 {lab=vdd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 240 0 0 {name=fn1pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 270 680 270 {lab=x_fv}
C {devices/lab_pin.sym} 680 270 0 0 {name=p61 sig_type=std_logic lab=x_fv}
N 640 240 640 240 {lab=rs}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=rs}
N 680 210 680 210 {lab=x_fn1m}
C {devices/lab_pin.sym} 680 210 0 0 {name=p63 sig_type=std_logic lab=x_fn1m}
N 680 240 680 240 {lab=vdd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=fn1na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=x_fv}
C {devices/lab_pin.sym} 900 210 0 0 {name=p65 sig_type=std_logic lab=x_fv}
N 860 240 860 240 {lab=x_fxb}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=x_fxb}
N 900 270 900 270 {lab=gnd}
C {devices/lab_pin.sym} 900 270 0 0 {name=p67 sig_type=std_logic lab=gnd}
N 900 240 900 240 {lab=gnd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 240 0 0 {name=fn1nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 210 1120 210 {lab=x_fv}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p69 sig_type=std_logic lab=x_fv}
N 1080 240 1080 240 {lab=rs}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=rs}
N 1120 270 1120 270 {lab=gnd}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p71 sig_type=std_logic lab=gnd}
N 1120 240 1120 240 {lab=gnd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 360 0 0 {name=ft3n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 330 20 330 {lab=x_fv}
C {devices/lab_pin.sym} 20 330 0 0 {name=p73 sig_type=std_logic lab=x_fv}
N -20 360 -20 360 {lab=x_fc}
C {devices/lab_pin.sym} -20 360 0 1 {name=p74 sig_type=std_logic lab=x_fc}
N 20 390 20 390 {lab=x_fy}
C {devices/lab_pin.sym} 20 390 0 0 {name=p75 sig_type=std_logic lab=x_fy}
N 20 360 20 360 {lab=gnd}
C {devices/lab_pin.sym} 20 360 0 0 {name=p76 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=ft3p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=x_fv}
C {devices/lab_pin.sym} 240 390 0 0 {name=p77 sig_type=std_logic lab=x_fv}
N 200 360 200 360 {lab=x_fcb}
C {devices/lab_pin.sym} 200 360 0 1 {name=p78 sig_type=std_logic lab=x_fcb}
N 240 330 240 330 {lab=x_fy}
C {devices/lab_pin.sym} 240 330 0 0 {name=p79 sig_type=std_logic lab=x_fy}
N 240 360 240 360 {lab=vdd}
C {devices/lab_pin.sym} 240 360 0 0 {name=p80 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 360 0 0 {name=ft4n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 330 460 330 {lab=q}
C {devices/lab_pin.sym} 460 330 0 0 {name=p81 sig_type=std_logic lab=q}
N 420 360 420 360 {lab=x_fcb}
C {devices/lab_pin.sym} 420 360 0 1 {name=p82 sig_type=std_logic lab=x_fcb}
N 460 390 460 390 {lab=x_fy}
C {devices/lab_pin.sym} 460 390 0 0 {name=p83 sig_type=std_logic lab=x_fy}
N 460 360 460 360 {lab=gnd}
C {devices/lab_pin.sym} 460 360 0 0 {name=p84 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=ft4p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=q}
C {devices/lab_pin.sym} 680 390 0 0 {name=p85 sig_type=std_logic lab=q}
N 640 360 640 360 {lab=x_fc}
C {devices/lab_pin.sym} 640 360 0 1 {name=p86 sig_type=std_logic lab=x_fc}
N 680 330 680 330 {lab=x_fy}
C {devices/lab_pin.sym} 680 330 0 0 {name=p87 sig_type=std_logic lab=x_fy}
N 680 360 680 360 {lab=vdd}
C {devices/lab_pin.sym} 680 360 0 0 {name=p88 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=fi2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=x_fyb}
C {devices/lab_pin.sym} 900 330 0 0 {name=p89 sig_type=std_logic lab=x_fyb}
N 860 360 860 360 {lab=x_fy}
C {devices/lab_pin.sym} 860 360 0 1 {name=p90 sig_type=std_logic lab=x_fy}
N 900 390 900 390 {lab=gnd}
C {devices/lab_pin.sym} 900 390 0 0 {name=p91 sig_type=std_logic lab=gnd}
N 900 360 900 360 {lab=gnd}
C {devices/lab_pin.sym} 900 360 0 0 {name=p92 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 360 0 0 {name=fi2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 390 1120 390 {lab=x_fyb}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p93 sig_type=std_logic lab=x_fyb}
N 1080 360 1080 360 {lab=x_fy}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p94 sig_type=std_logic lab=x_fy}
N 1120 330 1120 330 {lab=vdd}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p95 sig_type=std_logic lab=vdd}
N 1120 360 1120 360 {lab=vdd}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p96 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 480 0 0 {name=fn2pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 510 20 510 {lab=x_fn2m}
C {devices/lab_pin.sym} 20 510 0 0 {name=p97 sig_type=std_logic lab=x_fn2m}
N -20 480 -20 480 {lab=x_fyb}
C {devices/lab_pin.sym} -20 480 0 1 {name=p98 sig_type=std_logic lab=x_fyb}
N 20 450 20 450 {lab=vdd}
C {devices/lab_pin.sym} 20 450 0 0 {name=p99 sig_type=std_logic lab=vdd}
N 20 480 20 480 {lab=vdd}
C {devices/lab_pin.sym} 20 480 0 0 {name=p100 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 480 0 0 {name=fn2pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 510 240 510 {lab=q}
C {devices/lab_pin.sym} 240 510 0 0 {name=p101 sig_type=std_logic lab=q}
N 200 480 200 480 {lab=rs}
C {devices/lab_pin.sym} 200 480 0 1 {name=p102 sig_type=std_logic lab=rs}
N 240 450 240 450 {lab=x_fn2m}
C {devices/lab_pin.sym} 240 450 0 0 {name=p103 sig_type=std_logic lab=x_fn2m}
N 240 480 240 480 {lab=vdd}
C {devices/lab_pin.sym} 240 480 0 0 {name=p104 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 480 0 0 {name=fn2na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 450 460 450 {lab=q}
C {devices/lab_pin.sym} 460 450 0 0 {name=p105 sig_type=std_logic lab=q}
N 420 480 420 480 {lab=x_fyb}
C {devices/lab_pin.sym} 420 480 0 1 {name=p106 sig_type=std_logic lab=x_fyb}
N 460 510 460 510 {lab=gnd}
C {devices/lab_pin.sym} 460 510 0 0 {name=p107 sig_type=std_logic lab=gnd}
N 460 480 460 480 {lab=gnd}
C {devices/lab_pin.sym} 460 480 0 0 {name=p108 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 480 0 0 {name=fn2nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 450 680 450 {lab=q}
C {devices/lab_pin.sym} 680 450 0 0 {name=p109 sig_type=std_logic lab=q}
N 640 480 640 480 {lab=rs}
C {devices/lab_pin.sym} 640 480 0 1 {name=p110 sig_type=std_logic lab=rs}
N 680 510 680 510 {lab=gnd}
C {devices/lab_pin.sym} 680 510 0 0 {name=p111 sig_type=std_logic lab=gnd}
N 680 480 680 480 {lab=gnd}
C {devices/lab_pin.sym} 680 480 0 0 {name=p112 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 480 0 0 {name=qin
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 450 900 450 {lab=qb}
C {devices/lab_pin.sym} 900 450 0 0 {name=p113 sig_type=std_logic lab=qb}
N 860 480 860 480 {lab=q}
C {devices/lab_pin.sym} 860 480 0 1 {name=p114 sig_type=std_logic lab=q}
N 900 510 900 510 {lab=gnd}
C {devices/lab_pin.sym} 900 510 0 0 {name=p115 sig_type=std_logic lab=gnd}
N 900 480 900 480 {lab=gnd}
C {devices/lab_pin.sym} 900 480 0 0 {name=p116 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 480 0 0 {name=qip
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 510 1120 510 {lab=qb}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p117 sig_type=std_logic lab=qb}
N 1080 480 1080 480 {lab=q}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p118 sig_type=std_logic lab=q}
N 1120 450 1120 450 {lab=vdd}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p119 sig_type=std_logic lab=vdd}
N 1120 480 1120 480 {lab=vdd}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p120 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 600 0 0 {name=rsn
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 570 20 570 {lab=rp}
C {devices/lab_pin.sym} 20 570 0 0 {name=p121 sig_type=std_logic lab=rp}
N -20 600 -20 600 {lab=qb}
C {devices/lab_pin.sym} -20 600 0 1 {name=p122 sig_type=std_logic lab=qb}
N 20 630 20 630 {lab=gnd}
C {devices/lab_pin.sym} 20 630 0 0 {name=p123 sig_type=std_logic lab=gnd}
N 20 600 20 600 {lab=gnd}
C {devices/lab_pin.sym} 20 600 0 0 {name=p124 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 600 0 0 {name=ch
w=8u
l=2u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 630 240 630 {lab=rp}
C {devices/lab_pin.sym} 240 630 0 0 {name=p125 sig_type=std_logic lab=rp}
N 200 600 200 600 {lab=pbias}
C {devices/lab_pin.sym} 200 600 0 1 {name=p126 sig_type=std_logic lab=pbias}
N 240 570 240 570 {lab=vdd}
C {devices/lab_pin.sym} 240 570 0 0 {name=p127 sig_type=std_logic lab=vdd}
N 240 600 240 600 {lab=vdd}
C {devices/lab_pin.sym} 240 600 0 0 {name=p128 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 600 0 0 {name=c1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 570 460 570 {lab=c1n}
C {devices/lab_pin.sym} 460 570 0 0 {name=p129 sig_type=std_logic lab=c1n}
N 420 600 420 600 {lab=rp}
C {devices/lab_pin.sym} 420 600 0 1 {name=p130 sig_type=std_logic lab=rp}
N 460 630 460 630 {lab=gnd}
C {devices/lab_pin.sym} 460 630 0 0 {name=p131 sig_type=std_logic lab=gnd}
N 460 600 460 600 {lab=gnd}
C {devices/lab_pin.sym} 460 600 0 0 {name=p132 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 600 0 0 {name=c1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 630 680 630 {lab=c1n}
C {devices/lab_pin.sym} 680 630 0 0 {name=p133 sig_type=std_logic lab=c1n}
N 640 600 640 600 {lab=rp}
C {devices/lab_pin.sym} 640 600 0 1 {name=p134 sig_type=std_logic lab=rp}
N 680 570 680 570 {lab=vdd}
C {devices/lab_pin.sym} 680 570 0 0 {name=p135 sig_type=std_logic lab=vdd}
N 680 600 680 600 {lab=vdd}
C {devices/lab_pin.sym} 680 600 0 0 {name=p136 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 600 0 0 {name=c2n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 570 900 570 {lab=strobe}
C {devices/lab_pin.sym} 900 570 0 0 {name=p137 sig_type=std_logic lab=strobe}
N 860 600 860 600 {lab=c1n}
C {devices/lab_pin.sym} 860 600 0 1 {name=p138 sig_type=std_logic lab=c1n}
N 900 630 900 630 {lab=gnd}
C {devices/lab_pin.sym} 900 630 0 0 {name=p139 sig_type=std_logic lab=gnd}
N 900 600 900 600 {lab=gnd}
C {devices/lab_pin.sym} 900 600 0 0 {name=p140 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 600 0 0 {name=c2p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 630 1120 630 {lab=strobe}
C {devices/lab_pin.sym} 1120 630 0 0 {name=p141 sig_type=std_logic lab=strobe}
N 1080 600 1080 600 {lab=c1n}
C {devices/lab_pin.sym} 1080 600 0 1 {name=p142 sig_type=std_logic lab=c1n}
N 1120 570 1120 570 {lab=vdd}
C {devices/lab_pin.sym} 1120 570 0 0 {name=p143 sig_type=std_logic lab=vdd}
N 1120 600 1120 600 {lab=vdd}
C {devices/lab_pin.sym} 1120 600 0 0 {name=p144 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 720 0 0 {name=d1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 690 20 690 {lab=d1n}
C {devices/lab_pin.sym} 20 690 0 0 {name=p145 sig_type=std_logic lab=d1n}
N -20 720 -20 720 {lab=strobe}
C {devices/lab_pin.sym} -20 720 0 1 {name=p146 sig_type=std_logic lab=strobe}
N 20 750 20 750 {lab=gnd}
C {devices/lab_pin.sym} 20 750 0 0 {name=p147 sig_type=std_logic lab=gnd}
N 20 720 20 720 {lab=gnd}
C {devices/lab_pin.sym} 20 720 0 0 {name=p148 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 720 0 0 {name=d1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 750 240 750 {lab=d1n}
C {devices/lab_pin.sym} 240 750 0 0 {name=p149 sig_type=std_logic lab=d1n}
N 200 720 200 720 {lab=strobe}
C {devices/lab_pin.sym} 200 720 0 1 {name=p150 sig_type=std_logic lab=strobe}
N 240 690 240 690 {lab=vdd}
C {devices/lab_pin.sym} 240 690 0 0 {name=p151 sig_type=std_logic lab=vdd}
N 240 720 240 720 {lab=vdd}
C {devices/lab_pin.sym} 240 720 0 0 {name=p152 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 720 0 0 {name=d2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 690 460 690 {lab=rs}
C {devices/lab_pin.sym} 460 690 0 0 {name=p153 sig_type=std_logic lab=rs}
N 420 720 420 720 {lab=d1n}
C {devices/lab_pin.sym} 420 720 0 1 {name=p154 sig_type=std_logic lab=d1n}
N 460 750 460 750 {lab=gnd}
C {devices/lab_pin.sym} 460 750 0 0 {name=p155 sig_type=std_logic lab=gnd}
N 460 720 460 720 {lab=gnd}
C {devices/lab_pin.sym} 460 720 0 0 {name=p156 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 720 0 0 {name=d2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 750 680 750 {lab=rs}
C {devices/lab_pin.sym} 680 750 0 0 {name=p157 sig_type=std_logic lab=rs}
N 640 720 640 720 {lab=d1n}
C {devices/lab_pin.sym} 640 720 0 1 {name=p158 sig_type=std_logic lab=d1n}
N 680 690 680 690 {lab=vdd}
C {devices/lab_pin.sym} 680 690 0 0 {name=p159 sig_type=std_logic lab=vdd}
N 680 720 680 720 {lab=vdd}
C {devices/lab_pin.sym} 680 720 0 0 {name=p160 sig_type=std_logic lab=vdd}
C {sg13g2_pr/cap_cmim.sym} 880 720 0 0 {name=cr
model=cap_cmim
lvs_model=cmim
w=4.640000e-06
l=4.640000e-06
m=1
mm_ok=1
spiceprefix=X
}
N 880 690 880 690 {lab=rp}
C {devices/lab_pin.sym} 880 690 0 0 {name=p161 sig_type=std_logic lab=rp}
N 880 750 880 750 {lab=gnd}
C {devices/lab_pin.sym} 880 750 0 0 {name=p162 sig_type=std_logic lab=gnd}
