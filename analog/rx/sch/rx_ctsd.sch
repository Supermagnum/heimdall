v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_ctsd_P39k_keld014_fs36M}
C {devices/res.sym} 700 0 0 0 {name=reld_p
value=13.71k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 700 -30 700 -30 {lab=tap_p}
C {devices/lab_pin.sym} 700 -30 0 0 {name=p9 sig_type=std_logic lab=tap_p}
N 700 30 700 30 {lab=n3p}
C {devices/lab_pin.sym} 700 30 0 0 {name=p10 sig_type=std_logic lab=n3p}
C {devices/res.sym} 860 0 0 0 {name=reld_n
value=13.71k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 860 -30 860 -30 {lab=tap_n}
C {devices/lab_pin.sym} 860 -30 0 0 {name=p11 sig_type=std_logic lab=tap_n}
N 860 30 860 30 {lab=n3n}
C {devices/lab_pin.sym} 860 30 0 0 {name=p12 sig_type=std_logic lab=n3n}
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
C {devices/res.sym} 0 0 0 0 {name=rin_p
value=48k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 -30 0 -30 {lab=ainp}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=ainp}
N 0 30 0 30 {lab=n1p}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=n1p}
C {devices/capa.sym} 220 0 0 0 {name=c1p
value=14.47p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 -30 220 -30 {lab=x1p}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=x1p}
N 220 30 220 30 {lab=n1n}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=n1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mtail
w=20u
l=1.0u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=tail}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p5 sig_type=std_logic lab=tail}
N 420 0 420 0 {lab=nbias}
C {devices/lab_pin.sym} 420 0 0 1 {name=p6 sig_type=std_logic lab=nbias}
N 460 30 460 30 {lab=vss}
C {devices/lab_pin.sym} 460 30 0 0 {name=p7 sig_type=std_logic lab=vss}
N 460 0 460 0 {lab=vss}
C {devices/lab_pin.sym} 460 0 0 0 {name=p8 sig_type=std_logic lab=vss}
