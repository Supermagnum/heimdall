v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -80 0 0 {name=mid lab=mid}
C {devices/iopin.sym} -200 -120 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -160 0 0 {name=vg lab=vg}
C {devices/iopin.sym} -200 -200 0 0 {name=ncg lab=ncg}
C {devices/iopin.sym} -200 -240 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_amp}
C {devices/isource.sym} 0 0 0 0 {name=ib value=6e-05}
N 0 -30 0 -30 {lab=vin}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=vin}
N 0 30 0 30 {lab=nb}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=nb}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mb
w=4u
l=2u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=nb}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p3 sig_type=std_logic lab=nb}
N 200 0 200 0 {lab=nb}
C {devices/lab_pin.sym} 200 0 0 1 {name=p4 sig_type=std_logic lab=nb}
N 240 30 240 30 {lab=gnd}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=gnd}
N 240 0 240 0 {lab=gnd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p6 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mt
w=8u
l=2u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=t}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p7 sig_type=std_logic lab=t}
N 420 0 420 0 {lab=nb}
C {devices/lab_pin.sym} 420 0 0 1 {name=p8 sig_type=std_logic lab=nb}
N 460 30 460 30 {lab=gnd}
C {devices/lab_pin.sym} 460 30 0 0 {name=p9 sig_type=std_logic lab=gnd}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p10 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=m1
w=400.0u
l=2u
ng=80
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=d1}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p11 sig_type=std_logic lab=d1}
N 640 0 640 0 {lab=mid}
C {devices/lab_pin.sym} 640 0 0 1 {name=p12 sig_type=std_logic lab=mid}
N 680 30 680 30 {lab=t}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=t}
N 680 0 680 0 {lab=gnd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p14 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=m2
w=400.0u
l=2u
ng=80
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=vg}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p15 sig_type=std_logic lab=vg}
N 860 0 860 0 {lab=vref}
C {devices/lab_pin.sym} 860 0 0 1 {name=p16 sig_type=std_logic lab=vref}
N 900 30 900 30 {lab=t}
C {devices/lab_pin.sym} 900 30 0 0 {name=p17 sig_type=std_logic lab=t}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p18 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=m3
w=200.0u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=d1}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p19 sig_type=std_logic lab=d1}
N 1080 0 1080 0 {lab=d1}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p20 sig_type=std_logic lab=d1}
N 1120 -30 1120 -30 {lab=vin}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p21 sig_type=std_logic lab=vin}
N 1120 0 1120 0 {lab=vin}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p22 sig_type=std_logic lab=vin}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=m4
w=200.0u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=vg}
C {devices/lab_pin.sym} 20 150 0 0 {name=p23 sig_type=std_logic lab=vg}
N -20 120 -20 120 {lab=d1}
C {devices/lab_pin.sym} -20 120 0 1 {name=p24 sig_type=std_logic lab=d1}
N 20 90 20 90 {lab=vin}
C {devices/lab_pin.sym} 20 90 0 0 {name=p25 sig_type=std_logic lab=vin}
N 20 120 20 120 {lab=vin}
C {devices/lab_pin.sym} 20 120 0 0 {name=p26 sig_type=std_logic lab=vin}
C {devices/res.sym} 220 120 0 0 {name=rz
value=250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 90 220 90 {lab=vg}
C {devices/lab_pin.sym} 220 90 0 0 {name=p27 sig_type=std_logic lab=vg}
N 220 150 220 150 {lab=ncg}
C {devices/lab_pin.sym} 220 150 0 0 {name=p28 sig_type=std_logic lab=ncg}
