v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -200 -80 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -120 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_ref}
C {devices/res.sym} 0 0 0 0 {name=rref
value=1000000.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 -30 0 -30 {lab=nref0}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=nref0}
N 0 30 0 30 {lab=vref}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=vref}
C {devices/capa.sym} 220 0 0 0 {name=cref
value=5e-11
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 -30 220 -30 {lab=vref}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=vref}
N 220 30 220 30 {lab=gnd}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=gnd}
