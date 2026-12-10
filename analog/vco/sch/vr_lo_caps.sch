v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -80 0 0 {name=mid lab=mid}
C {devices/iopin.sym} -200 -120 0 0 {name=ncg lab=ncg}
C {devices/iopin.sym} -200 -160 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_caps}
C {devices/capa.sym} 0 0 0 0 {name=cfb
value=1e-10
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 -30 0 -30 {lab=vout}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=vout}
N 0 30 0 30 {lab=mid}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=mid}
C {devices/capa.sym} 220 0 0 0 {name=cg
value=3e-10
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 -30 220 -30 {lab=ncg}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=ncg}
N 220 30 220 30 {lab=gnd}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=gnd}
