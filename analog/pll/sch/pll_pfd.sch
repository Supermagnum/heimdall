v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=ref0 lab=ref0}
C {devices/iopin.sym} -200 -80 0 0 {name=div0 lab=div0}
C {devices/iopin.sym} -200 -120 0 0 {name=porb lab=porb}
C {devices/iopin.sym} -200 -160 0 0 {name=up lab=up}
C {devices/iopin.sym} -200 -200 0 0 {name=dn lab=dn}
C {devices/iopin.sym} -200 -240 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -280 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a phase-frequency detector}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=rb1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=ref1}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=ref1}
N -20 0 -20 0 {lab=ref0}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=ref0}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=rb1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=ref1}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=ref1}
N 200 0 200 0 {lab=ref0}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=ref0}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=rb2n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=ref}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=ref}
N 420 0 420 0 {lab=ref1}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=ref1}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=rb2p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=ref}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=ref}
N 640 0 640 0 {lab=ref1}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=ref1}
N 680 -30 680 -30 {lab=vdd}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=vdd}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=db1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=div1}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=div1}
N 860 0 860 0 {lab=div0}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=div0}
N 900 30 900 30 {lab=gnd}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=gnd}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=db1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=div1}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=div1}
N 1080 0 1080 0 {lab=div0}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=div0}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=db2n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 90 20 90 {lab=div}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=div}
N -20 120 -20 120 {lab=div1}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=div1}
N 20 150 20 150 {lab=gnd}
C {devices/lab_pin.sym} 20 150 0 0 {name=p27 sig_type=std_logic lab=gnd}
N 20 120 20 120 {lab=gnd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=db2p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=div}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=div}
N 200 120 200 120 {lab=div1}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=div1}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=fuc1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=x_fucb}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=x_fucb}
N 420 120 420 120 {lab=ref}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=ref}
N 460 150 460 150 {lab=gnd}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=gnd}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=fuc1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=x_fucb}
C {devices/lab_pin.sym} 680 150 0 0 {name=p37 sig_type=std_logic lab=x_fucb}
N 640 120 640 120 {lab=ref}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=ref}
N 680 90 680 90 {lab=vdd}
C {devices/lab_pin.sym} 680 90 0 0 {name=p39 sig_type=std_logic lab=vdd}
N 680 120 680 120 {lab=vdd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=fuc2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=x_fuc}
C {devices/lab_pin.sym} 900 90 0 0 {name=p41 sig_type=std_logic lab=x_fuc}
N 860 120 860 120 {lab=x_fucb}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=x_fucb}
N 900 150 900 150 {lab=gnd}
C {devices/lab_pin.sym} 900 150 0 0 {name=p43 sig_type=std_logic lab=gnd}
N 900 120 900 120 {lab=gnd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=fuc2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=x_fuc}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=x_fuc}
N 1080 120 1080 120 {lab=x_fucb}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=x_fucb}
N 1120 90 1120 90 {lab=vdd}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=vdd}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=fut1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=vdd}
C {devices/lab_pin.sym} 20 210 0 0 {name=p49 sig_type=std_logic lab=vdd}
N -20 240 -20 240 {lab=x_fucb}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=x_fucb}
N 20 270 20 270 {lab=x_fux}
C {devices/lab_pin.sym} 20 270 0 0 {name=p51 sig_type=std_logic lab=x_fux}
N 20 240 20 240 {lab=gnd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=fut1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=vdd}
C {devices/lab_pin.sym} 240 270 0 0 {name=p53 sig_type=std_logic lab=vdd}
N 200 240 200 240 {lab=x_fuc}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=x_fuc}
N 240 210 240 210 {lab=x_fux}
C {devices/lab_pin.sym} 240 210 0 0 {name=p55 sig_type=std_logic lab=x_fux}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=fut2n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=x_fuv}
C {devices/lab_pin.sym} 460 210 0 0 {name=p57 sig_type=std_logic lab=x_fuv}
N 420 240 420 240 {lab=x_fuc}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=x_fuc}
N 460 270 460 270 {lab=x_fux}
C {devices/lab_pin.sym} 460 270 0 0 {name=p59 sig_type=std_logic lab=x_fux}
N 460 240 460 240 {lab=gnd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 240 0 0 {name=fut2p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 270 680 270 {lab=x_fuv}
C {devices/lab_pin.sym} 680 270 0 0 {name=p61 sig_type=std_logic lab=x_fuv}
N 640 240 640 240 {lab=x_fucb}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=x_fucb}
N 680 210 680 210 {lab=x_fux}
C {devices/lab_pin.sym} 680 210 0 0 {name=p63 sig_type=std_logic lab=x_fux}
N 680 240 680 240 {lab=vdd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=fui1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=x_fuxb}
C {devices/lab_pin.sym} 900 210 0 0 {name=p65 sig_type=std_logic lab=x_fuxb}
N 860 240 860 240 {lab=x_fux}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=x_fux}
N 900 270 900 270 {lab=gnd}
C {devices/lab_pin.sym} 900 270 0 0 {name=p67 sig_type=std_logic lab=gnd}
N 900 240 900 240 {lab=gnd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 240 0 0 {name=fui1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 270 1120 270 {lab=x_fuxb}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p69 sig_type=std_logic lab=x_fuxb}
N 1080 240 1080 240 {lab=x_fux}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=x_fux}
N 1120 210 1120 210 {lab=vdd}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p71 sig_type=std_logic lab=vdd}
N 1120 240 1120 240 {lab=vdd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 360 0 0 {name=fun1pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 390 20 390 {lab=x_fun1m}
C {devices/lab_pin.sym} 20 390 0 0 {name=p73 sig_type=std_logic lab=x_fun1m}
N -20 360 -20 360 {lab=x_fuxb}
C {devices/lab_pin.sym} -20 360 0 1 {name=p74 sig_type=std_logic lab=x_fuxb}
N 20 330 20 330 {lab=vdd}
C {devices/lab_pin.sym} 20 330 0 0 {name=p75 sig_type=std_logic lab=vdd}
N 20 360 20 360 {lab=vdd}
C {devices/lab_pin.sym} 20 360 0 0 {name=p76 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=fun1pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=x_fuv}
C {devices/lab_pin.sym} 240 390 0 0 {name=p77 sig_type=std_logic lab=x_fuv}
N 200 360 200 360 {lab=rst}
C {devices/lab_pin.sym} 200 360 0 1 {name=p78 sig_type=std_logic lab=rst}
N 240 330 240 330 {lab=x_fun1m}
C {devices/lab_pin.sym} 240 330 0 0 {name=p79 sig_type=std_logic lab=x_fun1m}
N 240 360 240 360 {lab=vdd}
C {devices/lab_pin.sym} 240 360 0 0 {name=p80 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 360 0 0 {name=fun1na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 330 460 330 {lab=x_fuv}
C {devices/lab_pin.sym} 460 330 0 0 {name=p81 sig_type=std_logic lab=x_fuv}
N 420 360 420 360 {lab=x_fuxb}
C {devices/lab_pin.sym} 420 360 0 1 {name=p82 sig_type=std_logic lab=x_fuxb}
N 460 390 460 390 {lab=gnd}
C {devices/lab_pin.sym} 460 390 0 0 {name=p83 sig_type=std_logic lab=gnd}
N 460 360 460 360 {lab=gnd}
C {devices/lab_pin.sym} 460 360 0 0 {name=p84 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 360 0 0 {name=fun1nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 330 680 330 {lab=x_fuv}
C {devices/lab_pin.sym} 680 330 0 0 {name=p85 sig_type=std_logic lab=x_fuv}
N 640 360 640 360 {lab=rst}
C {devices/lab_pin.sym} 640 360 0 1 {name=p86 sig_type=std_logic lab=rst}
N 680 390 680 390 {lab=gnd}
C {devices/lab_pin.sym} 680 390 0 0 {name=p87 sig_type=std_logic lab=gnd}
N 680 360 680 360 {lab=gnd}
C {devices/lab_pin.sym} 680 360 0 0 {name=p88 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=fut3n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=x_fuv}
C {devices/lab_pin.sym} 900 330 0 0 {name=p89 sig_type=std_logic lab=x_fuv}
N 860 360 860 360 {lab=x_fuc}
C {devices/lab_pin.sym} 860 360 0 1 {name=p90 sig_type=std_logic lab=x_fuc}
N 900 390 900 390 {lab=x_fuy}
C {devices/lab_pin.sym} 900 390 0 0 {name=p91 sig_type=std_logic lab=x_fuy}
N 900 360 900 360 {lab=gnd}
C {devices/lab_pin.sym} 900 360 0 0 {name=p92 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 360 0 0 {name=fut3p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 390 1120 390 {lab=x_fuv}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p93 sig_type=std_logic lab=x_fuv}
N 1080 360 1080 360 {lab=x_fucb}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p94 sig_type=std_logic lab=x_fucb}
N 1120 330 1120 330 {lab=x_fuy}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p95 sig_type=std_logic lab=x_fuy}
N 1120 360 1120 360 {lab=vdd}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p96 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 480 0 0 {name=fut4n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 450 20 450 {lab=up}
C {devices/lab_pin.sym} 20 450 0 0 {name=p97 sig_type=std_logic lab=up}
N -20 480 -20 480 {lab=x_fucb}
C {devices/lab_pin.sym} -20 480 0 1 {name=p98 sig_type=std_logic lab=x_fucb}
N 20 510 20 510 {lab=x_fuy}
C {devices/lab_pin.sym} 20 510 0 0 {name=p99 sig_type=std_logic lab=x_fuy}
N 20 480 20 480 {lab=gnd}
C {devices/lab_pin.sym} 20 480 0 0 {name=p100 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 480 0 0 {name=fut4p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 510 240 510 {lab=up}
C {devices/lab_pin.sym} 240 510 0 0 {name=p101 sig_type=std_logic lab=up}
N 200 480 200 480 {lab=x_fuc}
C {devices/lab_pin.sym} 200 480 0 1 {name=p102 sig_type=std_logic lab=x_fuc}
N 240 450 240 450 {lab=x_fuy}
C {devices/lab_pin.sym} 240 450 0 0 {name=p103 sig_type=std_logic lab=x_fuy}
N 240 480 240 480 {lab=vdd}
C {devices/lab_pin.sym} 240 480 0 0 {name=p104 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 480 0 0 {name=fui2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 450 460 450 {lab=x_fuyb}
C {devices/lab_pin.sym} 460 450 0 0 {name=p105 sig_type=std_logic lab=x_fuyb}
N 420 480 420 480 {lab=x_fuy}
C {devices/lab_pin.sym} 420 480 0 1 {name=p106 sig_type=std_logic lab=x_fuy}
N 460 510 460 510 {lab=gnd}
C {devices/lab_pin.sym} 460 510 0 0 {name=p107 sig_type=std_logic lab=gnd}
N 460 480 460 480 {lab=gnd}
C {devices/lab_pin.sym} 460 480 0 0 {name=p108 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 480 0 0 {name=fui2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 510 680 510 {lab=x_fuyb}
C {devices/lab_pin.sym} 680 510 0 0 {name=p109 sig_type=std_logic lab=x_fuyb}
N 640 480 640 480 {lab=x_fuy}
C {devices/lab_pin.sym} 640 480 0 1 {name=p110 sig_type=std_logic lab=x_fuy}
N 680 450 680 450 {lab=vdd}
C {devices/lab_pin.sym} 680 450 0 0 {name=p111 sig_type=std_logic lab=vdd}
N 680 480 680 480 {lab=vdd}
C {devices/lab_pin.sym} 680 480 0 0 {name=p112 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 480 0 0 {name=fun2pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 510 900 510 {lab=x_fun2m}
C {devices/lab_pin.sym} 900 510 0 0 {name=p113 sig_type=std_logic lab=x_fun2m}
N 860 480 860 480 {lab=x_fuyb}
C {devices/lab_pin.sym} 860 480 0 1 {name=p114 sig_type=std_logic lab=x_fuyb}
N 900 450 900 450 {lab=vdd}
C {devices/lab_pin.sym} 900 450 0 0 {name=p115 sig_type=std_logic lab=vdd}
N 900 480 900 480 {lab=vdd}
C {devices/lab_pin.sym} 900 480 0 0 {name=p116 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 480 0 0 {name=fun2pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 510 1120 510 {lab=up}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p117 sig_type=std_logic lab=up}
N 1080 480 1080 480 {lab=rst}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p118 sig_type=std_logic lab=rst}
N 1120 450 1120 450 {lab=x_fun2m}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p119 sig_type=std_logic lab=x_fun2m}
N 1120 480 1120 480 {lab=vdd}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p120 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 600 0 0 {name=fun2na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 570 20 570 {lab=up}
C {devices/lab_pin.sym} 20 570 0 0 {name=p121 sig_type=std_logic lab=up}
N -20 600 -20 600 {lab=x_fuyb}
C {devices/lab_pin.sym} -20 600 0 1 {name=p122 sig_type=std_logic lab=x_fuyb}
N 20 630 20 630 {lab=gnd}
C {devices/lab_pin.sym} 20 630 0 0 {name=p123 sig_type=std_logic lab=gnd}
N 20 600 20 600 {lab=gnd}
C {devices/lab_pin.sym} 20 600 0 0 {name=p124 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 600 0 0 {name=fun2nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 570 240 570 {lab=up}
C {devices/lab_pin.sym} 240 570 0 0 {name=p125 sig_type=std_logic lab=up}
N 200 600 200 600 {lab=rst}
C {devices/lab_pin.sym} 200 600 0 1 {name=p126 sig_type=std_logic lab=rst}
N 240 630 240 630 {lab=gnd}
C {devices/lab_pin.sym} 240 630 0 0 {name=p127 sig_type=std_logic lab=gnd}
N 240 600 240 600 {lab=gnd}
C {devices/lab_pin.sym} 240 600 0 0 {name=p128 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 600 0 0 {name=fdc1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 570 460 570 {lab=x_fdcb}
C {devices/lab_pin.sym} 460 570 0 0 {name=p129 sig_type=std_logic lab=x_fdcb}
N 420 600 420 600 {lab=div}
C {devices/lab_pin.sym} 420 600 0 1 {name=p130 sig_type=std_logic lab=div}
N 460 630 460 630 {lab=gnd}
C {devices/lab_pin.sym} 460 630 0 0 {name=p131 sig_type=std_logic lab=gnd}
N 460 600 460 600 {lab=gnd}
C {devices/lab_pin.sym} 460 600 0 0 {name=p132 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 600 0 0 {name=fdc1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 630 680 630 {lab=x_fdcb}
C {devices/lab_pin.sym} 680 630 0 0 {name=p133 sig_type=std_logic lab=x_fdcb}
N 640 600 640 600 {lab=div}
C {devices/lab_pin.sym} 640 600 0 1 {name=p134 sig_type=std_logic lab=div}
N 680 570 680 570 {lab=vdd}
C {devices/lab_pin.sym} 680 570 0 0 {name=p135 sig_type=std_logic lab=vdd}
N 680 600 680 600 {lab=vdd}
C {devices/lab_pin.sym} 680 600 0 0 {name=p136 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 600 0 0 {name=fdc2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 570 900 570 {lab=x_fdc}
C {devices/lab_pin.sym} 900 570 0 0 {name=p137 sig_type=std_logic lab=x_fdc}
N 860 600 860 600 {lab=x_fdcb}
C {devices/lab_pin.sym} 860 600 0 1 {name=p138 sig_type=std_logic lab=x_fdcb}
N 900 630 900 630 {lab=gnd}
C {devices/lab_pin.sym} 900 630 0 0 {name=p139 sig_type=std_logic lab=gnd}
N 900 600 900 600 {lab=gnd}
C {devices/lab_pin.sym} 900 600 0 0 {name=p140 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 600 0 0 {name=fdc2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 630 1120 630 {lab=x_fdc}
C {devices/lab_pin.sym} 1120 630 0 0 {name=p141 sig_type=std_logic lab=x_fdc}
N 1080 600 1080 600 {lab=x_fdcb}
C {devices/lab_pin.sym} 1080 600 0 1 {name=p142 sig_type=std_logic lab=x_fdcb}
N 1120 570 1120 570 {lab=vdd}
C {devices/lab_pin.sym} 1120 570 0 0 {name=p143 sig_type=std_logic lab=vdd}
N 1120 600 1120 600 {lab=vdd}
C {devices/lab_pin.sym} 1120 600 0 0 {name=p144 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 720 0 0 {name=fdt1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 690 20 690 {lab=vdd}
C {devices/lab_pin.sym} 20 690 0 0 {name=p145 sig_type=std_logic lab=vdd}
N -20 720 -20 720 {lab=x_fdcb}
C {devices/lab_pin.sym} -20 720 0 1 {name=p146 sig_type=std_logic lab=x_fdcb}
N 20 750 20 750 {lab=x_fdx}
C {devices/lab_pin.sym} 20 750 0 0 {name=p147 sig_type=std_logic lab=x_fdx}
N 20 720 20 720 {lab=gnd}
C {devices/lab_pin.sym} 20 720 0 0 {name=p148 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 720 0 0 {name=fdt1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 750 240 750 {lab=vdd}
C {devices/lab_pin.sym} 240 750 0 0 {name=p149 sig_type=std_logic lab=vdd}
N 200 720 200 720 {lab=x_fdc}
C {devices/lab_pin.sym} 200 720 0 1 {name=p150 sig_type=std_logic lab=x_fdc}
N 240 690 240 690 {lab=x_fdx}
C {devices/lab_pin.sym} 240 690 0 0 {name=p151 sig_type=std_logic lab=x_fdx}
N 240 720 240 720 {lab=vdd}
C {devices/lab_pin.sym} 240 720 0 0 {name=p152 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 720 0 0 {name=fdt2n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 690 460 690 {lab=x_fdv}
C {devices/lab_pin.sym} 460 690 0 0 {name=p153 sig_type=std_logic lab=x_fdv}
N 420 720 420 720 {lab=x_fdc}
C {devices/lab_pin.sym} 420 720 0 1 {name=p154 sig_type=std_logic lab=x_fdc}
N 460 750 460 750 {lab=x_fdx}
C {devices/lab_pin.sym} 460 750 0 0 {name=p155 sig_type=std_logic lab=x_fdx}
N 460 720 460 720 {lab=gnd}
C {devices/lab_pin.sym} 460 720 0 0 {name=p156 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 720 0 0 {name=fdt2p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 750 680 750 {lab=x_fdv}
C {devices/lab_pin.sym} 680 750 0 0 {name=p157 sig_type=std_logic lab=x_fdv}
N 640 720 640 720 {lab=x_fdcb}
C {devices/lab_pin.sym} 640 720 0 1 {name=p158 sig_type=std_logic lab=x_fdcb}
N 680 690 680 690 {lab=x_fdx}
C {devices/lab_pin.sym} 680 690 0 0 {name=p159 sig_type=std_logic lab=x_fdx}
N 680 720 680 720 {lab=vdd}
C {devices/lab_pin.sym} 680 720 0 0 {name=p160 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 720 0 0 {name=fdi1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 690 900 690 {lab=x_fdxb}
C {devices/lab_pin.sym} 900 690 0 0 {name=p161 sig_type=std_logic lab=x_fdxb}
N 860 720 860 720 {lab=x_fdx}
C {devices/lab_pin.sym} 860 720 0 1 {name=p162 sig_type=std_logic lab=x_fdx}
N 900 750 900 750 {lab=gnd}
C {devices/lab_pin.sym} 900 750 0 0 {name=p163 sig_type=std_logic lab=gnd}
N 900 720 900 720 {lab=gnd}
C {devices/lab_pin.sym} 900 720 0 0 {name=p164 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 720 0 0 {name=fdi1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 750 1120 750 {lab=x_fdxb}
C {devices/lab_pin.sym} 1120 750 0 0 {name=p165 sig_type=std_logic lab=x_fdxb}
N 1080 720 1080 720 {lab=x_fdx}
C {devices/lab_pin.sym} 1080 720 0 1 {name=p166 sig_type=std_logic lab=x_fdx}
N 1120 690 1120 690 {lab=vdd}
C {devices/lab_pin.sym} 1120 690 0 0 {name=p167 sig_type=std_logic lab=vdd}
N 1120 720 1120 720 {lab=vdd}
C {devices/lab_pin.sym} 1120 720 0 0 {name=p168 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 840 0 0 {name=fdn1pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 870 20 870 {lab=x_fdn1m}
C {devices/lab_pin.sym} 20 870 0 0 {name=p169 sig_type=std_logic lab=x_fdn1m}
N -20 840 -20 840 {lab=x_fdxb}
C {devices/lab_pin.sym} -20 840 0 1 {name=p170 sig_type=std_logic lab=x_fdxb}
N 20 810 20 810 {lab=vdd}
C {devices/lab_pin.sym} 20 810 0 0 {name=p171 sig_type=std_logic lab=vdd}
N 20 840 20 840 {lab=vdd}
C {devices/lab_pin.sym} 20 840 0 0 {name=p172 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 840 0 0 {name=fdn1pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 870 240 870 {lab=x_fdv}
C {devices/lab_pin.sym} 240 870 0 0 {name=p173 sig_type=std_logic lab=x_fdv}
N 200 840 200 840 {lab=rst}
C {devices/lab_pin.sym} 200 840 0 1 {name=p174 sig_type=std_logic lab=rst}
N 240 810 240 810 {lab=x_fdn1m}
C {devices/lab_pin.sym} 240 810 0 0 {name=p175 sig_type=std_logic lab=x_fdn1m}
N 240 840 240 840 {lab=vdd}
C {devices/lab_pin.sym} 240 840 0 0 {name=p176 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 840 0 0 {name=fdn1na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 810 460 810 {lab=x_fdv}
C {devices/lab_pin.sym} 460 810 0 0 {name=p177 sig_type=std_logic lab=x_fdv}
N 420 840 420 840 {lab=x_fdxb}
C {devices/lab_pin.sym} 420 840 0 1 {name=p178 sig_type=std_logic lab=x_fdxb}
N 460 870 460 870 {lab=gnd}
C {devices/lab_pin.sym} 460 870 0 0 {name=p179 sig_type=std_logic lab=gnd}
N 460 840 460 840 {lab=gnd}
C {devices/lab_pin.sym} 460 840 0 0 {name=p180 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 840 0 0 {name=fdn1nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 810 680 810 {lab=x_fdv}
C {devices/lab_pin.sym} 680 810 0 0 {name=p181 sig_type=std_logic lab=x_fdv}
N 640 840 640 840 {lab=rst}
C {devices/lab_pin.sym} 640 840 0 1 {name=p182 sig_type=std_logic lab=rst}
N 680 870 680 870 {lab=gnd}
C {devices/lab_pin.sym} 680 870 0 0 {name=p183 sig_type=std_logic lab=gnd}
N 680 840 680 840 {lab=gnd}
C {devices/lab_pin.sym} 680 840 0 0 {name=p184 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 840 0 0 {name=fdt3n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 810 900 810 {lab=x_fdv}
C {devices/lab_pin.sym} 900 810 0 0 {name=p185 sig_type=std_logic lab=x_fdv}
N 860 840 860 840 {lab=x_fdc}
C {devices/lab_pin.sym} 860 840 0 1 {name=p186 sig_type=std_logic lab=x_fdc}
N 900 870 900 870 {lab=x_fdy}
C {devices/lab_pin.sym} 900 870 0 0 {name=p187 sig_type=std_logic lab=x_fdy}
N 900 840 900 840 {lab=gnd}
C {devices/lab_pin.sym} 900 840 0 0 {name=p188 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 840 0 0 {name=fdt3p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 870 1120 870 {lab=x_fdv}
C {devices/lab_pin.sym} 1120 870 0 0 {name=p189 sig_type=std_logic lab=x_fdv}
N 1080 840 1080 840 {lab=x_fdcb}
C {devices/lab_pin.sym} 1080 840 0 1 {name=p190 sig_type=std_logic lab=x_fdcb}
N 1120 810 1120 810 {lab=x_fdy}
C {devices/lab_pin.sym} 1120 810 0 0 {name=p191 sig_type=std_logic lab=x_fdy}
N 1120 840 1120 840 {lab=vdd}
C {devices/lab_pin.sym} 1120 840 0 0 {name=p192 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 960 0 0 {name=fdt4n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 930 20 930 {lab=dn}
C {devices/lab_pin.sym} 20 930 0 0 {name=p193 sig_type=std_logic lab=dn}
N -20 960 -20 960 {lab=x_fdcb}
C {devices/lab_pin.sym} -20 960 0 1 {name=p194 sig_type=std_logic lab=x_fdcb}
N 20 990 20 990 {lab=x_fdy}
C {devices/lab_pin.sym} 20 990 0 0 {name=p195 sig_type=std_logic lab=x_fdy}
N 20 960 20 960 {lab=gnd}
C {devices/lab_pin.sym} 20 960 0 0 {name=p196 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 960 0 0 {name=fdt4p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 990 240 990 {lab=dn}
C {devices/lab_pin.sym} 240 990 0 0 {name=p197 sig_type=std_logic lab=dn}
N 200 960 200 960 {lab=x_fdc}
C {devices/lab_pin.sym} 200 960 0 1 {name=p198 sig_type=std_logic lab=x_fdc}
N 240 930 240 930 {lab=x_fdy}
C {devices/lab_pin.sym} 240 930 0 0 {name=p199 sig_type=std_logic lab=x_fdy}
N 240 960 240 960 {lab=vdd}
C {devices/lab_pin.sym} 240 960 0 0 {name=p200 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 960 0 0 {name=fdi2n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 930 460 930 {lab=x_fdyb}
C {devices/lab_pin.sym} 460 930 0 0 {name=p201 sig_type=std_logic lab=x_fdyb}
N 420 960 420 960 {lab=x_fdy}
C {devices/lab_pin.sym} 420 960 0 1 {name=p202 sig_type=std_logic lab=x_fdy}
N 460 990 460 990 {lab=gnd}
C {devices/lab_pin.sym} 460 990 0 0 {name=p203 sig_type=std_logic lab=gnd}
N 460 960 460 960 {lab=gnd}
C {devices/lab_pin.sym} 460 960 0 0 {name=p204 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 960 0 0 {name=fdi2p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 990 680 990 {lab=x_fdyb}
C {devices/lab_pin.sym} 680 990 0 0 {name=p205 sig_type=std_logic lab=x_fdyb}
N 640 960 640 960 {lab=x_fdy}
C {devices/lab_pin.sym} 640 960 0 1 {name=p206 sig_type=std_logic lab=x_fdy}
N 680 930 680 930 {lab=vdd}
C {devices/lab_pin.sym} 680 930 0 0 {name=p207 sig_type=std_logic lab=vdd}
N 680 960 680 960 {lab=vdd}
C {devices/lab_pin.sym} 680 960 0 0 {name=p208 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 960 0 0 {name=fdn2pa
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 990 900 990 {lab=x_fdn2m}
C {devices/lab_pin.sym} 900 990 0 0 {name=p209 sig_type=std_logic lab=x_fdn2m}
N 860 960 860 960 {lab=x_fdyb}
C {devices/lab_pin.sym} 860 960 0 1 {name=p210 sig_type=std_logic lab=x_fdyb}
N 900 930 900 930 {lab=vdd}
C {devices/lab_pin.sym} 900 930 0 0 {name=p211 sig_type=std_logic lab=vdd}
N 900 960 900 960 {lab=vdd}
C {devices/lab_pin.sym} 900 960 0 0 {name=p212 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 960 0 0 {name=fdn2pb
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 990 1120 990 {lab=dn}
C {devices/lab_pin.sym} 1120 990 0 0 {name=p213 sig_type=std_logic lab=dn}
N 1080 960 1080 960 {lab=rst}
C {devices/lab_pin.sym} 1080 960 0 1 {name=p214 sig_type=std_logic lab=rst}
N 1120 930 1120 930 {lab=x_fdn2m}
C {devices/lab_pin.sym} 1120 930 0 0 {name=p215 sig_type=std_logic lab=x_fdn2m}
N 1120 960 1120 960 {lab=vdd}
C {devices/lab_pin.sym} 1120 960 0 0 {name=p216 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1080 0 0 {name=fdn2na
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1050 20 1050 {lab=dn}
C {devices/lab_pin.sym} 20 1050 0 0 {name=p217 sig_type=std_logic lab=dn}
N -20 1080 -20 1080 {lab=x_fdyb}
C {devices/lab_pin.sym} -20 1080 0 1 {name=p218 sig_type=std_logic lab=x_fdyb}
N 20 1110 20 1110 {lab=gnd}
C {devices/lab_pin.sym} 20 1110 0 0 {name=p219 sig_type=std_logic lab=gnd}
N 20 1080 20 1080 {lab=gnd}
C {devices/lab_pin.sym} 20 1080 0 0 {name=p220 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1080 0 0 {name=fdn2nb
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1050 240 1050 {lab=dn}
C {devices/lab_pin.sym} 240 1050 0 0 {name=p221 sig_type=std_logic lab=dn}
N 200 1080 200 1080 {lab=rst}
C {devices/lab_pin.sym} 200 1080 0 1 {name=p222 sig_type=std_logic lab=rst}
N 240 1110 240 1110 {lab=gnd}
C {devices/lab_pin.sym} 240 1110 0 0 {name=p223 sig_type=std_logic lab=gnd}
N 240 1080 240 1080 {lab=gnd}
C {devices/lab_pin.sym} 240 1080 0 0 {name=p224 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 1080 0 0 {name=rapa
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 1110 460 1110 {lab=x_r0}
C {devices/lab_pin.sym} 460 1110 0 0 {name=p225 sig_type=std_logic lab=x_r0}
N 420 1080 420 1080 {lab=up}
C {devices/lab_pin.sym} 420 1080 0 1 {name=p226 sig_type=std_logic lab=up}
N 460 1050 460 1050 {lab=vdd}
C {devices/lab_pin.sym} 460 1050 0 0 {name=p227 sig_type=std_logic lab=vdd}
N 460 1080 460 1080 {lab=vdd}
C {devices/lab_pin.sym} 460 1080 0 0 {name=p228 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 1080 0 0 {name=rapb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 1110 680 1110 {lab=x_r0}
C {devices/lab_pin.sym} 680 1110 0 0 {name=p229 sig_type=std_logic lab=x_r0}
N 640 1080 640 1080 {lab=dn}
C {devices/lab_pin.sym} 640 1080 0 1 {name=p230 sig_type=std_logic lab=dn}
N 680 1050 680 1050 {lab=vdd}
C {devices/lab_pin.sym} 680 1050 0 0 {name=p231 sig_type=std_logic lab=vdd}
N 680 1080 680 1080 {lab=vdd}
C {devices/lab_pin.sym} 680 1080 0 0 {name=p232 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1080 0 0 {name=rana
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1050 900 1050 {lab=x_r0}
C {devices/lab_pin.sym} 900 1050 0 0 {name=p233 sig_type=std_logic lab=x_r0}
N 860 1080 860 1080 {lab=up}
C {devices/lab_pin.sym} 860 1080 0 1 {name=p234 sig_type=std_logic lab=up}
N 900 1110 900 1110 {lab=x_ram}
C {devices/lab_pin.sym} 900 1110 0 0 {name=p235 sig_type=std_logic lab=x_ram}
N 900 1080 900 1080 {lab=gnd}
C {devices/lab_pin.sym} 900 1080 0 0 {name=p236 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1080 0 0 {name=ranb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1050 1120 1050 {lab=x_ram}
C {devices/lab_pin.sym} 1120 1050 0 0 {name=p237 sig_type=std_logic lab=x_ram}
N 1080 1080 1080 1080 {lab=dn}
C {devices/lab_pin.sym} 1080 1080 0 1 {name=p238 sig_type=std_logic lab=dn}
N 1120 1110 1120 1110 {lab=gnd}
C {devices/lab_pin.sym} 1120 1110 0 0 {name=p239 sig_type=std_logic lab=gnd}
N 1120 1080 1120 1080 {lab=gnd}
C {devices/lab_pin.sym} 1120 1080 0 0 {name=p240 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1200 0 0 {name=rd0n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1170 20 1170 {lab=x_r1}
C {devices/lab_pin.sym} 20 1170 0 0 {name=p241 sig_type=std_logic lab=x_r1}
N -20 1200 -20 1200 {lab=x_r0}
C {devices/lab_pin.sym} -20 1200 0 1 {name=p242 sig_type=std_logic lab=x_r0}
N 20 1230 20 1230 {lab=gnd}
C {devices/lab_pin.sym} 20 1230 0 0 {name=p243 sig_type=std_logic lab=gnd}
N 20 1200 20 1200 {lab=gnd}
C {devices/lab_pin.sym} 20 1200 0 0 {name=p244 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 1200 0 0 {name=rd0p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 1230 240 1230 {lab=x_r1}
C {devices/lab_pin.sym} 240 1230 0 0 {name=p245 sig_type=std_logic lab=x_r1}
N 200 1200 200 1200 {lab=x_r0}
C {devices/lab_pin.sym} 200 1200 0 1 {name=p246 sig_type=std_logic lab=x_r0}
N 240 1170 240 1170 {lab=vdd}
C {devices/lab_pin.sym} 240 1170 0 0 {name=p247 sig_type=std_logic lab=vdd}
N 240 1200 240 1200 {lab=vdd}
C {devices/lab_pin.sym} 240 1200 0 0 {name=p248 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1200 0 0 {name=rd1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1170 460 1170 {lab=x_r2}
C {devices/lab_pin.sym} 460 1170 0 0 {name=p249 sig_type=std_logic lab=x_r2}
N 420 1200 420 1200 {lab=x_r1}
C {devices/lab_pin.sym} 420 1200 0 1 {name=p250 sig_type=std_logic lab=x_r1}
N 460 1230 460 1230 {lab=gnd}
C {devices/lab_pin.sym} 460 1230 0 0 {name=p251 sig_type=std_logic lab=gnd}
N 460 1200 460 1200 {lab=gnd}
C {devices/lab_pin.sym} 460 1200 0 0 {name=p252 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 1200 0 0 {name=rd1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 1230 680 1230 {lab=x_r2}
C {devices/lab_pin.sym} 680 1230 0 0 {name=p253 sig_type=std_logic lab=x_r2}
N 640 1200 640 1200 {lab=x_r1}
C {devices/lab_pin.sym} 640 1200 0 1 {name=p254 sig_type=std_logic lab=x_r1}
N 680 1170 680 1170 {lab=vdd}
C {devices/lab_pin.sym} 680 1170 0 0 {name=p255 sig_type=std_logic lab=vdd}
N 680 1200 680 1200 {lab=vdd}
C {devices/lab_pin.sym} 680 1200 0 0 {name=p256 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 1200 0 0 {name=rd2pa
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 1230 900 1230 {lab=rst}
C {devices/lab_pin.sym} 900 1230 0 0 {name=p257 sig_type=std_logic lab=rst}
N 860 1200 860 1200 {lab=x_r2}
C {devices/lab_pin.sym} 860 1200 0 1 {name=p258 sig_type=std_logic lab=x_r2}
N 900 1170 900 1170 {lab=vdd}
C {devices/lab_pin.sym} 900 1170 0 0 {name=p259 sig_type=std_logic lab=vdd}
N 900 1200 900 1200 {lab=vdd}
C {devices/lab_pin.sym} 900 1200 0 0 {name=p260 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 1200 0 0 {name=rd2pb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 1230 1120 1230 {lab=rst}
C {devices/lab_pin.sym} 1120 1230 0 0 {name=p261 sig_type=std_logic lab=rst}
N 1080 1200 1080 1200 {lab=porb}
C {devices/lab_pin.sym} 1080 1200 0 1 {name=p262 sig_type=std_logic lab=porb}
N 1120 1170 1120 1170 {lab=vdd}
C {devices/lab_pin.sym} 1120 1170 0 0 {name=p263 sig_type=std_logic lab=vdd}
N 1120 1200 1120 1200 {lab=vdd}
C {devices/lab_pin.sym} 1120 1200 0 0 {name=p264 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1320 0 0 {name=rd2na
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1290 20 1290 {lab=rst}
C {devices/lab_pin.sym} 20 1290 0 0 {name=p265 sig_type=std_logic lab=rst}
N -20 1320 -20 1320 {lab=x_r2}
C {devices/lab_pin.sym} -20 1320 0 1 {name=p266 sig_type=std_logic lab=x_r2}
N 20 1350 20 1350 {lab=x_rd2m}
C {devices/lab_pin.sym} 20 1350 0 0 {name=p267 sig_type=std_logic lab=x_rd2m}
N 20 1320 20 1320 {lab=gnd}
C {devices/lab_pin.sym} 20 1320 0 0 {name=p268 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1320 0 0 {name=rd2nb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1290 240 1290 {lab=x_rd2m}
C {devices/lab_pin.sym} 240 1290 0 0 {name=p269 sig_type=std_logic lab=x_rd2m}
N 200 1320 200 1320 {lab=porb}
C {devices/lab_pin.sym} 200 1320 0 1 {name=p270 sig_type=std_logic lab=porb}
N 240 1350 240 1350 {lab=gnd}
C {devices/lab_pin.sym} 240 1350 0 0 {name=p271 sig_type=std_logic lab=gnd}
N 240 1320 240 1320 {lab=gnd}
C {devices/lab_pin.sym} 240 1320 0 0 {name=p272 sig_type=std_logic lab=gnd}
