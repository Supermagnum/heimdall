v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.4"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_buf}
C {devices/iopin.sym} -240 0 0 0 {name=io1 lab=inp}
N -240 0 -240 0 {lab=inp}
C {devices/lab_pin.sym} -240 0 0 0 {name=p2 sig_type=std_logic lab=inp}
C {devices/iopin.sym} -240 -40 0 0 {name=io3 lab=out}
N -240 -40 -240 -40 {lab=out}
C {devices/lab_pin.sym} -240 -40 0 0 {name=p4 sig_type=std_logic lab=out}
C {devices/iopin.sym} -240 -80 0 0 {name=io5 lab=vdd}
N -240 -80 -240 -80 {lab=vdd}
C {devices/lab_pin.sym} -240 -80 0 0 {name=p6 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -240 -120 0 0 {name=io7 lab=vss}
N -240 -120 -240 -120 {lab=vss}
C {devices/lab_pin.sym} -240 -120 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} -40 40 0 0 {name=rb
w=2u
l=20u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N -40 10 -40 10 {lab=vdd}
C {devices/lab_pin.sym} -40 10 0 0 {name=p9 sig_type=std_logic lab=vdd}
N -40 70 -40 70 {lab=vb}
C {devices/lab_pin.sym} -40 70 0 0 {name=p10 sig_type=std_logic lab=vb}
C {sg13g2_pr/sg13_lv_nmos.sym} 80 40 0 0 {name=mnb
w=8u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 100 10 100 10 {lab=vb}
C {devices/lab_pin.sym} 100 10 0 0 {name=p11 sig_type=std_logic lab=vb}
N 60 40 60 40 {lab=vb}
C {devices/lab_pin.sym} 60 40 1 0 {name=p12 sig_type=std_logic lab=vb}
N 100 70 100 70 {lab=vss}
C {devices/lab_pin.sym} 100 70 0 0 {name=p13 sig_type=std_logic lab=vss}
N 100 40 100 40 {lab=vss}
C {devices/lab_pin.sym} 100 40 0 0 {name=p14 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 80 0 0 {name=mtail
w=8u
l=1u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 220 50 220 50 {lab=nt}
C {devices/lab_pin.sym} 220 50 0 0 {name=p15 sig_type=std_logic lab=nt}
N 180 80 180 80 {lab=vb}
C {devices/lab_pin.sym} 180 80 1 0 {name=p16 sig_type=std_logic lab=vb}
N 220 110 220 110 {lab=vss}
C {devices/lab_pin.sym} 220 110 0 0 {name=p17 sig_type=std_logic lab=vss}
N 220 80 220 80 {lab=vss}
C {devices/lab_pin.sym} 220 80 0 0 {name=p18 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 320 40 0 0 {name=minp
w=20u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 340 10 340 10 {lab=n1}
C {devices/lab_pin.sym} 340 10 0 0 {name=p19 sig_type=std_logic lab=n1}
N 300 40 300 40 {lab=inp}
C {devices/lab_pin.sym} 300 40 1 0 {name=p20 sig_type=std_logic lab=inp}
N 340 70 340 70 {lab=nt}
C {devices/lab_pin.sym} 340 70 0 0 {name=p21 sig_type=std_logic lab=nt}
N 340 40 340 40 {lab=vss}
C {devices/lab_pin.sym} 340 40 0 0 {name=p22 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 320 140 0 0 {name=minn
w=20u
l=0.5u
ng=1
m=8
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 340 110 340 110 {lab=n2}
C {devices/lab_pin.sym} 340 110 0 0 {name=p23 sig_type=std_logic lab=n2}
N 300 140 300 140 {lab=out}
C {devices/lab_pin.sym} 300 140 1 0 {name=p24 sig_type=std_logic lab=out}
N 340 170 340 170 {lab=nt}
C {devices/lab_pin.sym} 340 170 0 0 {name=p25 sig_type=std_logic lab=nt}
N 340 140 340 140 {lab=vss}
C {devices/lab_pin.sym} 340 140 0 0 {name=p26 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 460 40 0 0 {name=mpl
w=16u
l=0.5u
ng=1
m=24
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 480 70 480 70 {lab=n1}
C {devices/lab_pin.sym} 480 70 0 0 {name=p27 sig_type=std_logic lab=n1}
N 440 40 440 40 {lab=n1}
C {devices/lab_pin.sym} 440 40 1 0 {name=p28 sig_type=std_logic lab=n1}
N 480 10 480 10 {lab=vdd}
C {devices/lab_pin.sym} 480 10 0 0 {name=p29 sig_type=std_logic lab=vdd}
N 480 40 480 40 {lab=vdd}
C {devices/lab_pin.sym} 480 40 0 0 {name=p30 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 460 140 0 0 {name=mpr
w=16u
l=0.5u
ng=1
m=24
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 480 170 480 170 {lab=n2}
C {devices/lab_pin.sym} 480 170 0 0 {name=p31 sig_type=std_logic lab=n2}
N 440 140 440 140 {lab=n1}
C {devices/lab_pin.sym} 440 140 1 0 {name=p32 sig_type=std_logic lab=n1}
N 480 110 480 110 {lab=vdd}
C {devices/lab_pin.sym} 480 110 0 0 {name=p33 sig_type=std_logic lab=vdd}
N 480 140 480 140 {lab=vdd}
C {devices/lab_pin.sym} 480 140 0 0 {name=p34 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 620 140 0 0 {name=mns
w=8u
l=1u
ng=1
m=3
model=sg13_lv_nmos
spiceprefix=X
mm_ok=0
}
N 640 110 640 110 {lab=out}
C {devices/lab_pin.sym} 640 110 0 0 {name=p35 sig_type=std_logic lab=out}
N 600 140 600 140 {lab=vb}
C {devices/lab_pin.sym} 600 140 1 0 {name=p36 sig_type=std_logic lab=vb}
N 640 170 640 170 {lab=vss}
C {devices/lab_pin.sym} 640 170 0 0 {name=p37 sig_type=std_logic lab=vss}
N 640 140 640 140 {lab=vss}
C {devices/lab_pin.sym} 640 140 0 0 {name=p38 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 620 40 0 0 {name=mps
w=20u
l=0.35u
ng=1
m=20
model=sg13_lv_pmos
spiceprefix=X
mm_ok=0
}
N 640 70 640 70 {lab=out}
C {devices/lab_pin.sym} 640 70 0 0 {name=p39 sig_type=std_logic lab=out}
N 600 40 600 40 {lab=n1}
C {devices/lab_pin.sym} 600 40 1 0 {name=p40 sig_type=std_logic lab=n1}
N 640 10 640 10 {lab=vdd}
C {devices/lab_pin.sym} 640 10 0 0 {name=p41 sig_type=std_logic lab=vdd}
N 640 40 640 40 {lab=vdd}
C {devices/lab_pin.sym} 640 40 0 0 {name=p42 sig_type=std_logic lab=vdd}
C {sg13g2_pr/cap_rfcmim.sym} 760 80 0 0 {name=cc
w=20u
l=67u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 760 50 760 50 {lab=n1}
C {devices/lab_pin.sym} 760 50 0 0 {name=p43 sig_type=std_logic lab=n1}
N 760 110 760 110 {lab=out}
C {devices/lab_pin.sym} 760 110 0 0 {name=p44 sig_type=std_logic lab=out}
N 730 80 730 80 {lab=vss}
C {devices/lab_pin.sym} 730 80 1 0 {name=p45 sig_type=std_logic lab=vss}
