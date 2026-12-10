v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -80 0 0 {name=vg lab=vg}
C {devices/iopin.sym} -200 -120 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -160 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_pass}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=mp
w=200u
l=0.13u
ng=40
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=vout}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=vout}
N -20 0 -20 0 {lab=vg}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=vg}
N 20 -30 20 -30 {lab=vin}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=vin}
N 20 0 20 0 {lab=vin}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vin}
