v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_tia_core_P32c_P33}
C {devices/iopin.sym} -200 -40 0 0 {name=inp lab=inp}
C {devices/iopin.sym} 1200 -80 0 0 {name=out lab=out}
C {devices/iopin.sym} -200 -120 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -160 0 0 {name=vss lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=mp1
w=8u
l=1.0u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=mid}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=mid}
N -20 0 -20 0 {lab=inp}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=inp}
N 20 -30 20 -30 {lab=vdd}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=vdd}
N 20 0 20 0 {lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mn1
w=4u
l=1.0u
ng=4
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=mid}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=mid}
N 200 0 200 0 {lab=inp}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=inp}
N 240 30 240 30 {lab=vss}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=vss}
N 240 0 240 0 {lab=vss}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 0 0 0 {name=mp2
w=24u
l=0.5u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 30 460 30 {lab=out}
C {devices/lab_pin.sym} 460 30 0 0 {name=p9 sig_type=std_logic lab=out}
N 420 0 420 0 {lab=mid}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=mid}
N 460 -30 460 -30 {lab=vdd}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p11 sig_type=std_logic lab=vdd}
N 460 0 460 0 {lab=vdd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=mn2
w=12u
l=0.5u
ng=4
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=out}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=out}
N 640 0 640 0 {lab=mid}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=mid}
N 680 30 680 30 {lab=vss}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=vss}
N 680 0 680 0 {lab=vss}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vss}
C {devices/res.sym} 880 0 0 0 {name=rf
value=2k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 -30 880 -30 {lab=out}
C {devices/lab_pin.sym} 880 -30 0 0 {name=p17 sig_type=std_logic lab=out}
N 880 30 880 30 {lab=inp}
C {devices/lab_pin.sym} 880 30 0 0 {name=p18 sig_type=std_logic lab=inp}
C {devices/capa.sym} 1100 0 0 0 {name=cf
value=0.25p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 -30 1100 -30 {lab=out}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p19 sig_type=std_logic lab=out}
N 1100 30 1100 30 {lab=inp}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p20 sig_type=std_logic lab=inp}
