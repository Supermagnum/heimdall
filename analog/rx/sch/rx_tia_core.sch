v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_tia_core_P33_FD_cascode_CMFB}
C {devices/iopin.sym} -200 -40 0 0 {name=inp lab=inp}
C {devices/iopin.sym} -200 -80 0 0 {name=inn lab=inn}
C {devices/iopin.sym} 1200 -120 0 0 {name=outp lab=outp}
C {devices/iopin.sym} 1200 -160 0 0 {name=outn lab=outn}
C {devices/iopin.sym} -200 -200 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -240 0 0 {name=vss lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mtail
w=20u
l=2.0u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=tail}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=tail}
N -20 0 -20 0 {lab=nbias}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=nbias}
N 20 30 20 30 {lab=vss}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=vss}
N 20 0 20 0 {lab=vss}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=minp
w=80u
l=2.0u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=xip}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=xip}
N 200 0 200 0 {lab=inp}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=inp}
N 240 30 240 30 {lab=tail}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=tail}
N 240 0 240 0 {lab=vss}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=minn
w=80u
l=2.0u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=xin}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=xin}
N 420 0 420 0 {lab=inn}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=inn}
N 460 30 460 30 {lab=tail}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=tail}
N 460 0 460 0 {lab=vss}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=mcn_p
w=80u
l=2.0u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=outp}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=outp}
N 640 0 640 0 {lab=vncas}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=vncas}
N 680 30 680 30 {lab=xip}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=xip}
N 680 0 680 0 {lab=vss}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=mcn_n
w=80u
l=2.0u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=outn}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=outn}
N 860 0 860 0 {lab=vncas}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=vncas}
N 900 30 900 30 {lab=xin}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=xin}
N 900 0 900 0 {lab=vss}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=mlp
w=80u
l=2.0u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=outp}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=outp}
N 1080 0 1080 0 {lab=vcmfb}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=vcmfb}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=mln
w=80u
l=2.0u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=outn}
C {devices/lab_pin.sym} 20 150 0 0 {name=p25 sig_type=std_logic lab=outn}
N -20 120 -20 120 {lab=vcmfb}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=vcmfb}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {devices/res.sym} 220 120 0 0 {name=rfp
value=2k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 90 220 90 {lab=outp}
C {devices/lab_pin.sym} 220 90 0 0 {name=p29 sig_type=std_logic lab=outp}
N 220 150 220 150 {lab=inp}
C {devices/lab_pin.sym} 220 150 0 0 {name=p30 sig_type=std_logic lab=inp}
C {devices/res.sym} 440 120 0 0 {name=rfn
value=2k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 90 440 90 {lab=outn}
C {devices/lab_pin.sym} 440 90 0 0 {name=p31 sig_type=std_logic lab=outn}
N 440 150 440 150 {lab=inn}
C {devices/lab_pin.sym} 440 150 0 0 {name=p32 sig_type=std_logic lab=inn}
C {devices/capa.sym} 660 120 0 0 {name=cfp
value=0.25p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 90 660 90 {lab=outp}
C {devices/lab_pin.sym} 660 90 0 0 {name=p33 sig_type=std_logic lab=outp}
N 660 150 660 150 {lab=inp}
C {devices/lab_pin.sym} 660 150 0 0 {name=p34 sig_type=std_logic lab=inp}
