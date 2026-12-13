v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_lna_P31_D30}
C {devices/iopin.sym} -200 -40 0 0 {name=rf_in lab=rf_in}
C {devices/iopin.sym} 1200 -80 0 0 {name=rf_out lab=rf_out}
C {devices/iopin.sym} -200 -120 0 0 {name=vr_ana2 lab=vr_ana2}
C {devices/iopin.sym} -200 -160 0 0 {name=0 lab=0}
C {devices/iopin.sym} -200 -200 0 0 {name=vbias lab=vbias}
C {devices/iopin.sym} -200 -240 0 0 {name=vcas lab=vcas}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=ms
w=100u
l=0.13u
ng=20
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=cas}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=cas}
N -20 0 -20 0 {lab=gate}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=gate}
N 20 30 20 30 {lab=src}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=src}
N 20 0 20 0 {lab=0}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mc
w=100u
l=0.13u
ng=20
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=drain}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=drain}
N 200 0 200 0 {lab=vcas}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=vcas}
N 240 30 240 30 {lab=cas}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=cas}
N 240 0 240 0 {lab=0}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=0}
C {devices/ind.sym} 440 0 0 0 {name=ls
value=1.5n
m=1
footprint=1206
device=inductor
sim_device=inductor
}
N 440 -30 440 -30 {lab=src}
C {devices/lab_pin.sym} 440 -30 0 0 {name=p9 sig_type=std_logic lab=src}
N 440 30 440 30 {lab=0}
C {devices/lab_pin.sym} 440 30 0 0 {name=p10 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 0 0 0 {name=cg
value=50p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 -30 660 -30 {lab=rf_in}
C {devices/lab_pin.sym} 660 -30 0 0 {name=p11 sig_type=std_logic lab=rf_in}
N 660 30 660 30 {lab=gate}
C {devices/lab_pin.sym} 660 30 0 0 {name=p12 sig_type=std_logic lab=gate}
C {devices/res.sym} 880 0 0 0 {name=rbias
value=20k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 -30 880 -30 {lab=gate}
C {devices/lab_pin.sym} 880 -30 0 0 {name=p13 sig_type=std_logic lab=gate}
N 880 30 880 30 {lab=vbias}
C {devices/lab_pin.sym} 880 30 0 0 {name=p14 sig_type=std_logic lab=vbias}
C {devices/res.sym} 1100 0 0 0 {name=rload
value=250
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 -30 1100 -30 {lab=vr_ana2}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p15 sig_type=std_logic lab=vr_ana2}
N 1100 30 1100 30 {lab=drain}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p16 sig_type=std_logic lab=drain}
C {devices/capa.sym} 0 120 0 0 {name=cout
value=10p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 90 0 90 {lab=drain}
C {devices/lab_pin.sym} 0 90 0 0 {name=p17 sig_type=std_logic lab=drain}
N 0 150 0 150 {lab=rf_out}
C {devices/lab_pin.sym} 0 150 0 0 {name=p18 sig_type=std_logic lab=rf_out}
C {devices/res.sym} 220 120 0 0 {name=rout_dc
value=10k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 90 220 90 {lab=rf_out}
C {devices/lab_pin.sym} 220 90 0 0 {name=p19 sig_type=std_logic lab=rf_out}
N 220 150 220 150 {lab=0}
C {devices/lab_pin.sym} 220 150 0 0 {name=p20 sig_type=std_logic lab=0}
