v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -200 -80 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -120 0 0 {name=en_bp lab=en_bp}
C {devices/iopin.sym} -200 -160 0 0 {name=en_bpb lab=en_bpb}
C {devices/iopin.sym} -200 -200 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_tg}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mn_bp
w=10.0u
l=0.13u
ng=4
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=nref0}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=nref0}
N -20 0 -20 0 {lab=en_bp}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=en_bp}
N 20 30 20 30 {lab=vref}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=vref}
N 20 0 20 0 {lab=vref}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vref}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=mp_bp
w=10.0u
l=0.13u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=nref0}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=nref0}
N 200 0 200 0 {lab=en_bpb}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=en_bpb}
N 240 -30 240 -30 {lab=vref}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vref}
N 240 0 240 0 {lab=vref}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vref}
