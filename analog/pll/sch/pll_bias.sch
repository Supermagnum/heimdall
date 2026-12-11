v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -80 0 0 {name=pbias lab=pbias}
C {devices/iopin.sym} -200 -120 0 0 {name=nbias lab=nbias}
C {devices/iopin.sym} -200 -160 0 0 {name=iout lab=iout}
C {devices/iopin.sym} -200 -200 0 0 {name=sw1 lab=sw1}
C {devices/iopin.sym} -200 -240 0 0 {name=sw2 lab=sw2}
C {devices/iopin.sym} -200 -280 0 0 {name=sw3 lab=sw3}
C {devices/iopin.sym} -200 -320 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -360 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.5 bias generator + I_cp DAC (step4)}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mbn
w=2u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=ibn}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=ibn}
N -20 0 -20 0 {lab=ibn}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=ibn}
N 20 30 20 30 {lab=gnd}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=gnd}
N 20 0 20 0 {lab=gnd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=mtn
w=2u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=tn}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=tn}
N 200 0 200 0 {lab=ibn}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=ibn}
N 240 30 240 30 {lab=gnd}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=gnd}
N 240 0 240 0 {lab=gnd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=mn1
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=a1}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=a1}
N 420 0 420 0 {lab=vx}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=vx}
N 460 30 460 30 {lab=tn}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=tn}
N 460 0 460 0 {lab=gnd}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=mn2
w=4u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=a2}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=a2}
N 640 0 640 0 {lab=vref}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=vref}
N 680 30 680 30 {lab=tn}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=tn}
N 680 0 680 0 {lab=gnd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 0 0 0 {name=mpa1
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 30 900 30 {lab=a1}
C {devices/lab_pin.sym} 900 30 0 0 {name=p17 sig_type=std_logic lab=a1}
N 860 0 860 0 {lab=a1}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=a1}
N 900 -30 900 -30 {lab=vdd}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p19 sig_type=std_logic lab=vdd}
N 900 0 900 0 {lab=vdd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 0 0 0 {name=mpa1o
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 30 1120 30 {lab=pbias}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p21 sig_type=std_logic lab=pbias}
N 1080 0 1080 0 {lab=a1}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=a1}
N 1120 -30 1120 -30 {lab=vdd}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p23 sig_type=std_logic lab=vdd}
N 1120 0 1120 0 {lab=vdd}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=mpa2
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=a2}
C {devices/lab_pin.sym} 20 150 0 0 {name=p25 sig_type=std_logic lab=a2}
N -20 120 -20 120 {lab=a2}
C {devices/lab_pin.sym} -20 120 0 1 {name=p26 sig_type=std_logic lab=a2}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=mpa2o
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=c2}
C {devices/lab_pin.sym} 240 150 0 0 {name=p29 sig_type=std_logic lab=c2}
N 200 120 200 120 {lab=a2}
C {devices/lab_pin.sym} 200 120 0 1 {name=p30 sig_type=std_logic lab=a2}
N 240 90 240 90 {lab=vdd}
C {devices/lab_pin.sym} 240 90 0 0 {name=p31 sig_type=std_logic lab=vdd}
N 240 120 240 120 {lab=vdd}
C {devices/lab_pin.sym} 240 120 0 0 {name=p32 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=mnc2
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=c2}
C {devices/lab_pin.sym} 460 90 0 0 {name=p33 sig_type=std_logic lab=c2}
N 420 120 420 120 {lab=c2}
C {devices/lab_pin.sym} 420 120 0 1 {name=p34 sig_type=std_logic lab=c2}
N 460 150 460 150 {lab=gnd}
C {devices/lab_pin.sym} 460 150 0 0 {name=p35 sig_type=std_logic lab=gnd}
N 460 120 460 120 {lab=gnd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p36 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=mnc2o
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=pbias}
C {devices/lab_pin.sym} 680 90 0 0 {name=p37 sig_type=std_logic lab=pbias}
N 640 120 640 120 {lab=c2}
C {devices/lab_pin.sym} 640 120 0 1 {name=p38 sig_type=std_logic lab=c2}
N 680 150 680 150 {lab=gnd}
C {devices/lab_pin.sym} 680 150 0 0 {name=p39 sig_type=std_logic lab=gnd}
N 680 120 680 120 {lab=gnd}
C {devices/lab_pin.sym} 680 120 0 0 {name=p40 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 120 0 0 {name=mbp
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 150 900 150 {lab=ibp}
C {devices/lab_pin.sym} 900 150 0 0 {name=p41 sig_type=std_logic lab=ibp}
N 860 120 860 120 {lab=ibp}
C {devices/lab_pin.sym} 860 120 0 1 {name=p42 sig_type=std_logic lab=ibp}
N 900 90 900 90 {lab=vdd}
C {devices/lab_pin.sym} 900 90 0 0 {name=p43 sig_type=std_logic lab=vdd}
N 900 120 900 120 {lab=vdd}
C {devices/lab_pin.sym} 900 120 0 0 {name=p44 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=mtp
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=tp}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p45 sig_type=std_logic lab=tp}
N 1080 120 1080 120 {lab=ibp}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p46 sig_type=std_logic lab=ibp}
N 1120 90 1120 90 {lab=vdd}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p47 sig_type=std_logic lab=vdd}
N 1120 120 1120 120 {lab=vdd}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p48 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 240 0 0 {name=mp1
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 270 20 270 {lab=b1}
C {devices/lab_pin.sym} 20 270 0 0 {name=p49 sig_type=std_logic lab=b1}
N -20 240 -20 240 {lab=vx}
C {devices/lab_pin.sym} -20 240 0 1 {name=p50 sig_type=std_logic lab=vx}
N 20 210 20 210 {lab=tp}
C {devices/lab_pin.sym} 20 210 0 0 {name=p51 sig_type=std_logic lab=tp}
N 20 240 20 240 {lab=vdd}
C {devices/lab_pin.sym} 20 240 0 0 {name=p52 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=mp2
w=8u
l=0.5u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=b2}
C {devices/lab_pin.sym} 240 270 0 0 {name=p53 sig_type=std_logic lab=b2}
N 200 240 200 240 {lab=vref}
C {devices/lab_pin.sym} 200 240 0 1 {name=p54 sig_type=std_logic lab=vref}
N 240 210 240 210 {lab=tp}
C {devices/lab_pin.sym} 240 210 0 0 {name=p55 sig_type=std_logic lab=tp}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p56 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=mnb1
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=b1}
C {devices/lab_pin.sym} 460 210 0 0 {name=p57 sig_type=std_logic lab=b1}
N 420 240 420 240 {lab=b1}
C {devices/lab_pin.sym} 420 240 0 1 {name=p58 sig_type=std_logic lab=b1}
N 460 270 460 270 {lab=gnd}
C {devices/lab_pin.sym} 460 270 0 0 {name=p59 sig_type=std_logic lab=gnd}
N 460 240 460 240 {lab=gnd}
C {devices/lab_pin.sym} 460 240 0 0 {name=p60 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 240 0 0 {name=mnb1o
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 210 680 210 {lab=pbias}
C {devices/lab_pin.sym} 680 210 0 0 {name=p61 sig_type=std_logic lab=pbias}
N 640 240 640 240 {lab=b1}
C {devices/lab_pin.sym} 640 240 0 1 {name=p62 sig_type=std_logic lab=b1}
N 680 270 680 270 {lab=gnd}
C {devices/lab_pin.sym} 680 270 0 0 {name=p63 sig_type=std_logic lab=gnd}
N 680 240 680 240 {lab=gnd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p64 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=mnb2
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=b2}
C {devices/lab_pin.sym} 900 210 0 0 {name=p65 sig_type=std_logic lab=b2}
N 860 240 860 240 {lab=b2}
C {devices/lab_pin.sym} 860 240 0 1 {name=p66 sig_type=std_logic lab=b2}
N 900 270 900 270 {lab=gnd}
C {devices/lab_pin.sym} 900 270 0 0 {name=p67 sig_type=std_logic lab=gnd}
N 900 240 900 240 {lab=gnd}
C {devices/lab_pin.sym} 900 240 0 0 {name=p68 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 240 0 0 {name=mnb2o
w=1u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 210 1120 210 {lab=d2}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p69 sig_type=std_logic lab=d2}
N 1080 240 1080 240 {lab=b2}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p70 sig_type=std_logic lab=b2}
N 1120 270 1120 270 {lab=gnd}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p71 sig_type=std_logic lab=gnd}
N 1120 240 1120 240 {lab=gnd}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p72 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 360 0 0 {name=mpd2
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 390 20 390 {lab=d2}
C {devices/lab_pin.sym} 20 390 0 0 {name=p73 sig_type=std_logic lab=d2}
N -20 360 -20 360 {lab=d2}
C {devices/lab_pin.sym} -20 360 0 1 {name=p74 sig_type=std_logic lab=d2}
N 20 330 20 330 {lab=vdd}
C {devices/lab_pin.sym} 20 330 0 0 {name=p75 sig_type=std_logic lab=vdd}
N 20 360 20 360 {lab=vdd}
C {devices/lab_pin.sym} 20 360 0 0 {name=p76 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=mpd2o
w=2u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=pbias}
C {devices/lab_pin.sym} 240 390 0 0 {name=p77 sig_type=std_logic lab=pbias}
N 200 360 200 360 {lab=d2}
C {devices/lab_pin.sym} 200 360 0 1 {name=p78 sig_type=std_logic lab=d2}
N 240 330 240 330 {lab=vdd}
C {devices/lab_pin.sym} 240 330 0 0 {name=p79 sig_type=std_logic lab=vdd}
N 240 360 240 360 {lab=vdd}
C {devices/lab_pin.sym} 240 360 0 0 {name=p80 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 360 0 0 {name=mb0
w=20u
l=2u
ng=10
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 390 460 390 {lab=vx}
C {devices/lab_pin.sym} 460 390 0 0 {name=p81 sig_type=std_logic lab=vx}
N 420 360 420 360 {lab=pbias}
C {devices/lab_pin.sym} 420 360 0 1 {name=p82 sig_type=std_logic lab=pbias}
N 460 330 460 330 {lab=vdd}
C {devices/lab_pin.sym} 460 330 0 0 {name=p83 sig_type=std_logic lab=vdd}
N 460 360 460 360 {lab=vdd}
C {devices/lab_pin.sym} 460 360 0 0 {name=p84 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=mnf
w=20u
l=2u
ng=10
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=nbias}
C {devices/lab_pin.sym} 680 390 0 0 {name=p85 sig_type=std_logic lab=nbias}
N 640 360 640 360 {lab=pbias}
C {devices/lab_pin.sym} 640 360 0 1 {name=p86 sig_type=std_logic lab=pbias}
N 680 330 680 330 {lab=vdd}
C {devices/lab_pin.sym} 680 330 0 0 {name=p87 sig_type=std_logic lab=vdd}
N 680 360 680 360 {lab=vdd}
C {devices/lab_pin.sym} 680 360 0 0 {name=p88 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=mnd
w=10u
l=2u
ng=10
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=nbias}
C {devices/lab_pin.sym} 900 330 0 0 {name=p89 sig_type=std_logic lab=nbias}
N 860 360 860 360 {lab=nbias}
C {devices/lab_pin.sym} 860 360 0 1 {name=p90 sig_type=std_logic lab=nbias}
N 900 390 900 390 {lab=gnd}
C {devices/lab_pin.sym} 900 390 0 0 {name=p91 sig_type=std_logic lab=gnd}
N 900 360 900 360 {lab=gnd}
C {devices/lab_pin.sym} 900 360 0 0 {name=p92 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 360 0 0 {name=msu1a
w=0.15u
l=10u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 390 1120 390 {lab=xsun}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p93 sig_type=std_logic lab=xsun}
N 1080 360 1080 360 {lab=gnd}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p94 sig_type=std_logic lab=gnd}
N 1120 330 1120 330 {lab=xsuna}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p95 sig_type=std_logic lab=xsuna}
N 1120 360 1120 360 {lab=vdd}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p96 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 480 0 0 {name=msu1b
w=0.15u
l=10u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 510 20 510 {lab=xsuna}
C {devices/lab_pin.sym} 20 510 0 0 {name=p97 sig_type=std_logic lab=xsuna}
N -20 480 -20 480 {lab=gnd}
C {devices/lab_pin.sym} -20 480 0 1 {name=p98 sig_type=std_logic lab=gnd}
N 20 450 20 450 {lab=vdd}
C {devices/lab_pin.sym} 20 450 0 0 {name=p99 sig_type=std_logic lab=vdd}
N 20 480 20 480 {lab=vdd}
C {devices/lab_pin.sym} 20 480 0 0 {name=p100 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 480 0 0 {name=msu2
w=4u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 450 240 450 {lab=xsun}
C {devices/lab_pin.sym} 240 450 0 0 {name=p101 sig_type=std_logic lab=xsun}
N 200 480 200 480 {lab=nbias}
C {devices/lab_pin.sym} 200 480 0 1 {name=p102 sig_type=std_logic lab=nbias}
N 240 510 240 510 {lab=gnd}
C {devices/lab_pin.sym} 240 510 0 0 {name=p103 sig_type=std_logic lab=gnd}
N 240 480 240 480 {lab=gnd}
C {devices/lab_pin.sym} 240 480 0 0 {name=p104 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 480 0 0 {name=msu3
w=1u
l=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 450 460 450 {lab=pbias}
C {devices/lab_pin.sym} 460 450 0 0 {name=p105 sig_type=std_logic lab=pbias}
N 420 480 420 480 {lab=xsun}
C {devices/lab_pin.sym} 420 480 0 1 {name=p106 sig_type=std_logic lab=xsun}
N 460 510 460 510 {lab=gnd}
C {devices/lab_pin.sym} 460 510 0 0 {name=p107 sig_type=std_logic lab=gnd}
N 460 480 460 480 {lab=gnd}
C {devices/lab_pin.sym} 460 480 0 0 {name=p108 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 480 0 0 {name=mtbn
w=4u
l=2u
ng=2
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 510 680 510 {lab=ibn}
C {devices/lab_pin.sym} 680 510 0 0 {name=p109 sig_type=std_logic lab=ibn}
N 640 480 640 480 {lab=pbias}
C {devices/lab_pin.sym} 640 480 0 1 {name=p110 sig_type=std_logic lab=pbias}
N 680 450 680 450 {lab=vdd}
C {devices/lab_pin.sym} 680 450 0 0 {name=p111 sig_type=std_logic lab=vdd}
N 680 480 680 480 {lab=vdd}
C {devices/lab_pin.sym} 680 480 0 0 {name=p112 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 480 0 0 {name=mtbp
w=2u
l=2u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 450 900 450 {lab=ibp}
C {devices/lab_pin.sym} 900 450 0 0 {name=p113 sig_type=std_logic lab=ibp}
N 860 480 860 480 {lab=nbias}
C {devices/lab_pin.sym} 860 480 0 1 {name=p114 sig_type=std_logic lab=nbias}
N 900 510 900 510 {lab=gnd}
C {devices/lab_pin.sym} 900 510 0 0 {name=p115 sig_type=std_logic lab=gnd}
N 900 480 900 480 {lab=gnd}
C {devices/lab_pin.sym} 900 480 0 0 {name=p116 sig_type=std_logic lab=gnd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 480 0 0 {name=mdac0
w=50u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 510 1120 510 {lab=xd0}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p117 sig_type=std_logic lab=xd0}
N 1080 480 1080 480 {lab=pbias}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p118 sig_type=std_logic lab=pbias}
N 1120 450 1120 450 {lab=vdd}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p119 sig_type=std_logic lab=vdd}
N 1120 480 1120 480 {lab=vdd}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p120 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 600 0 0 {name=msw0
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 630 20 630 {lab=iout}
C {devices/lab_pin.sym} 20 630 0 0 {name=p121 sig_type=std_logic lab=iout}
N -20 600 -20 600 {lab=gnd}
C {devices/lab_pin.sym} -20 600 0 1 {name=p122 sig_type=std_logic lab=gnd}
N 20 570 20 570 {lab=xd0}
C {devices/lab_pin.sym} 20 570 0 0 {name=p123 sig_type=std_logic lab=xd0}
N 20 600 20 600 {lab=vdd}
C {devices/lab_pin.sym} 20 600 0 0 {name=p124 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 600 0 0 {name=mdac1
w=50u
l=2u
ng=25
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 630 240 630 {lab=xd1}
C {devices/lab_pin.sym} 240 630 0 0 {name=p125 sig_type=std_logic lab=xd1}
N 200 600 200 600 {lab=pbias}
C {devices/lab_pin.sym} 200 600 0 1 {name=p126 sig_type=std_logic lab=pbias}
N 240 570 240 570 {lab=vdd}
C {devices/lab_pin.sym} 240 570 0 0 {name=p127 sig_type=std_logic lab=vdd}
N 240 600 240 600 {lab=vdd}
C {devices/lab_pin.sym} 240 600 0 0 {name=p128 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 600 0 0 {name=msw1
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 630 460 630 {lab=iout}
C {devices/lab_pin.sym} 460 630 0 0 {name=p129 sig_type=std_logic lab=iout}
N 420 600 420 600 {lab=sw1}
C {devices/lab_pin.sym} 420 600 0 1 {name=p130 sig_type=std_logic lab=sw1}
N 460 570 460 570 {lab=xd1}
C {devices/lab_pin.sym} 460 570 0 0 {name=p131 sig_type=std_logic lab=xd1}
N 460 600 460 600 {lab=vdd}
C {devices/lab_pin.sym} 460 600 0 0 {name=p132 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 600 0 0 {name=mdac2
w=100u
l=2u
ng=50
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 630 680 630 {lab=xd2}
C {devices/lab_pin.sym} 680 630 0 0 {name=p133 sig_type=std_logic lab=xd2}
N 640 600 640 600 {lab=pbias}
C {devices/lab_pin.sym} 640 600 0 1 {name=p134 sig_type=std_logic lab=pbias}
N 680 570 680 570 {lab=vdd}
C {devices/lab_pin.sym} 680 570 0 0 {name=p135 sig_type=std_logic lab=vdd}
N 680 600 680 600 {lab=vdd}
C {devices/lab_pin.sym} 680 600 0 0 {name=p136 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 600 0 0 {name=msw2
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 630 900 630 {lab=iout}
C {devices/lab_pin.sym} 900 630 0 0 {name=p137 sig_type=std_logic lab=iout}
N 860 600 860 600 {lab=sw2}
C {devices/lab_pin.sym} 860 600 0 1 {name=p138 sig_type=std_logic lab=sw2}
N 900 570 900 570 {lab=xd2}
C {devices/lab_pin.sym} 900 570 0 0 {name=p139 sig_type=std_logic lab=xd2}
N 900 600 900 600 {lab=vdd}
C {devices/lab_pin.sym} 900 600 0 0 {name=p140 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 600 0 0 {name=mdac3
w=200u
l=2u
ng=100
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 630 1120 630 {lab=xd3}
C {devices/lab_pin.sym} 1120 630 0 0 {name=p141 sig_type=std_logic lab=xd3}
N 1080 600 1080 600 {lab=pbias}
C {devices/lab_pin.sym} 1080 600 0 1 {name=p142 sig_type=std_logic lab=pbias}
N 1120 570 1120 570 {lab=vdd}
C {devices/lab_pin.sym} 1120 570 0 0 {name=p143 sig_type=std_logic lab=vdd}
N 1120 600 1120 600 {lab=vdd}
C {devices/lab_pin.sym} 1120 600 0 0 {name=p144 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 720 0 0 {name=msw3
w=8u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 750 20 750 {lab=iout}
C {devices/lab_pin.sym} 20 750 0 0 {name=p145 sig_type=std_logic lab=iout}
N -20 720 -20 720 {lab=sw3}
C {devices/lab_pin.sym} -20 720 0 1 {name=p146 sig_type=std_logic lab=sw3}
N 20 690 20 690 {lab=xd3}
C {devices/lab_pin.sym} 20 690 0 0 {name=p147 sig_type=std_logic lab=xd3}
N 20 720 20 720 {lab=vdd}
C {devices/lab_pin.sym} 20 720 0 0 {name=p148 sig_type=std_logic lab=vdd}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=rb
w=5.000000e-07
l=1.478600e-05
b=0
m=1
model=rhigh
body=gnd
spiceprefix=X
mm_ok=1
}
N 0 -30 0 -30 {lab=vx}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=vx}
N 0 30 0 30 {lab=gnd}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=gnd}
