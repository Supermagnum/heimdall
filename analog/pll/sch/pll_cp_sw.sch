v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vt lab=vt}
C {devices/iopin.sym} -200 -80 0 0 {name=vdm lab=vdm}
C {devices/iopin.sym} -200 -120 0 0 {name=nz lab=nz}
C {devices/iopin.sym} -200 -160 0 0 {name=pz lab=pz}
C {devices/iopin.sym} -200 -200 0 0 {name=dnd lab=dnd}
C {devices/iopin.sym} -200 -240 0 0 {name=dnb lab=dnb}
C {devices/iopin.sym} -200 -280 0 0 {name=upb lab=upb}
C {devices/iopin.sym} -200 -320 0 0 {name=upd lab=upd}
C {devices/iopin.sym} -200 -360 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -400 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a CP switch core}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mn2
w=8u
l=0.13u
ng=5
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=vt}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=vt}
N -20 0 -20 0 {lab=dnd}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=dnd}
N 20 30 20 30 {lab=nz}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=nz}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mn3
w=8u
l=0.13u
ng=5
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=vdm}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=vdm}
N 200 0 200 0 {lab=dnb}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=dnb}
N 240 30 240 30 {lab=nz}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=nz}
N 240 0 240 0 {lab=gnd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 0 0 0 {name=mp2
w=24u
l=0.13u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 30 460 30 {lab=vt}
C {devices/lab_pin.sym} 460 30 0 0 {name=p9 sig_type=std_logic lab=vt}
N 420 0 420 0 {lab=upb}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=upb}
N 460 -30 460 -30 {lab=pz}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p11 sig_type=std_logic lab=pz}
N 460 0 460 0 {lab=vdd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=mp3
w=24u
l=0.13u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=vdm}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=vdm}
N 640 0 640 0 {lab=upd}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=upd}
N 680 -30 680 -30 {lab=pz}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=pz}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
