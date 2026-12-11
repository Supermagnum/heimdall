v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=n1 lab=n1}
C {devices/iopin.sym} -200 -80 0 0 {name=n2 lab=n2}
C {devices/iopin.sym} -200 -120 0 0 {name=n3 lab=n3}
C {devices/iopin.sym} -200 -160 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -200 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5a loop filter}
C {sg13g2_pr/moscap_n.sym} 0 0 0 0 {name=c1n0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 0 0 0 {lab=n1}
C {devices/lab_pin.sym} 0 0 0 0 {name=p1 sig_type=std_logic lab=n1}
N 0 60 0 60 {lab=gnd}
C {devices/lab_pin.sym} 0 60 0 0 {name=p2 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 0 0 0 {name=c1p0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 0 220 0 {lab=n1}
C {devices/lab_pin.sym} 220 0 0 0 {name=p3 sig_type=std_logic lab=n1}
N 220 60 220 60 {lab=vdd}
C {devices/lab_pin.sym} 220 60 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 0 0 0 {name=c1n1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 0 440 0 {lab=n1}
C {devices/lab_pin.sym} 440 0 0 0 {name=p5 sig_type=std_logic lab=n1}
N 440 60 440 60 {lab=gnd}
C {devices/lab_pin.sym} 440 60 0 0 {name=p6 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 0 0 0 {name=c1p1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 0 660 0 {lab=n1}
C {devices/lab_pin.sym} 660 0 0 0 {name=p7 sig_type=std_logic lab=n1}
N 660 60 660 60 {lab=vdd}
C {devices/lab_pin.sym} 660 60 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 0 0 0 {name=c1n2
w=1.118000e-05
l=1.118000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 0 880 0 {lab=n1}
C {devices/lab_pin.sym} 880 0 0 0 {name=p9 sig_type=std_logic lab=n1}
N 880 60 880 60 {lab=gnd}
C {devices/lab_pin.sym} 880 60 0 0 {name=p10 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 0 0 0 {name=c1p2
w=1.118000e-05
l=1.118000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 0 1100 0 {lab=n1}
C {devices/lab_pin.sym} 1100 0 0 0 {name=p11 sig_type=std_logic lab=n1}
N 1100 60 1100 60 {lab=vdd}
C {devices/lab_pin.sym} 1100 60 0 0 {name=p12 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 120 0 0 {name=c2n0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 120 0 120 {lab=n2}
C {devices/lab_pin.sym} 0 120 0 0 {name=p13 sig_type=std_logic lab=n2}
N 0 180 0 180 {lab=gnd}
C {devices/lab_pin.sym} 0 180 0 0 {name=p14 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 120 0 0 {name=c2p0
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 120 220 120 {lab=n2}
C {devices/lab_pin.sym} 220 120 0 0 {name=p15 sig_type=std_logic lab=n2}
N 220 180 220 180 {lab=vdd}
C {devices/lab_pin.sym} 220 180 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 120 0 0 {name=c2n1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 120 440 120 {lab=n2}
C {devices/lab_pin.sym} 440 120 0 0 {name=p17 sig_type=std_logic lab=n2}
N 440 180 440 180 {lab=gnd}
C {devices/lab_pin.sym} 440 180 0 0 {name=p18 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 120 0 0 {name=c2p1
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 120 660 120 {lab=n2}
C {devices/lab_pin.sym} 660 120 0 0 {name=p19 sig_type=std_logic lab=n2}
N 660 180 660 180 {lab=vdd}
C {devices/lab_pin.sym} 660 180 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 120 0 0 {name=c2n2
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 120 880 120 {lab=n2}
C {devices/lab_pin.sym} 880 120 0 0 {name=p21 sig_type=std_logic lab=n2}
N 880 180 880 180 {lab=gnd}
C {devices/lab_pin.sym} 880 180 0 0 {name=p22 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 120 0 0 {name=c2p2
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 120 1100 120 {lab=n2}
C {devices/lab_pin.sym} 1100 120 0 0 {name=p23 sig_type=std_logic lab=n2}
N 1100 180 1100 180 {lab=vdd}
C {devices/lab_pin.sym} 1100 180 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 240 0 0 {name=c2n3
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 240 0 240 {lab=n2}
C {devices/lab_pin.sym} 0 240 0 0 {name=p25 sig_type=std_logic lab=n2}
N 0 300 0 300 {lab=gnd}
C {devices/lab_pin.sym} 0 300 0 0 {name=p26 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 240 0 0 {name=c2p3
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 240 220 240 {lab=n2}
C {devices/lab_pin.sym} 220 240 0 0 {name=p27 sig_type=std_logic lab=n2}
N 220 300 220 300 {lab=vdd}
C {devices/lab_pin.sym} 220 300 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 240 0 0 {name=c2n4
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 240 440 240 {lab=n2}
C {devices/lab_pin.sym} 440 240 0 0 {name=p29 sig_type=std_logic lab=n2}
N 440 300 440 300 {lab=gnd}
C {devices/lab_pin.sym} 440 300 0 0 {name=p30 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 240 0 0 {name=c2p4
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 240 660 240 {lab=n2}
C {devices/lab_pin.sym} 660 240 0 0 {name=p31 sig_type=std_logic lab=n2}
N 660 300 660 300 {lab=vdd}
C {devices/lab_pin.sym} 660 300 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 240 0 0 {name=c2n5
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 240 880 240 {lab=n2}
C {devices/lab_pin.sym} 880 240 0 0 {name=p33 sig_type=std_logic lab=n2}
N 880 300 880 300 {lab=gnd}
C {devices/lab_pin.sym} 880 300 0 0 {name=p34 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 240 0 0 {name=c2p5
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 240 1100 240 {lab=n2}
C {devices/lab_pin.sym} 1100 240 0 0 {name=p35 sig_type=std_logic lab=n2}
N 1100 300 1100 300 {lab=vdd}
C {devices/lab_pin.sym} 1100 300 0 0 {name=p36 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 360 0 0 {name=c2n6
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 360 0 360 {lab=n2}
C {devices/lab_pin.sym} 0 360 0 0 {name=p37 sig_type=std_logic lab=n2}
N 0 420 0 420 {lab=gnd}
C {devices/lab_pin.sym} 0 420 0 0 {name=p38 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 360 0 0 {name=c2p6
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 360 220 360 {lab=n2}
C {devices/lab_pin.sym} 220 360 0 0 {name=p39 sig_type=std_logic lab=n2}
N 220 420 220 420 {lab=vdd}
C {devices/lab_pin.sym} 220 420 0 0 {name=p40 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 360 0 0 {name=c2n7
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 360 440 360 {lab=n2}
C {devices/lab_pin.sym} 440 360 0 0 {name=p41 sig_type=std_logic lab=n2}
N 440 420 440 420 {lab=gnd}
C {devices/lab_pin.sym} 440 420 0 0 {name=p42 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 360 0 0 {name=c2p7
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 360 660 360 {lab=n2}
C {devices/lab_pin.sym} 660 360 0 0 {name=p43 sig_type=std_logic lab=n2}
N 660 420 660 420 {lab=vdd}
C {devices/lab_pin.sym} 660 420 0 0 {name=p44 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 360 0 0 {name=c2n8
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 360 880 360 {lab=n2}
C {devices/lab_pin.sym} 880 360 0 0 {name=p45 sig_type=std_logic lab=n2}
N 880 420 880 420 {lab=gnd}
C {devices/lab_pin.sym} 880 420 0 0 {name=p46 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 360 0 0 {name=c2p8
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 360 1100 360 {lab=n2}
C {devices/lab_pin.sym} 1100 360 0 0 {name=p47 sig_type=std_logic lab=n2}
N 1100 420 1100 420 {lab=vdd}
C {devices/lab_pin.sym} 1100 420 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 480 0 0 {name=c2n9
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 480 0 480 {lab=n2}
C {devices/lab_pin.sym} 0 480 0 0 {name=p49 sig_type=std_logic lab=n2}
N 0 540 0 540 {lab=gnd}
C {devices/lab_pin.sym} 0 540 0 0 {name=p50 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 480 0 0 {name=c2p9
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 480 220 480 {lab=n2}
C {devices/lab_pin.sym} 220 480 0 0 {name=p51 sig_type=std_logic lab=n2}
N 220 540 220 540 {lab=vdd}
C {devices/lab_pin.sym} 220 540 0 0 {name=p52 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 480 0 0 {name=c2n10
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 480 440 480 {lab=n2}
C {devices/lab_pin.sym} 440 480 0 0 {name=p53 sig_type=std_logic lab=n2}
N 440 540 440 540 {lab=gnd}
C {devices/lab_pin.sym} 440 540 0 0 {name=p54 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 480 0 0 {name=c2p10
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 480 660 480 {lab=n2}
C {devices/lab_pin.sym} 660 480 0 0 {name=p55 sig_type=std_logic lab=n2}
N 660 540 660 540 {lab=vdd}
C {devices/lab_pin.sym} 660 540 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 480 0 0 {name=c2n11
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 480 880 480 {lab=n2}
C {devices/lab_pin.sym} 880 480 0 0 {name=p57 sig_type=std_logic lab=n2}
N 880 540 880 540 {lab=gnd}
C {devices/lab_pin.sym} 880 540 0 0 {name=p58 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 480 0 0 {name=c2p11
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 480 1100 480 {lab=n2}
C {devices/lab_pin.sym} 1100 480 0 0 {name=p59 sig_type=std_logic lab=n2}
N 1100 540 1100 540 {lab=vdd}
C {devices/lab_pin.sym} 1100 540 0 0 {name=p60 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 600 0 0 {name=c2n12
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 600 0 600 {lab=n2}
C {devices/lab_pin.sym} 0 600 0 0 {name=p61 sig_type=std_logic lab=n2}
N 0 660 0 660 {lab=gnd}
C {devices/lab_pin.sym} 0 660 0 0 {name=p62 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 600 0 0 {name=c2p12
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 600 220 600 {lab=n2}
C {devices/lab_pin.sym} 220 600 0 0 {name=p63 sig_type=std_logic lab=n2}
N 220 660 220 660 {lab=vdd}
C {devices/lab_pin.sym} 220 660 0 0 {name=p64 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 600 0 0 {name=c2n13
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 600 440 600 {lab=n2}
C {devices/lab_pin.sym} 440 600 0 0 {name=p65 sig_type=std_logic lab=n2}
N 440 660 440 660 {lab=gnd}
C {devices/lab_pin.sym} 440 660 0 0 {name=p66 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 600 0 0 {name=c2p13
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 600 660 600 {lab=n2}
C {devices/lab_pin.sym} 660 600 0 0 {name=p67 sig_type=std_logic lab=n2}
N 660 660 660 660 {lab=vdd}
C {devices/lab_pin.sym} 660 660 0 0 {name=p68 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 600 0 0 {name=c2n14
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 600 880 600 {lab=n2}
C {devices/lab_pin.sym} 880 600 0 0 {name=p69 sig_type=std_logic lab=n2}
N 880 660 880 660 {lab=gnd}
C {devices/lab_pin.sym} 880 660 0 0 {name=p70 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 600 0 0 {name=c2p14
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 600 1100 600 {lab=n2}
C {devices/lab_pin.sym} 1100 600 0 0 {name=p71 sig_type=std_logic lab=n2}
N 1100 660 1100 660 {lab=vdd}
C {devices/lab_pin.sym} 1100 660 0 0 {name=p72 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 720 0 0 {name=c2n15
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 720 0 720 {lab=n2}
C {devices/lab_pin.sym} 0 720 0 0 {name=p73 sig_type=std_logic lab=n2}
N 0 780 0 780 {lab=gnd}
C {devices/lab_pin.sym} 0 780 0 0 {name=p74 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 720 0 0 {name=c2p15
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 720 220 720 {lab=n2}
C {devices/lab_pin.sym} 220 720 0 0 {name=p75 sig_type=std_logic lab=n2}
N 220 780 220 780 {lab=vdd}
C {devices/lab_pin.sym} 220 780 0 0 {name=p76 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 720 0 0 {name=c2n16
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 720 440 720 {lab=n2}
C {devices/lab_pin.sym} 440 720 0 0 {name=p77 sig_type=std_logic lab=n2}
N 440 780 440 780 {lab=gnd}
C {devices/lab_pin.sym} 440 780 0 0 {name=p78 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 720 0 0 {name=c2p16
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 720 660 720 {lab=n2}
C {devices/lab_pin.sym} 660 720 0 0 {name=p79 sig_type=std_logic lab=n2}
N 660 780 660 780 {lab=vdd}
C {devices/lab_pin.sym} 660 780 0 0 {name=p80 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 720 0 0 {name=c2n17
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 720 880 720 {lab=n2}
C {devices/lab_pin.sym} 880 720 0 0 {name=p81 sig_type=std_logic lab=n2}
N 880 780 880 780 {lab=gnd}
C {devices/lab_pin.sym} 880 780 0 0 {name=p82 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 720 0 0 {name=c2p17
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 720 1100 720 {lab=n2}
C {devices/lab_pin.sym} 1100 720 0 0 {name=p83 sig_type=std_logic lab=n2}
N 1100 780 1100 780 {lab=vdd}
C {devices/lab_pin.sym} 1100 780 0 0 {name=p84 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 840 0 0 {name=c2n18
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 840 0 840 {lab=n2}
C {devices/lab_pin.sym} 0 840 0 0 {name=p85 sig_type=std_logic lab=n2}
N 0 900 0 900 {lab=gnd}
C {devices/lab_pin.sym} 0 900 0 0 {name=p86 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 840 0 0 {name=c2p18
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 840 220 840 {lab=n2}
C {devices/lab_pin.sym} 220 840 0 0 {name=p87 sig_type=std_logic lab=n2}
N 220 900 220 900 {lab=vdd}
C {devices/lab_pin.sym} 220 900 0 0 {name=p88 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 840 0 0 {name=c2n19
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 840 440 840 {lab=n2}
C {devices/lab_pin.sym} 440 840 0 0 {name=p89 sig_type=std_logic lab=n2}
N 440 900 440 900 {lab=gnd}
C {devices/lab_pin.sym} 440 900 0 0 {name=p90 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 840 0 0 {name=c2p19
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 840 660 840 {lab=n2}
C {devices/lab_pin.sym} 660 840 0 0 {name=p91 sig_type=std_logic lab=n2}
N 660 900 660 900 {lab=vdd}
C {devices/lab_pin.sym} 660 900 0 0 {name=p92 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 840 0 0 {name=c2n20
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 840 880 840 {lab=n2}
C {devices/lab_pin.sym} 880 840 0 0 {name=p93 sig_type=std_logic lab=n2}
N 880 900 880 900 {lab=gnd}
C {devices/lab_pin.sym} 880 900 0 0 {name=p94 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 840 0 0 {name=c2p20
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 840 1100 840 {lab=n2}
C {devices/lab_pin.sym} 1100 840 0 0 {name=p95 sig_type=std_logic lab=n2}
N 1100 900 1100 900 {lab=vdd}
C {devices/lab_pin.sym} 1100 900 0 0 {name=p96 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 960 0 0 {name=c2n21
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 960 0 960 {lab=n2}
C {devices/lab_pin.sym} 0 960 0 0 {name=p97 sig_type=std_logic lab=n2}
N 0 1020 0 1020 {lab=gnd}
C {devices/lab_pin.sym} 0 1020 0 0 {name=p98 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 960 0 0 {name=c2p21
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 960 220 960 {lab=n2}
C {devices/lab_pin.sym} 220 960 0 0 {name=p99 sig_type=std_logic lab=n2}
N 220 1020 220 1020 {lab=vdd}
C {devices/lab_pin.sym} 220 1020 0 0 {name=p100 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 960 0 0 {name=c2n22
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 960 440 960 {lab=n2}
C {devices/lab_pin.sym} 440 960 0 0 {name=p101 sig_type=std_logic lab=n2}
N 440 1020 440 1020 {lab=gnd}
C {devices/lab_pin.sym} 440 1020 0 0 {name=p102 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 960 0 0 {name=c2p22
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 960 660 960 {lab=n2}
C {devices/lab_pin.sym} 660 960 0 0 {name=p103 sig_type=std_logic lab=n2}
N 660 1020 660 1020 {lab=vdd}
C {devices/lab_pin.sym} 660 1020 0 0 {name=p104 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 960 0 0 {name=c2n23
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 960 880 960 {lab=n2}
C {devices/lab_pin.sym} 880 960 0 0 {name=p105 sig_type=std_logic lab=n2}
N 880 1020 880 1020 {lab=gnd}
C {devices/lab_pin.sym} 880 1020 0 0 {name=p106 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 960 0 0 {name=c2p23
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 960 1100 960 {lab=n2}
C {devices/lab_pin.sym} 1100 960 0 0 {name=p107 sig_type=std_logic lab=n2}
N 1100 1020 1100 1020 {lab=vdd}
C {devices/lab_pin.sym} 1100 1020 0 0 {name=p108 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 1080 0 0 {name=c2n24
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 1080 0 1080 {lab=n2}
C {devices/lab_pin.sym} 0 1080 0 0 {name=p109 sig_type=std_logic lab=n2}
N 0 1140 0 1140 {lab=gnd}
C {devices/lab_pin.sym} 0 1140 0 0 {name=p110 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 1080 0 0 {name=c2p24
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 1080 220 1080 {lab=n2}
C {devices/lab_pin.sym} 220 1080 0 0 {name=p111 sig_type=std_logic lab=n2}
N 220 1140 220 1140 {lab=vdd}
C {devices/lab_pin.sym} 220 1140 0 0 {name=p112 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 1080 0 0 {name=c2n25
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 1080 440 1080 {lab=n2}
C {devices/lab_pin.sym} 440 1080 0 0 {name=p113 sig_type=std_logic lab=n2}
N 440 1140 440 1140 {lab=gnd}
C {devices/lab_pin.sym} 440 1140 0 0 {name=p114 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 1080 0 0 {name=c2p25
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 1080 660 1080 {lab=n2}
C {devices/lab_pin.sym} 660 1080 0 0 {name=p115 sig_type=std_logic lab=n2}
N 660 1140 660 1140 {lab=vdd}
C {devices/lab_pin.sym} 660 1140 0 0 {name=p116 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 1080 0 0 {name=c2n26
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 1080 880 1080 {lab=n2}
C {devices/lab_pin.sym} 880 1080 0 0 {name=p117 sig_type=std_logic lab=n2}
N 880 1140 880 1140 {lab=gnd}
C {devices/lab_pin.sym} 880 1140 0 0 {name=p118 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 1080 0 0 {name=c2p26
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 1080 1100 1080 {lab=n2}
C {devices/lab_pin.sym} 1100 1080 0 0 {name=p119 sig_type=std_logic lab=n2}
N 1100 1140 1100 1140 {lab=vdd}
C {devices/lab_pin.sym} 1100 1140 0 0 {name=p120 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 1200 0 0 {name=c2n27
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 1200 0 1200 {lab=n2}
C {devices/lab_pin.sym} 0 1200 0 0 {name=p121 sig_type=std_logic lab=n2}
N 0 1260 0 1260 {lab=gnd}
C {devices/lab_pin.sym} 0 1260 0 0 {name=p122 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 1200 0 0 {name=c2p27
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 1200 220 1200 {lab=n2}
C {devices/lab_pin.sym} 220 1200 0 0 {name=p123 sig_type=std_logic lab=n2}
N 220 1260 220 1260 {lab=vdd}
C {devices/lab_pin.sym} 220 1260 0 0 {name=p124 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 1200 0 0 {name=c2n28
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 1200 440 1200 {lab=n2}
C {devices/lab_pin.sym} 440 1200 0 0 {name=p125 sig_type=std_logic lab=n2}
N 440 1260 440 1260 {lab=gnd}
C {devices/lab_pin.sym} 440 1260 0 0 {name=p126 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 1200 0 0 {name=c2p28
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 1200 660 1200 {lab=n2}
C {devices/lab_pin.sym} 660 1200 0 0 {name=p127 sig_type=std_logic lab=n2}
N 660 1260 660 1260 {lab=vdd}
C {devices/lab_pin.sym} 660 1260 0 0 {name=p128 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 1200 0 0 {name=c2n29
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 1200 880 1200 {lab=n2}
C {devices/lab_pin.sym} 880 1200 0 0 {name=p129 sig_type=std_logic lab=n2}
N 880 1260 880 1260 {lab=gnd}
C {devices/lab_pin.sym} 880 1260 0 0 {name=p130 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 1200 0 0 {name=c2p29
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 1200 1100 1200 {lab=n2}
C {devices/lab_pin.sym} 1100 1200 0 0 {name=p131 sig_type=std_logic lab=n2}
N 1100 1260 1100 1260 {lab=vdd}
C {devices/lab_pin.sym} 1100 1260 0 0 {name=p132 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 0 1320 0 0 {name=c2n30
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 0 1320 0 1320 {lab=n2}
C {devices/lab_pin.sym} 0 1320 0 0 {name=p133 sig_type=std_logic lab=n2}
N 0 1380 0 1380 {lab=gnd}
C {devices/lab_pin.sym} 0 1380 0 0 {name=p134 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 220 1320 0 0 {name=c2p30
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 220 1320 220 1320 {lab=n2}
C {devices/lab_pin.sym} 220 1320 0 0 {name=p135 sig_type=std_logic lab=n2}
N 220 1380 220 1380 {lab=vdd}
C {devices/lab_pin.sym} 220 1380 0 0 {name=p136 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 440 1320 0 0 {name=c2n31
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 440 1320 440 1320 {lab=n2}
C {devices/lab_pin.sym} 440 1320 0 0 {name=p137 sig_type=std_logic lab=n2}
N 440 1380 440 1380 {lab=gnd}
C {devices/lab_pin.sym} 440 1380 0 0 {name=p138 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 660 1320 0 0 {name=c2p31
w=3.000000e-05
l=3.000000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 660 1320 660 1320 {lab=n2}
C {devices/lab_pin.sym} 660 1320 0 0 {name=p139 sig_type=std_logic lab=n2}
N 660 1380 660 1380 {lab=vdd}
C {devices/lab_pin.sym} 660 1380 0 0 {name=p140 sig_type=std_logic lab=vdd}
C {sg13g2_pr/moscap_n.sym} 880 1320 0 0 {name=c2n32
w=1.658000e-05
l=1.658000e-05
m=1
mm_ok=1
model=sg13_moscap_n
spiceprefix=X
}
N 880 1320 880 1320 {lab=n2}
C {devices/lab_pin.sym} 880 1320 0 0 {name=p141 sig_type=std_logic lab=n2}
N 880 1380 880 1380 {lab=gnd}
C {devices/lab_pin.sym} 880 1380 0 0 {name=p142 sig_type=std_logic lab=gnd}
C {sg13g2_pr/moscap_p.sym} 1100 1320 0 0 {name=c2p32
w=1.658000e-05
l=1.658000e-05
m=1
mm_ok=1
model=sg13_moscap_p
spiceprefix=X
}
N 1100 1320 1100 1320 {lab=n2}
C {devices/lab_pin.sym} 1100 1320 0 0 {name=p143 sig_type=std_logic lab=n2}
N 1100 1380 1100 1380 {lab=vdd}
C {devices/lab_pin.sym} 1100 1380 0 0 {name=p144 sig_type=std_logic lab=vdd}
C {sg13g2_pr/cap_cmim.sym} 0 1440 0 0 {name=c3
model=cap_cmim
lvs_model=cmim
w=4.531400e-05
l=4.531400e-05
m=1
mm_ok=1
spiceprefix=X
}
N 0 1410 0 1410 {lab=n3}
C {devices/lab_pin.sym} 0 1410 0 0 {name=p145 sig_type=std_logic lab=n3}
N 0 1470 0 1470 {lab=gnd}
C {devices/lab_pin.sym} 0 1470 0 0 {name=p146 sig_type=std_logic lab=gnd}
C {sg13g2_pr/rhigh.sym} 220 1440 0 0 {name=r1
w=5.000000e-07
l=7.990000e-06
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 220 1410 220 1410 {lab=n1}
C {devices/lab_pin.sym} 220 1410 0 0 {name=p147 sig_type=std_logic lab=n1}
N 220 1470 220 1470 {lab=n2}
C {devices/lab_pin.sym} 220 1470 0 0 {name=p148 sig_type=std_logic lab=n2}
C {sg13g2_pr/rhigh.sym} 440 1440 0 0 {name=r3
w=5.000000e-07
l=3.803000e-05
b=0
m=1
ps=0.000000e+00
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 440 1410 440 1410 {lab=n1}
C {devices/lab_pin.sym} 440 1410 0 0 {name=p149 sig_type=std_logic lab=n1}
N 440 1470 440 1470 {lab=n3}
C {devices/lab_pin.sym} 440 1470 0 0 {name=p150 sig_type=std_logic lab=n3}
