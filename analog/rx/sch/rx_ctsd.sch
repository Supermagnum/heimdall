v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_ctsd_P34_CIFB3_RZ_leaf}
C {devices/iopin.sym} -200 -40 0 0 {name=ainp lab=ainp}
C {devices/iopin.sym} -200 -80 0 0 {name=ainn lab=ainn}
C {devices/iopin.sym} 1200 -120 0 0 {name=bit lab=bit}
C {devices/iopin.sym} 1200 -160 0 0 {name=bitb lab=bitb}
C {devices/iopin.sym} -200 -200 0 0 {name=clk lab=clk}
C {devices/iopin.sym} -200 -240 0 0 {name=clkb lab=clkb}
C {devices/iopin.sym} 1200 -280 0 0 {name=vrefp lab=vrefp}
C {devices/iopin.sym} 1200 -320 0 0 {name=vrefn lab=vrefn}
C {devices/iopin.sym} -200 -360 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -400 0 0 {name=vss lab=vss}
C {devices/capa.sym} 0 0 0 0 {name=c1p
value=2p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 -30 0 -30 {lab=x1p}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=x1p}
N 0 30 0 30 {lab=ainn}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=ainn}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mtail
w=10u
l=2.0u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=tail}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p3 sig_type=std_logic lab=tail}
N 200 0 200 0 {lab=nbias}
C {devices/lab_pin.sym} 200 0 0 1 {name=p4 sig_type=std_logic lab=nbias}
N 240 30 240 30 {lab=vss}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=vss}
N 240 0 240 0 {lab=vss}
C {devices/lab_pin.sym} 240 0 0 0 {name=p6 sig_type=std_logic lab=vss}
