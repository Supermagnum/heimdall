v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -80 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_cout_100pF_mos}
C {sg13g2_pr/moscap_n.sym} 0 0 0 0 {name=xout0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 0 0 0 {lab=vout}
C {devices/lab_pin.sym} 0 0 0 0 {name=p1 sig_type=std_logic lab=vout}
N 0 60 0 60 {lab=gnd}
C {devices/lab_pin.sym} 0 60 0 0 {name=p2 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 220 0 0 0 {name=xout1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 220 0 220 0 {lab=vout}
C {devices/lab_pin.sym} 220 0 0 0 {name=p3 sig_type=std_logic lab=vout}
N 220 60 220 60 {lab=gnd}
C {devices/lab_pin.sym} 220 60 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 440 0 0 0 {name=xout2
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 0 440 0 {lab=vout}
C {devices/lab_pin.sym} 440 0 0 0 {name=p5 sig_type=std_logic lab=vout}
N 440 60 440 60 {lab=gnd}
C {devices/lab_pin.sym} 440 60 0 0 {name=p6 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 660 0 0 0 {name=xout3
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 660 0 660 0 {lab=vout}
C {devices/lab_pin.sym} 660 0 0 0 {name=p7 sig_type=std_logic lab=vout}
N 660 60 660 60 {lab=gnd}
C {devices/lab_pin.sym} 660 60 0 0 {name=p8 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 880 0 0 0 {name=xout4
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 0 880 0 {lab=vout}
C {devices/lab_pin.sym} 880 0 0 0 {name=p9 sig_type=std_logic lab=vout}
N 880 60 880 60 {lab=gnd}
C {devices/lab_pin.sym} 880 60 0 0 {name=p10 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 1100 0 0 0 {name=xout5
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 1100 0 1100 0 {lab=vout}
C {devices/lab_pin.sym} 1100 0 0 0 {name=p11 sig_type=std_logic lab=vout}
N 1100 60 1100 60 {lab=gnd}
C {devices/lab_pin.sym} 1100 60 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 0 120 0 0 {name=xout6
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 120 0 120 {lab=vout}
C {devices/lab_pin.sym} 0 120 0 0 {name=p13 sig_type=std_logic lab=vout}
N 0 180 0 180 {lab=gnd}
C {devices/lab_pin.sym} 0 180 0 0 {name=p14 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 220 120 0 0 {name=xout7
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 220 120 220 120 {lab=vout}
C {devices/lab_pin.sym} 220 120 0 0 {name=p15 sig_type=std_logic lab=vout}
N 220 180 220 180 {lab=gnd}
C {devices/lab_pin.sym} 220 180 0 0 {name=p16 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 440 120 0 0 {name=xout8
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 120 440 120 {lab=vout}
C {devices/lab_pin.sym} 440 120 0 0 {name=p17 sig_type=std_logic lab=vout}
N 440 180 440 180 {lab=gnd}
C {devices/lab_pin.sym} 440 180 0 0 {name=p18 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_n.sym} 660 120 0 0 {name=xout9
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 660 120 660 120 {lab=vout}
C {devices/lab_pin.sym} 660 120 0 0 {name=p19 sig_type=std_logic lab=vout}
N 660 180 660 180 {lab=gnd}
C {devices/lab_pin.sym} 660 180 0 0 {name=p20 sig_type=std_logic lab=gnd}
