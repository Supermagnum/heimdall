v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.2"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_bias}
C {devices/iopin.sym} -200 0 0 0 {name=io1 lab=vg}
N -200 0 -200 0 {lab=vg}
C {devices/lab_pin.sym} -200 0 0 0 {name=p2 sig_type=std_logic lab=vg}
C {devices/iopin.sym} -200 -40 0 0 {name=io3 lab=vcas}
N -200 -40 -200 -40 {lab=vcas}
C {devices/lab_pin.sym} -200 -40 0 0 {name=p4 sig_type=std_logic lab=vcas}
C {devices/iopin.sym} -200 -80 0 0 {name=io5 lab=vss}
N -200 -80 -200 -80 {lab=vss}
C {devices/lab_pin.sym} -200 -80 0 0 {name=p6 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mref
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 20 -30 20 -30 {lab=vg}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p7 sig_type=std_logic lab=vg}
N -20 0 -20 0 {lab=vg}
C {devices/lab_pin.sym} -20 0 1 0 {name=p8 sig_type=std_logic lab=vg}
N 20 30 20 30 {lab=vss}
C {devices/lab_pin.sym} 20 30 0 0 {name=p9 sig_type=std_logic lab=vss}
N 20 0 20 0 {lab=vss}
C {devices/lab_pin.sym} 20 0 0 0 {name=p10 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 180 40 0 0 {name=mcref_s
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 200 10 200 10 {lab=ncref}
C {devices/lab_pin.sym} 200 10 0 0 {name=p11 sig_type=std_logic lab=ncref}
N 160 40 160 40 {lab=vg}
C {devices/lab_pin.sym} 160 40 1 0 {name=p12 sig_type=std_logic lab=vg}
N 200 70 200 70 {lab=vss}
C {devices/lab_pin.sym} 200 70 0 0 {name=p13 sig_type=std_logic lab=vss}
N 200 40 200 40 {lab=vss}
C {devices/lab_pin.sym} 200 40 0 0 {name=p14 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 180 -40 0 0 {name=mcref_c
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 200 -70 200 -70 {lab=vcas}
C {devices/lab_pin.sym} 200 -70 0 0 {name=p15 sig_type=std_logic lab=vcas}
N 160 -40 160 -40 {lab=vcas}
C {devices/lab_pin.sym} 160 -40 1 0 {name=p16 sig_type=std_logic lab=vcas}
N 200 -10 200 -10 {lab=ncref}
C {devices/lab_pin.sym} 200 -10 0 0 {name=p17 sig_type=std_logic lab=ncref}
N 200 -40 200 -40 {lab=vss}
C {devices/lab_pin.sym} 200 -40 0 0 {name=p18 sig_type=std_logic lab=vss}
