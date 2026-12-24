v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.3"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_filt}
C {devices/iopin.sym} -200 0 0 0 {name=io1 lab=out}
N -200 0 -200 0 {lab=out}
C {devices/lab_pin.sym} -200 0 0 0 {name=p2 sig_type=std_logic lab=out}
C {devices/iopin.sym} -200 -40 0 0 {name=io3 lab=vdd}
N -200 -40 -200 -40 {lab=vdd}
C {devices/lab_pin.sym} -200 -40 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -200 -80 0 0 {name=io5 lab=vss}
N -200 -80 -200 -80 {lab=vss}
C {devices/lab_pin.sym} -200 -80 0 0 {name=p6 sig_type=std_logic lab=vss}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=r1
w=2u
l=2.76u
m=1
b=0
model=rhigh
spiceprefix=X
mm_ok=0
body=vss
}
N 0 -30 0 -30 {lab=vdd}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 0 30 0 30 {lab=out}
C {devices/lab_pin.sym} 0 30 0 0 {name=p8 sig_type=std_logic lab=out}
C {sg13g2_pr/cap_rfcmim.sym} 180 0 0 0 {name=c1
w=230u
l=230.4u
wfeed=2u
m=1
model=cap_rfcmim
spiceprefix=X
mm_ok=0
}
N 180 -30 180 -30 {lab=out}
C {devices/lab_pin.sym} 180 -30 0 0 {name=p9 sig_type=std_logic lab=out}
N 180 30 180 30 {lab=vss}
C {devices/lab_pin.sym} 180 30 0 0 {name=p10 sig_type=std_logic lab=vss}
N 150 0 150 0 {lab=vss}
C {devices/lab_pin.sym} 150 0 1 0 {name=p11 sig_type=std_logic lab=vss}
