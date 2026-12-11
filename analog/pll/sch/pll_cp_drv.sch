v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=up lab=up}
C {devices/iopin.sym} -200 -80 0 0 {name=dn lab=dn}
C {devices/iopin.sym} -200 -120 0 0 {name=upb lab=upb}
C {devices/iopin.sym} -200 -160 0 0 {name=upd lab=upd}
C {devices/iopin.sym} -200 -200 0 0 {name=dnb lab=dnb}
C {devices/iopin.sym} -200 -240 0 0 {name=dnd lab=dnd}
C {devices/iopin.sym} -200 -280 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -320 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a CP UP/DN complementary drivers}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=bu1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=x_up1}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=x_up1}
N -20 0 -20 0 {lab=up}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=up}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=bu1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=x_up1}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=x_up1}
N 200 0 200 0 {lab=up}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=up}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=bu2n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=upq}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=upq}
N 420 0 420 0 {lab=x_up1}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=x_up1}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=bu2p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=upq}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=upq}
N 640 0 640 0 {lab=x_up1}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=x_up1}
N 680 -30 680 -30 {lab=vdd}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=vdd}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=bd1n
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=x_dn1}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=x_dn1}
N 860 0 860 0 {lab=dn}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=dn}
N 900 30 900 30 {lab=gnd}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=gnd}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=bd1p
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=x_dn1}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=x_dn1}
N 1080 0 1080 0 {lab=dn}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=dn}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=bd2n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 90 20 90 {lab=dnq}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=dnq}
N -20 120 -20 120 {lab=x_dn1}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=x_dn1}
N 20 150 20 150 {lab=gnd}
C {devices/lab_pin.sym} 20 150 0 0 {name=p27 sig_type=std_logic lab=gnd}
N 20 120 20 120 {lab=gnd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=bd2p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=dnq}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=dnq}
N 200 120 200 120 {lab=x_dn1}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=x_dn1}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=sun
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=upb}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=upb}
N 420 120 420 120 {lab=upq}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=upq}
N 460 150 460 150 {lab=gnd}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=gnd}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=sup
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=upb}
C {devices/lab_pin.sym} 680 150 0 0 {name=p37 sig_type=std_logic lab=upb}
N 640 120 640 120 {lab=upq}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=upq}
N 680 90 680 90 {lab=vdd}
C {devices/lab_pin.sym} 680 90 0 0 {name=p39 sig_type=std_logic lab=vdd}
N 680 120 680 120 {lab=vdd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=sutn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=upd}
C {devices/lab_pin.sym} 900 90 0 0 {name=p41 sig_type=std_logic lab=upd}
N 860 120 860 120 {lab=vdd}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=vdd}
N 900 150 900 150 {lab=upq}
C {devices/lab_pin.sym} 900 150 0 0 {name=p43 sig_type=std_logic lab=upq}
N 900 120 900 120 {lab=gnd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=sutp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=upd}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=upd}
N 1080 120 1080 120 {lab=gnd}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=gnd}
N 1120 90 1120 90 {lab=upq}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=upq}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=sdn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=dnb}
C {devices/lab_pin.sym} 20 210 0 0 {name=p49 sig_type=std_logic lab=dnb}
N -20 240 -20 240 {lab=dnq}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=dnq}
N 20 270 20 270 {lab=gnd}
C {devices/lab_pin.sym} 20 270 0 0 {name=p51 sig_type=std_logic lab=gnd}
N 20 240 20 240 {lab=gnd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=sdp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=dnb}
C {devices/lab_pin.sym} 240 270 0 0 {name=p53 sig_type=std_logic lab=dnb}
N 200 240 200 240 {lab=dnq}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=dnq}
N 240 210 240 210 {lab=vdd}
C {devices/lab_pin.sym} 240 210 0 0 {name=p55 sig_type=std_logic lab=vdd}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=sdtn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=dnd}
C {devices/lab_pin.sym} 460 210 0 0 {name=p57 sig_type=std_logic lab=dnd}
N 420 240 420 240 {lab=vdd}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=vdd}
N 460 270 460 270 {lab=dnq}
C {devices/lab_pin.sym} 460 270 0 0 {name=p59 sig_type=std_logic lab=dnq}
N 460 240 460 240 {lab=gnd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 240 0 0 {name=sdtp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 270 680 270 {lab=dnd}
C {devices/lab_pin.sym} 680 270 0 0 {name=p61 sig_type=std_logic lab=dnd}
N 640 240 640 240 {lab=gnd}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=gnd}
N 680 210 680 210 {lab=dnq}
C {devices/lab_pin.sym} 680 210 0 0 {name=p63 sig_type=std_logic lab=dnq}
N 680 240 680 240 {lab=vdd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=vdd}
