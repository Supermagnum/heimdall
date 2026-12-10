v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -80 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -120 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -200 -160 0 0 {name=en_bp lab=en_bp}
C {devices/iopin.sym} -200 -200 0 0 {name=en_bpb lab=en_bpb}
C {devices/iopin.sym} -200 -240 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_cout100_mos_cg300}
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
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mn_bp
w=10.0u
l=0.13u
ng=4
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=nref0}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p5 sig_type=std_logic lab=nref0}
N 420 0 420 0 {lab=en_bp}
C {devices/lab_pin.sym} 420 0 0 1 {name=p6 sig_type=std_logic lab=en_bp}
N 460 30 460 30 {lab=vref}
C {devices/lab_pin.sym} 460 30 0 0 {name=p7 sig_type=std_logic lab=vref}
N 460 0 460 0 {lab=vref}
C {devices/lab_pin.sym} 460 0 0 0 {name=p8 sig_type=std_logic lab=vref}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=mp_bp
w=10.0u
l=0.13u
ng=4
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=nref0}
C {devices/lab_pin.sym} 680 30 0 0 {name=p9 sig_type=std_logic lab=nref0}
N 640 0 640 0 {lab=en_bpb}
C {devices/lab_pin.sym} 640 0 0 1 {name=p10 sig_type=std_logic lab=en_bpb}
N 680 -30 680 -30 {lab=vref}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p11 sig_type=std_logic lab=vref}
N 680 0 680 0 {lab=vref}
C {devices/lab_pin.sym} 680 0 0 0 {name=p12 sig_type=std_logic lab=vref}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 0 0 0 {name=mp
w=200u
l=0.13u
ng=40
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 30 900 30 {lab=vout}
C {devices/lab_pin.sym} 900 30 0 0 {name=p13 sig_type=std_logic lab=vout}
N 860 0 860 0 {lab=vg}
C {devices/lab_pin.sym} 860 0 0 1 {name=p14 sig_type=std_logic lab=vg}
N 900 -30 900 -30 {lab=vin}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p15 sig_type=std_logic lab=vin}
N 900 0 900 0 {lab=vin}
C {devices/lab_pin.sym} 900 0 0 0 {name=p16 sig_type=std_logic lab=vin}
C {sg13g2_pr/rhigh.sym} 1100 0 0 0 {name=rf1
w=5.000000e-07
l=8.061000e-06
b=16
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 1100 -30 1100 -30 {lab=vout}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p17 sig_type=std_logic lab=vout}
N 1100 30 1100 30 {lab=mid}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p18 sig_type=std_logic lab=mid}
C {sg13g2_pr/rhigh.sym} 0 120 0 0 {name=rf2
w=5.000000e-07
l=8.061000e-06
b=16
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 90 0 90 {lab=mid}
C {devices/lab_pin.sym} 0 90 0 0 {name=p19 sig_type=std_logic lab=mid}
N 0 150 0 150 {lab=gnd}
C {devices/lab_pin.sym} 0 150 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {devices/capa.sym} 220 120 0 0 {name=cfb
value=1e-10
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 90 220 90 {lab=vout}
C {devices/lab_pin.sym} 220 90 0 0 {name=p21 sig_type=std_logic lab=vout}
N 220 150 220 150 {lab=mid}
C {devices/lab_pin.sym} 220 150 0 0 {name=p22 sig_type=std_logic lab=mid}
C {devices/isource.sym} 440 120 0 0 {name=ib value=6e-05}
N 440 90 440 90 {lab=vin}
C {devices/lab_pin.sym} 440 90 0 0 {name=p23 sig_type=std_logic lab=vin}
N 440 150 440 150 {lab=nb}
C {devices/lab_pin.sym} 440 150 0 0 {name=p24 sig_type=std_logic lab=nb}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=mb
w=4u
l=2u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=nb}
C {devices/lab_pin.sym} 680 90 0 0 {name=p25 sig_type=std_logic lab=nb}
N 640 120 640 120 {lab=nb}
C {devices/lab_pin.sym} 640 120 0 1 {name=p26 sig_type=std_logic lab=nb}
N 680 150 680 150 {lab=gnd}
C {devices/lab_pin.sym} 680 150 0 0 {name=p27 sig_type=std_logic lab=gnd}
N 680 120 680 120 {lab=gnd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p28 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=mt
w=8u
l=2u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=t}
C {devices/lab_pin.sym} 900 90 0 0 {name=p29 sig_type=std_logic lab=t}
N 860 120 860 120 {lab=nb}
C {devices/lab_pin.sym} 860 120 0 1 {name=p30 sig_type=std_logic lab=nb}
N 900 150 900 150 {lab=gnd}
C {devices/lab_pin.sym} 900 150 0 0 {name=p31 sig_type=std_logic lab=gnd}
N 900 120 900 120 {lab=gnd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p32 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 120 0 0 {name=m1
w=400.0u
l=2u
ng=80
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 90 1120 90 {lab=d1}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p33 sig_type=std_logic lab=d1}
N 1080 120 1080 120 {lab=mid}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p34 sig_type=std_logic lab=mid}
N 1120 150 1120 150 {lab=t}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p35 sig_type=std_logic lab=t}
N 1120 120 1120 120 {lab=gnd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=m2
w=400.0u
l=2u
ng=80
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=vg}
C {devices/lab_pin.sym} 20 210 0 0 {name=p37 sig_type=std_logic lab=vg}
N -20 240 -20 240 {lab=vref}
C {devices/lab_pin.sym} -20 240 0 1 {name=p38 sig_type=std_logic lab=vref}
N 20 270 20 270 {lab=t}
C {devices/lab_pin.sym} 20 270 0 0 {name=p39 sig_type=std_logic lab=t}
N 20 240 20 240 {lab=gnd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p40 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=m3
w=200.0u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=d1}
C {devices/lab_pin.sym} 240 270 0 0 {name=p41 sig_type=std_logic lab=d1}
N 200 240 200 240 {lab=d1}
C {devices/lab_pin.sym} 200 240 0 1 {name=p42 sig_type=std_logic lab=d1}
N 240 210 240 210 {lab=vin}
C {devices/lab_pin.sym} 240 210 0 0 {name=p43 sig_type=std_logic lab=vin}
N 240 240 240 240 {lab=vin}
C {devices/lab_pin.sym} 240 240 0 0 {name=p44 sig_type=std_logic lab=vin}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 240 0 0 {name=m4
w=200.0u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 270 460 270 {lab=vg}
C {devices/lab_pin.sym} 460 270 0 0 {name=p45 sig_type=std_logic lab=vg}
N 420 240 420 240 {lab=d1}
C {devices/lab_pin.sym} 420 240 0 1 {name=p46 sig_type=std_logic lab=d1}
N 460 210 460 210 {lab=vin}
C {devices/lab_pin.sym} 460 210 0 0 {name=p47 sig_type=std_logic lab=vin}
N 460 240 460 240 {lab=vin}
C {devices/lab_pin.sym} 460 240 0 0 {name=p48 sig_type=std_logic lab=vin}
C {devices/res.sym} 660 240 0 0 {name=rz
value=250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 210 660 210 {lab=vg}
C {devices/lab_pin.sym} 660 210 0 0 {name=p49 sig_type=std_logic lab=vg}
N 660 270 660 270 {lab=ncg}
C {devices/lab_pin.sym} 660 270 0 0 {name=p50 sig_type=std_logic lab=ncg}
C {devices/capa.sym} 880 240 0 0 {name=cg
value=3e-10
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 880 210 880 210 {lab=ncg}
C {devices/lab_pin.sym} 880 210 0 0 {name=p51 sig_type=std_logic lab=ncg}
N 880 270 880 270 {lab=gnd}
C {devices/lab_pin.sym} 880 270 0 0 {name=p52 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 1100 240 0 0 {name=xout0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 1100 240 1100 240 {lab=vout}
C {devices/lab_pin.sym} 1100 240 0 0 {name=p53 sig_type=std_logic lab=vout}
N 1100 300 1100 300 {lab=gnd}
C {devices/lab_pin.sym} 1100 300 0 0 {name=p54 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 0 360 0 0 {name=xout1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 360 0 360 {lab=vout}
C {devices/lab_pin.sym} 0 360 0 0 {name=p55 sig_type=std_logic lab=vout}
N 0 420 0 420 {lab=gnd}
C {devices/lab_pin.sym} 0 420 0 0 {name=p56 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 220 360 0 0 {name=xout2
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 220 360 220 360 {lab=vout}
C {devices/lab_pin.sym} 220 360 0 0 {name=p57 sig_type=std_logic lab=vout}
N 220 420 220 420 {lab=gnd}
C {devices/lab_pin.sym} 220 420 0 0 {name=p58 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 440 360 0 0 {name=xout3
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 360 440 360 {lab=vout}
C {devices/lab_pin.sym} 440 360 0 0 {name=p59 sig_type=std_logic lab=vout}
N 440 420 440 420 {lab=gnd}
C {devices/lab_pin.sym} 440 420 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 660 360 0 0 {name=xout4
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 660 360 660 360 {lab=vout}
C {devices/lab_pin.sym} 660 360 0 0 {name=p61 sig_type=std_logic lab=vout}
N 660 420 660 420 {lab=gnd}
C {devices/lab_pin.sym} 660 420 0 0 {name=p62 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 880 360 0 0 {name=xout5
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 360 880 360 {lab=vout}
C {devices/lab_pin.sym} 880 360 0 0 {name=p63 sig_type=std_logic lab=vout}
N 880 420 880 420 {lab=gnd}
C {devices/lab_pin.sym} 880 420 0 0 {name=p64 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 1100 360 0 0 {name=xout6
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 1100 360 1100 360 {lab=vout}
C {devices/lab_pin.sym} 1100 360 0 0 {name=p65 sig_type=std_logic lab=vout}
N 1100 420 1100 420 {lab=gnd}
C {devices/lab_pin.sym} 1100 420 0 0 {name=p66 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 0 480 0 0 {name=xout7
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 480 0 480 {lab=vout}
C {devices/lab_pin.sym} 0 480 0 0 {name=p67 sig_type=std_logic lab=vout}
N 0 540 0 540 {lab=gnd}
C {devices/lab_pin.sym} 0 540 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 220 480 0 0 {name=xout8
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 220 480 220 480 {lab=vout}
C {devices/lab_pin.sym} 220 480 0 0 {name=p69 sig_type=std_logic lab=vout}
N 220 540 220 540 {lab=gnd}
C {devices/lab_pin.sym} 220 540 0 0 {name=p70 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 440 480 0 0 {name=xout9
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 480 440 480 {lab=vout}
C {devices/lab_pin.sym} 440 480 0 0 {name=p71 sig_type=std_logic lab=vout}
N 440 540 440 540 {lab=gnd}
C {devices/lab_pin.sym} 440 540 0 0 {name=p72 sig_type=std_logic lab=gnd}
