v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.4"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_filt}
C {devices/iopin.sym} -200 0 0 0 {name=io1 lab=inn}
N -200 0 -200 0 {lab=inn}
C {devices/lab_pin.sym} -200 0 0 0 {name=p2 sig_type=std_logic lab=inn}
C {devices/iopin.sym} -200 -40 0 0 {name=io3 lab=out}
N -200 -40 -200 -40 {lab=out}
C {devices/lab_pin.sym} -200 -40 0 0 {name=p4 sig_type=std_logic lab=out}
C {devices/iopin.sym} -200 -80 0 0 {name=io5 lab=vdd}
N -200 -80 -200 -80 {lab=vdd}
C {devices/lab_pin.sym} -200 -80 0 0 {name=p6 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -200 -120 0 0 {name=io7 lab=vss}
N -200 -120 -200 -120 {lab=vss}
C {devices/lab_pin.sym} -200 -120 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=r1
w=2u
l=5.53u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N 0 -30 0 -30 {lab=vdd}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p9 sig_type=std_logic lab=vdd}
N 0 30 0 30 {lab=inn}
C {devices/lab_pin.sym} 0 30 0 0 {name=p10 sig_type=std_logic lab=inn}
C {sg13g2_pr/cap_rfcmim.sym} 160 0 0 0 {name=c1
w=148.8u
l=148.8u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 160 -30 160 -30 {lab=inn}
C {devices/lab_pin.sym} 160 -30 0 0 {name=p11 sig_type=std_logic lab=inn}
N 160 30 160 30 {lab=vss}
C {devices/lab_pin.sym} 160 30 0 0 {name=p12 sig_type=std_logic lab=vss}
N 130 0 130 0 {lab=vss}
C {devices/lab_pin.sym} 130 0 1 0 {name=p13 sig_type=std_logic lab=vss}
C {tx_fir_buf.sym} 360 0 0 0 {name=xb1
}
N 280 -24 280 -24 {lab=inn}
C {devices/lab_pin.sym} 280 -24 0 0 {name=p14 sig_type=std_logic lab=inn}
N 280 -8 280 -8 {lab=nb1}
C {devices/lab_pin.sym} 280 -8 0 0 {name=p15 sig_type=std_logic lab=nb1}
N 280 8 280 8 {lab=vdd}
C {devices/lab_pin.sym} 280 8 0 0 {name=p16 sig_type=std_logic lab=vdd}
N 280 24 280 24 {lab=vss}
C {devices/lab_pin.sym} 280 24 0 0 {name=p17 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} 560 0 0 0 {name=r2
w=2u
l=5.53u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N 560 -30 560 -30 {lab=nb1}
C {devices/lab_pin.sym} 560 -30 0 0 {name=p18 sig_type=std_logic lab=nb1}
N 560 30 560 30 {lab=n2}
C {devices/lab_pin.sym} 560 30 0 0 {name=p19 sig_type=std_logic lab=n2}
C {sg13g2_pr/cap_rfcmim.sym} 720 0 0 0 {name=c2
w=148.8u
l=148.8u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 720 -30 720 -30 {lab=n2}
C {devices/lab_pin.sym} 720 -30 0 0 {name=p20 sig_type=std_logic lab=n2}
N 720 30 720 30 {lab=vss}
C {devices/lab_pin.sym} 720 30 0 0 {name=p21 sig_type=std_logic lab=vss}
N 690 0 690 0 {lab=vss}
C {devices/lab_pin.sym} 690 0 1 0 {name=p22 sig_type=std_logic lab=vss}
C {tx_fir_buf.sym} 920 0 0 0 {name=xb2
}
N 840 -24 840 -24 {lab=n2}
C {devices/lab_pin.sym} 840 -24 0 0 {name=p23 sig_type=std_logic lab=n2}
N 840 -8 840 -8 {lab=nb2}
C {devices/lab_pin.sym} 840 -8 0 0 {name=p24 sig_type=std_logic lab=nb2}
N 840 8 840 8 {lab=vdd}
C {devices/lab_pin.sym} 840 8 0 0 {name=p25 sig_type=std_logic lab=vdd}
N 840 24 840 24 {lab=vss}
C {devices/lab_pin.sym} 840 24 0 0 {name=p26 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} 1120 0 0 0 {name=r3
w=2u
l=5.53u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N 1120 -30 1120 -30 {lab=nb2}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p27 sig_type=std_logic lab=nb2}
N 1120 30 1120 30 {lab=out}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p28 sig_type=std_logic lab=out}
C {sg13g2_pr/cap_rfcmim.sym} 1280 0 0 0 {name=c3
w=148.8u
l=148.8u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 1280 -30 1280 -30 {lab=out}
C {devices/lab_pin.sym} 1280 -30 0 0 {name=p29 sig_type=std_logic lab=out}
N 1280 30 1280 30 {lab=vss}
C {devices/lab_pin.sym} 1280 30 0 0 {name=p30 sig_type=std_logic lab=vss}
N 1250 0 1250 0 {lab=vss}
C {devices/lab_pin.sym} 1250 0 1 0 {name=p31 sig_type=std_logic lab=vss}
