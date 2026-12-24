v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.3"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_cell}
C {devices/iopin.sym} -200 0 0 0 {name=io1 lab=vg}
N -200 0 -200 0 {lab=vg}
C {devices/lab_pin.sym} -200 0 0 0 {name=p2 sig_type=std_logic lab=vg}
C {devices/iopin.sym} -200 -40 0 0 {name=io3 lab=vcas}
N -200 -40 -200 -40 {lab=vcas}
C {devices/lab_pin.sym} -200 -40 0 0 {name=p4 sig_type=std_logic lab=vcas}
C {devices/iopin.sym} -200 -80 0 0 {name=io5 lab=bit}
N -200 -80 -200 -80 {lab=bit}
C {devices/lab_pin.sym} -200 -80 0 0 {name=p6 sig_type=std_logic lab=bit}
C {devices/iopin.sym} -200 -120 0 0 {name=io7 lab=bitb}
N -200 -120 -200 -120 {lab=bitb}
C {devices/lab_pin.sym} -200 -120 0 0 {name=p8 sig_type=std_logic lab=bitb}
C {devices/iopin.sym} -200 -160 0 0 {name=io9 lab=out}
N -200 -160 -200 -160 {lab=out}
C {devices/lab_pin.sym} -200 -160 0 0 {name=p10 sig_type=std_logic lab=out}
C {devices/iopin.sym} -200 -200 0 0 {name=io11 lab=dump}
N -200 -200 -200 -200 {lab=dump}
C {devices/lab_pin.sym} -200 -200 0 0 {name=p12 sig_type=std_logic lab=dump}
C {devices/iopin.sym} -200 -240 0 0 {name=io13 lab=vss}
N -200 -240 -200 -240 {lab=vss}
C {devices/lab_pin.sym} -200 -240 0 0 {name=p14 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=msrc
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 20 -30 20 -30 {lab=nsrc}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p15 sig_type=std_logic lab=nsrc}
N -20 0 -20 0 {lab=vg}
C {devices/lab_pin.sym} -20 0 1 0 {name=p16 sig_type=std_logic lab=vg}
N 20 30 20 30 {lab=vss}
C {devices/lab_pin.sym} 20 30 0 0 {name=p17 sig_type=std_logic lab=vss}
N 20 0 20 0 {lab=vss}
C {devices/lab_pin.sym} 20 0 0 0 {name=p18 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 160 0 0 0 {name=mcas
w=8u
l=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 180 -30 180 -30 {lab=sw}
C {devices/lab_pin.sym} 180 -30 0 0 {name=p19 sig_type=std_logic lab=sw}
N 140 0 140 0 {lab=vcas}
C {devices/lab_pin.sym} 140 0 1 0 {name=p20 sig_type=std_logic lab=vcas}
N 180 30 180 30 {lab=nsrc}
C {devices/lab_pin.sym} 180 30 0 0 {name=p21 sig_type=std_logic lab=nsrc}
N 180 0 180 0 {lab=vss}
C {devices/lab_pin.sym} 180 0 0 0 {name=p22 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 320 -80 0 0 {name=mout
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 340 -110 340 -110 {lab=out}
C {devices/lab_pin.sym} 340 -110 0 0 {name=p23 sig_type=std_logic lab=out}
N 300 -80 300 -80 {lab=bit}
C {devices/lab_pin.sym} 300 -80 1 0 {name=p24 sig_type=std_logic lab=bit}
N 340 -50 340 -50 {lab=sw}
C {devices/lab_pin.sym} 340 -50 0 0 {name=p25 sig_type=std_logic lab=sw}
N 340 -80 340 -80 {lab=vss}
C {devices/lab_pin.sym} 340 -80 0 0 {name=p26 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 320 80 0 0 {name=mdump
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 340 50 340 50 {lab=dump}
C {devices/lab_pin.sym} 340 50 0 0 {name=p27 sig_type=std_logic lab=dump}
N 300 80 300 80 {lab=bitb}
C {devices/lab_pin.sym} 300 80 1 0 {name=p28 sig_type=std_logic lab=bitb}
N 340 110 340 110 {lab=sw}
C {devices/lab_pin.sym} 340 110 0 0 {name=p29 sig_type=std_logic lab=sw}
N 340 80 340 80 {lab=vss}
C {devices/lab_pin.sym} 340 80 0 0 {name=p30 sig_type=std_logic lab=vss}
