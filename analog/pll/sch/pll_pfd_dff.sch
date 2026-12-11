v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=ck lab=ck}
C {devices/iopin.sym} -200 -80 0 0 {name=r lab=r}
C {devices/iopin.sym} -200 -120 0 0 {name=q lab=q}
C {devices/iopin.sym} -200 -160 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -200 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a PFD reset DFF D=1}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=uc1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=x_ucb}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=x_ucb}
N -20 0 -20 0 {lab=ck}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=ck}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=uc1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=x_ucb}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=x_ucb}
N 200 0 200 0 {lab=ck}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=ck}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=uc2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=x_uc}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=x_uc}
N 420 0 420 0 {lab=x_ucb}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=x_ucb}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=uc2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=x_uc}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=x_uc}
N 640 0 640 0 {lab=x_ucb}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=x_ucb}
N 680 -30 680 -30 {lab=vdd}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=vdd}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=ut1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=vdd}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=vdd}
N 860 0 860 0 {lab=x_ucb}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=x_ucb}
N 900 30 900 30 {lab=x_ux}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=x_ux}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=ut1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=vdd}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=vdd}
N 1080 0 1080 0 {lab=x_uc}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=x_uc}
N 1120 -30 1120 -30 {lab=x_ux}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=x_ux}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=ut2n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 90 20 90 {lab=x_uv}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=x_uv}
N -20 120 -20 120 {lab=x_uc}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=x_uc}
N 20 150 20 150 {lab=x_ux}
C {devices/lab_pin.sym} 20 150 0 0 {name=p27 sig_type=std_logic lab=x_ux}
N 20 120 20 120 {lab=gnd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=ut2p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=x_uv}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=x_uv}
N 200 120 200 120 {lab=x_ucb}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=x_ucb}
N 240 90 240 90 {lab=x_ux}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=x_ux}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=ui1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=x_uxb}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=x_uxb}
N 420 120 420 120 {lab=x_ux}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=x_ux}
N 460 150 460 150 {lab=gnd}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=gnd}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=ui1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=x_uxb}
C {devices/lab_pin.sym} 680 150 0 0 {name=p37 sig_type=std_logic lab=x_uxb}
N 640 120 640 120 {lab=x_ux}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=x_ux}
N 680 90 680 90 {lab=vdd}
C {devices/lab_pin.sym} 680 90 0 0 {name=p39 sig_type=std_logic lab=vdd}
N 680 120 680 120 {lab=vdd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 120 0 0 {name=un1pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 150 900 150 {lab=x_un1m}
C {devices/lab_pin.sym} 900 150 0 0 {name=p41 sig_type=std_logic lab=x_un1m}
N 860 120 860 120 {lab=x_uxb}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=x_uxb}
N 900 90 900 90 {lab=vdd}
C {devices/lab_pin.sym} 900 90 0 0 {name=p43 sig_type=std_logic lab=vdd}
N 900 120 900 120 {lab=vdd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=un1pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=x_uv}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=x_uv}
N 1080 120 1080 120 {lab=r}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=r}
N 1120 90 1120 90 {lab=x_un1m}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=x_un1m}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=un1na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=x_uv}
C {devices/lab_pin.sym} 20 210 0 0 {name=p49 sig_type=std_logic lab=x_uv}
N -20 240 -20 240 {lab=x_uxb}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=x_uxb}
N 20 270 20 270 {lab=gnd}
C {devices/lab_pin.sym} 20 270 0 0 {name=p51 sig_type=std_logic lab=gnd}
N 20 240 20 240 {lab=gnd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 240 0 0 {name=un1nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 210 240 210 {lab=x_uv}
C {devices/lab_pin.sym} 240 210 0 0 {name=p53 sig_type=std_logic lab=x_uv}
N 200 240 200 240 {lab=r}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=r}
N 240 270 240 270 {lab=gnd}
C {devices/lab_pin.sym} 240 270 0 0 {name=p55 sig_type=std_logic lab=gnd}
N 240 240 240 240 {lab=gnd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=ut3n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=x_uv}
C {devices/lab_pin.sym} 460 210 0 0 {name=p57 sig_type=std_logic lab=x_uv}
N 420 240 420 240 {lab=x_uc}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=x_uc}
N 460 270 460 270 {lab=x_uy}
C {devices/lab_pin.sym} 460 270 0 0 {name=p59 sig_type=std_logic lab=x_uy}
N 460 240 460 240 {lab=gnd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 240 0 0 {name=ut3p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 270 680 270 {lab=x_uv}
C {devices/lab_pin.sym} 680 270 0 0 {name=p61 sig_type=std_logic lab=x_uv}
N 640 240 640 240 {lab=x_ucb}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=x_ucb}
N 680 210 680 210 {lab=x_uy}
C {devices/lab_pin.sym} 680 210 0 0 {name=p63 sig_type=std_logic lab=x_uy}
N 680 240 680 240 {lab=vdd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=ut4n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=q}
C {devices/lab_pin.sym} 900 210 0 0 {name=p65 sig_type=std_logic lab=q}
N 860 240 860 240 {lab=x_ucb}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=x_ucb}
N 900 270 900 270 {lab=x_uy}
C {devices/lab_pin.sym} 900 270 0 0 {name=p67 sig_type=std_logic lab=x_uy}
N 900 240 900 240 {lab=gnd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 240 0 0 {name=ut4p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 270 1120 270 {lab=q}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p69 sig_type=std_logic lab=q}
N 1080 240 1080 240 {lab=x_uc}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=x_uc}
N 1120 210 1120 210 {lab=x_uy}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p71 sig_type=std_logic lab=x_uy}
N 1120 240 1120 240 {lab=vdd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 360 0 0 {name=ui2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 330 20 330 {lab=x_uyb}
C {devices/lab_pin.sym} 20 330 0 0 {name=p73 sig_type=std_logic lab=x_uyb}
N -20 360 -20 360 {lab=x_uy}
C {devices/lab_pin.sym} -20 360 0 1 {name=p74 sig_type=std_logic lab=x_uy}
N 20 390 20 390 {lab=gnd}
C {devices/lab_pin.sym} 20 390 0 0 {name=p75 sig_type=std_logic lab=gnd}
N 20 360 20 360 {lab=gnd}
C {devices/lab_pin.sym} 20 360 0 0 {name=p76 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=ui2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=x_uyb}
C {devices/lab_pin.sym} 240 390 0 0 {name=p77 sig_type=std_logic lab=x_uyb}
N 200 360 200 360 {lab=x_uy}
C {devices/lab_pin.sym} 200 360 0 1 {name=p78 sig_type=std_logic lab=x_uy}
N 240 330 240 330 {lab=vdd}
C {devices/lab_pin.sym} 240 330 0 0 {name=p79 sig_type=std_logic lab=vdd}
N 240 360 240 360 {lab=vdd}
C {devices/lab_pin.sym} 240 360 0 0 {name=p80 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 360 0 0 {name=un2pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 390 460 390 {lab=x_un2m}
C {devices/lab_pin.sym} 460 390 0 0 {name=p81 sig_type=std_logic lab=x_un2m}
N 420 360 420 360 {lab=x_uyb}
C {devices/lab_pin.sym} 420 360 0 1 {name=p82 sig_type=std_logic lab=x_uyb}
N 460 330 460 330 {lab=vdd}
C {devices/lab_pin.sym} 460 330 0 0 {name=p83 sig_type=std_logic lab=vdd}
N 460 360 460 360 {lab=vdd}
C {devices/lab_pin.sym} 460 360 0 0 {name=p84 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=un2pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=q}
C {devices/lab_pin.sym} 680 390 0 0 {name=p85 sig_type=std_logic lab=q}
N 640 360 640 360 {lab=r}
C {devices/lab_pin.sym} 640 360 0 1 {name=p86 sig_type=std_logic lab=r}
N 680 330 680 330 {lab=x_un2m}
C {devices/lab_pin.sym} 680 330 0 0 {name=p87 sig_type=std_logic lab=x_un2m}
N 680 360 680 360 {lab=vdd}
C {devices/lab_pin.sym} 680 360 0 0 {name=p88 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=un2na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=q}
C {devices/lab_pin.sym} 900 330 0 0 {name=p89 sig_type=std_logic lab=q}
N 860 360 860 360 {lab=x_uyb}
C {devices/lab_pin.sym} 860 360 0 1 {name=p90 sig_type=std_logic lab=x_uyb}
N 900 390 900 390 {lab=gnd}
C {devices/lab_pin.sym} 900 390 0 0 {name=p91 sig_type=std_logic lab=gnd}
N 900 360 900 360 {lab=gnd}
C {devices/lab_pin.sym} 900 360 0 0 {name=p92 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 360 0 0 {name=un2nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 330 1120 330 {lab=q}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p93 sig_type=std_logic lab=q}
N 1080 360 1080 360 {lab=r}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p94 sig_type=std_logic lab=r}
N 1120 390 1120 390 {lab=gnd}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p95 sig_type=std_logic lab=gnd}
N 1120 360 1120 360 {lab=gnd}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p96 sig_type=std_logic lab=gnd}
