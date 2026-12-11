v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=n1 lab=n1}
C {devices/iopin.sym} -200 -80 0 0 {name=n2 lab=n2}
C {devices/iopin.sym} -200 -120 0 0 {name=hold lab=hold}
C {devices/iopin.sym} -200 -160 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -200 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5 hold switch (step4)}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=hin
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=holdb}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=holdb}
N -20 0 -20 0 {lab=hold}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=hold}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=hip
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=holdb}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=holdb}
N 200 0 200 0 {lab=hold}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=hold}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=h1n
w=10u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=n1}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=n1}
N 420 0 420 0 {lab=hold}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=hold}
N 460 30 460 30 {lab=vmid}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=vmid}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=h1p
w=19.98u
l=0.13u
ng=3
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=n1}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=n1}
N 640 0 640 0 {lab=holdb}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=holdb}
N 680 -30 680 -30 {lab=vmid}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=vmid}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=h2n
w=10u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=n2}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=n2}
N 860 0 860 0 {lab=hold}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=hold}
N 900 30 900 30 {lab=vmid}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=vmid}
N 900 0 900 0 {lab=gnd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=h2p
w=19.98u
l=0.13u
ng=3
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=n2}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=n2}
N 1080 0 1080 0 {lab=holdb}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=holdb}
N 1120 -30 1120 -30 {lab=vmid}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vmid}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=mdt
w=10u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=xdt}
C {devices/lab_pin.sym} 20 150 0 0 {name=p25 sig_type=std_logic lab=xdt}
N -20 120 -20 120 {lab=holdb}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=holdb}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 120 0 0 {name=mdb
w=5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 90 240 90 {lab=xdb}
C {devices/lab_pin.sym} 240 90 0 0 {name=p29 sig_type=std_logic lab=xdb}
N 200 120 200 120 {lab=hold}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=hold}
N 240 150 240 150 {lab=gnd}
C {devices/lab_pin.sym} 240 150 0 0 {name=p31 sig_type=std_logic lab=gnd}
N 240 120 240 120 {lab=gnd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=gnd}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=rd1
w=6.800000e-06
l=5.080000e-06
b=0
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 -30 0 -30 {lab=xdt}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=xdt}
N 0 30 0 30 {lab=vmid}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=vmid}
C {sg13g2_pr/rhigh.sym} 220 0 0 0 {name=rd2
w=6.800000e-06
l=5.080000e-06
b=0
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 220 -30 220 -30 {lab=vmid}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=vmid}
N 220 30 220 30 {lab=xdb}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=xdb}
