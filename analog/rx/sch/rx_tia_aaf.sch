v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_tia_aaf_P37f_W40u_ng32_ng22_fdmiller_I400u_fp0.8M_RC1_Lload2.0u}
C {devices/iopin.sym} -200 -40 0 0 {name=inp lab=inp}
C {devices/iopin.sym} -200 -80 0 0 {name=inn lab=inn}
C {devices/iopin.sym} 1200 -120 0 0 {name=outp lab=outp}
C {devices/iopin.sym} 1200 -160 0 0 {name=outn lab=outn}
C {devices/iopin.sym} -200 -200 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -240 0 0 {name=vss lab=vss}
C {devices/iopin.sym} -200 -280 0 0 {name=gain0 lab=gain0}
C {devices/iopin.sym} -200 -320 0 0 {name=gain1 lab=gain1}
C {devices/res.sym} 0 0 0 0 {name=rfp
value=10000
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 -30 0 -30 {lab=outp}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=outp}
N 0 30 0 30 {lab=inp}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=inp}
C {devices/capa.sym} 220 0 0 0 {name=cfp
value=19.89p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 -30 220 -30 {lab=outp}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=outp}
N 220 30 220 30 {lab=inp}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=inp}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mn_p
w=20u
l=2.0u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=outp}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p5 sig_type=std_logic lab=outp}
N 420 0 420 0 {lab=inp}
C {devices/lab_pin.sym} 420 0 0 1 {name=p6 sig_type=std_logic lab=inp}
N 460 30 460 30 {lab=vss}
C {devices/lab_pin.sym} 460 30 0 0 {name=p7 sig_type=std_logic lab=vss}
N 460 0 460 0 {lab=vss}
C {devices/lab_pin.sym} 460 0 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=mp_p
w=40u
l=0.5u
ng=32
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=outp}
C {devices/lab_pin.sym} 680 30 0 0 {name=p9 sig_type=std_logic lab=outp}
N 640 0 640 0 {lab=inp}
C {devices/lab_pin.sym} 640 0 0 1 {name=p10 sig_type=std_logic lab=inp}
N 680 -30 680 -30 {lab=vdd}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p11 sig_type=std_logic lab=vdd}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p12 sig_type=std_logic lab=vdd}
