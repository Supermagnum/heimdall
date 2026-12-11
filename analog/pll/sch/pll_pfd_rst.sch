v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=up lab=up}
C {devices/iopin.sym} -200 -80 0 0 {name=dn lab=dn}
C {devices/iopin.sym} -200 -120 0 0 {name=porb lab=porb}
C {devices/iopin.sym} -200 -160 0 0 {name=rst lab=rst}
C {devices/iopin.sym} -200 -200 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -240 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a PFD reset delay}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=rapa
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=x_r0}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=x_r0}
N -20 0 -20 0 {lab=up}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=up}
N 20 -30 20 -30 {lab=vdd}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=vdd}
N 20 0 20 0 {lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=rapb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=x_r0}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=x_r0}
N 200 0 200 0 {lab=dn}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=dn}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=rana
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=x_r0}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=x_r0}
N 420 0 420 0 {lab=up}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=up}
N 460 30 460 30 {lab=x_ram}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=x_ram}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=ranb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=x_ram}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=x_ram}
N 640 0 640 0 {lab=dn}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=dn}
N 680 30 680 30 {lab=gnd}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=gnd}
N 680 0 680 0 {lab=gnd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=rd0n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=x_r1}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=x_r1}
N 860 0 860 0 {lab=x_r0}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=x_r0}
N 900 30 900 30 {lab=gnd}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=gnd}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=rd0p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=x_r1}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=x_r1}
N 1080 0 1080 0 {lab=x_r0}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=x_r0}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=rd1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 90 20 90 {lab=x_r2}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=x_r2}
N -20 120 -20 120 {lab=x_r1}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=x_r1}
N 20 150 20 150 {lab=gnd}
C {devices/lab_pin.sym} 20 150 0 0 {name=p27 sig_type=std_logic lab=gnd}
N 20 120 20 120 {lab=gnd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=rd1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=x_r2}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=x_r2}
N 200 120 200 120 {lab=x_r1}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=x_r1}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 120 0 0 {name=rd2pa
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 150 460 150 {lab=rst}
C {devices/lab_pin.sym} 460 150 0 0 {name=p33 sig_type=std_logic lab=rst}
N 420 120 420 120 {lab=x_r2}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=x_r2}
N 460 90 460 90 {lab=vdd}
C {devices/lab_pin.sym} 460 90 0 0 {name=p35 sig_type=std_logic lab=vdd}
N 460 120 460 120 {lab=vdd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=rd2pb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=rst}
C {devices/lab_pin.sym} 680 150 0 0 {name=p37 sig_type=std_logic lab=rst}
N 640 120 640 120 {lab=porb}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=porb}
N 680 90 680 90 {lab=vdd}
C {devices/lab_pin.sym} 680 90 0 0 {name=p39 sig_type=std_logic lab=vdd}
N 680 120 680 120 {lab=vdd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=rd2na
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=rst}
C {devices/lab_pin.sym} 900 90 0 0 {name=p41 sig_type=std_logic lab=rst}
N 860 120 860 120 {lab=x_r2}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=x_r2}
N 900 150 900 150 {lab=x_rd2m}
C {devices/lab_pin.sym} 900 150 0 0 {name=p43 sig_type=std_logic lab=x_rd2m}
N 900 120 900 120 {lab=gnd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 120 0 0 {name=rd2nb
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 90 1120 90 {lab=x_rd2m}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p45 sig_type=std_logic lab=x_rd2m}
N 1080 120 1080 120 {lab=porb}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=porb}
N 1120 150 1120 150 {lab=gnd}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p47 sig_type=std_logic lab=gnd}
N 1120 120 1120 120 {lab=gnd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=gnd}
