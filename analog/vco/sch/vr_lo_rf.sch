v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -80 0 0 {name=mid lab=mid}
C {devices/iopin.sym} -200 -120 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_rf}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=rf1
w=5.000000e-07
l=8.061000e-06
b=16
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 -30 0 -30 {lab=vout}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=vout}
N 0 30 0 30 {lab=mid}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=mid}
C {sg13g2_pr/rhigh.sym} 220 0 0 0 {name=rf2
w=5.000000e-07
l=8.061000e-06
b=16
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 220 -30 220 -30 {lab=mid}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=mid}
N 220 30 220 30 {lab=gnd}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=gnd}
