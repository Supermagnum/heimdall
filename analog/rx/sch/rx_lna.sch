v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_lna_P31c_D30}
C {devices/iopin.sym} -200 -40 0 0 {name=rf_in lab=rf_in}
C {devices/iopin.sym} 1200 -80 0 0 {name=rf_out lab=rf_out}
C {devices/iopin.sym} -200 -120 0 0 {name=vr_ana2 lab=vr_ana2}
C {devices/iopin.sym} -200 -160 0 0 {name=0 lab=0}
C {devices/iopin.sym} -200 -200 0 0 {name=iref lab=iref}
C {devices/iopin.sym} -200 -240 0 0 {name=vcas lab=vcas}
C {devices/iopin.sym} -200 -280 0 0 {name=g0 lab=g0}
C {devices/iopin.sym} -200 -320 0 0 {name=g1 lab=g1}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mref
w=5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 -30 20 -30 {lab=vbias}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p1 sig_type=std_logic lab=vbias}
N -20 0 -20 0 {lab=vbias}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=vbias}
N 20 30 20 30 {lab=0}
C {devices/lab_pin.sym} 20 30 0 0 {name=p3 sig_type=std_logic lab=0}
N 20 0 20 0 {lab=0}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=0}
C {devices/res.sym} 220 0 0 0 {name=rbias
value=5k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 -30 220 -30 {lab=vbias}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p5 sig_type=std_logic lab=vbias}
N 220 30 220 30 {lab=gate}
C {devices/lab_pin.sym} 220 30 0 0 {name=p6 sig_type=std_logic lab=gate}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=ms
w=100u
l=0.13u
ng=20
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=cas}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p7 sig_type=std_logic lab=cas}
N 420 0 420 0 {lab=gate}
C {devices/lab_pin.sym} 420 0 0 1 {name=p8 sig_type=std_logic lab=gate}
N 460 30 460 30 {lab=src}
C {devices/lab_pin.sym} 460 30 0 0 {name=p9 sig_type=std_logic lab=src}
N 460 0 460 0 {lab=0}
C {devices/lab_pin.sym} 460 0 0 0 {name=p10 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=mc
w=100u
l=0.13u
ng=20
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=drain}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p11 sig_type=std_logic lab=drain}
N 640 0 640 0 {lab=vcas}
C {devices/lab_pin.sym} 640 0 0 1 {name=p12 sig_type=std_logic lab=vcas}
N 680 30 680 30 {lab=cas}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=cas}
N 680 0 680 0 {lab=0}
C {devices/lab_pin.sym} 680 0 0 0 {name=p14 sig_type=std_logic lab=0}
C {devices/ind.sym} 880 0 0 0 {name=ls
value=5.6n
m=1
footprint=1206
device=inductor
sim_device=inductor
}
N 880 -30 880 -30 {lab=src}
C {devices/lab_pin.sym} 880 -30 0 0 {name=p15 sig_type=std_logic lab=src}
N 880 30 880 30 {lab=0}
C {devices/lab_pin.sym} 880 30 0 0 {name=p16 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 0 0 0 {name=cex
value=3.3p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 -30 1100 -30 {lab=gate}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p17 sig_type=std_logic lab=gate}
N 1100 30 1100 30 {lab=src}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p18 sig_type=std_logic lab=src}
C {devices/capa.sym} 0 120 0 0 {name=cg
value=20p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 90 0 90 {lab=rf_in}
C {devices/lab_pin.sym} 0 90 0 0 {name=p19 sig_type=std_logic lab=rf_in}
N 0 150 0 150 {lab=gate}
C {devices/lab_pin.sym} 0 150 0 0 {name=p20 sig_type=std_logic lab=gate}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 120 0 0 {name=mn_pb
w=5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 90 240 90 {lab=n_pb}
C {devices/lab_pin.sym} 240 90 0 0 {name=p21 sig_type=std_logic lab=n_pb}
N 200 120 200 120 {lab=vbias}
C {devices/lab_pin.sym} 200 120 0 1 {name=p22 sig_type=std_logic lab=vbias}
N 240 150 240 150 {lab=0}
C {devices/lab_pin.sym} 240 150 0 0 {name=p23 sig_type=std_logic lab=0}
N 240 120 240 120 {lab=0}
C {devices/lab_pin.sym} 240 120 0 0 {name=p24 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 120 0 0 {name=mp_d
w=5u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 150 460 150 {lab=n_pb}
C {devices/lab_pin.sym} 460 150 0 0 {name=p25 sig_type=std_logic lab=n_pb}
N 420 120 420 120 {lab=n_pb}
C {devices/lab_pin.sym} 420 120 0 1 {name=p26 sig_type=std_logic lab=n_pb}
N 460 90 460 90 {lab=vr_ana2}
C {devices/lab_pin.sym} 460 90 0 0 {name=p27 sig_type=std_logic lab=vr_ana2}
N 460 120 460 120 {lab=vr_ana2}
C {devices/lab_pin.sym} 460 120 0 0 {name=p28 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 120 0 0 {name=mp_l
w=100u
l=0.13u
ng=20
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 150 680 150 {lab=drain}
C {devices/lab_pin.sym} 680 150 0 0 {name=p29 sig_type=std_logic lab=drain}
N 640 120 640 120 {lab=n_pb}
C {devices/lab_pin.sym} 640 120 0 1 {name=p30 sig_type=std_logic lab=n_pb}
N 680 90 680 90 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 90 0 0 {name=p31 sig_type=std_logic lab=vr_ana2}
N 680 120 680 120 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 120 0 0 {name=p32 sig_type=std_logic lab=vr_ana2}
C {devices/res.sym} 880 120 0 0 {name=rpar
value=2.2k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 90 880 90 {lab=vr_ana2}
C {devices/lab_pin.sym} 880 90 0 0 {name=p33 sig_type=std_logic lab=vr_ana2}
N 880 150 880 150 {lab=drain}
C {devices/lab_pin.sym} 880 150 0 0 {name=p34 sig_type=std_logic lab=drain}
C {devices/capa.sym} 1100 120 0 0 {name=cout
value=20p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 90 1100 90 {lab=drain}
C {devices/lab_pin.sym} 1100 90 0 0 {name=p35 sig_type=std_logic lab=drain}
N 1100 150 1100 150 {lab=buf_g}
C {devices/lab_pin.sym} 1100 150 0 0 {name=p36 sig_type=std_logic lab=buf_g}
C {devices/res.sym} 0 240 0 0 {name=rbu
value=100k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 210 0 210 {lab=vr_ana2}
C {devices/lab_pin.sym} 0 210 0 0 {name=p37 sig_type=std_logic lab=vr_ana2}
N 0 270 0 270 {lab=buf_g}
C {devices/lab_pin.sym} 0 270 0 0 {name=p38 sig_type=std_logic lab=buf_g}
C {devices/res.sym} 220 240 0 0 {name=rbd
value=150k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 210 220 210 {lab=buf_g}
C {devices/lab_pin.sym} 220 210 0 0 {name=p39 sig_type=std_logic lab=buf_g}
N 220 270 220 270 {lab=0}
C {devices/lab_pin.sym} 220 270 0 0 {name=p40 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=mbuf
w=40u
l=0.13u
ng=4
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=vr_ana2}
C {devices/lab_pin.sym} 460 210 0 0 {name=p41 sig_type=std_logic lab=vr_ana2}
N 420 240 420 240 {lab=buf_g}
C {devices/lab_pin.sym} 420 240 0 1 {name=p42 sig_type=std_logic lab=buf_g}
N 460 270 460 270 {lab=att_in}
C {devices/lab_pin.sym} 460 270 0 0 {name=p43 sig_type=std_logic lab=att_in}
N 460 240 460 240 {lab=0}
C {devices/lab_pin.sym} 460 240 0 0 {name=p44 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 240 0 0 {name=mbuf_i
w=18u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 210 680 210 {lab=att_in}
C {devices/lab_pin.sym} 680 210 0 0 {name=p45 sig_type=std_logic lab=att_in}
N 640 240 640 240 {lab=vbias}
C {devices/lab_pin.sym} 640 240 0 1 {name=p46 sig_type=std_logic lab=vbias}
N 680 270 680 270 {lab=0}
C {devices/lab_pin.sym} 680 270 0 0 {name=p47 sig_type=std_logic lab=0}
N 680 240 680 240 {lab=0}
C {devices/lab_pin.sym} 680 240 0 0 {name=p48 sig_type=std_logic lab=0}
C {devices/res.sym} 880 240 0 0 {name=rs6
value=40
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 210 880 210 {lab=att_in}
C {devices/lab_pin.sym} 880 210 0 0 {name=p49 sig_type=std_logic lab=att_in}
N 880 270 880 270 {lab=n6}
C {devices/lab_pin.sym} 880 270 0 0 {name=p50 sig_type=std_logic lab=n6}
C {devices/res.sym} 1100 240 0 0 {name=rs12
value=120
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 210 1100 210 {lab=att_in}
C {devices/lab_pin.sym} 1100 210 0 0 {name=p51 sig_type=std_logic lab=att_in}
N 1100 270 1100 270 {lab=n12}
C {devices/lab_pin.sym} 1100 270 0 0 {name=p52 sig_type=std_logic lab=n12}
C {devices/res.sym} 0 360 0 0 {name=rs24
value=680
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 330 0 330 {lab=att_in}
C {devices/lab_pin.sym} 0 330 0 0 {name=p53 sig_type=std_logic lab=att_in}
N 0 390 0 390 {lab=n24}
C {devices/lab_pin.sym} 0 390 0 0 {name=p54 sig_type=std_logic lab=n24}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 360 0 0 {name=inv0p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 390 240 390 {lab=g0b}
C {devices/lab_pin.sym} 240 390 0 0 {name=p55 sig_type=std_logic lab=g0b}
N 200 360 200 360 {lab=g0}
C {devices/lab_pin.sym} 200 360 0 1 {name=p56 sig_type=std_logic lab=g0}
N 240 330 240 330 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 330 0 0 {name=p57 sig_type=std_logic lab=vr_ana2}
N 240 360 240 360 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 360 0 0 {name=p58 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 360 0 0 {name=inv0n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 330 460 330 {lab=g0b}
C {devices/lab_pin.sym} 460 330 0 0 {name=p59 sig_type=std_logic lab=g0b}
N 420 360 420 360 {lab=g0}
C {devices/lab_pin.sym} 420 360 0 1 {name=p60 sig_type=std_logic lab=g0}
N 460 390 460 390 {lab=0}
C {devices/lab_pin.sym} 460 390 0 0 {name=p61 sig_type=std_logic lab=0}
N 460 360 460 360 {lab=0}
C {devices/lab_pin.sym} 460 360 0 0 {name=p62 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=inv1p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=g1b}
C {devices/lab_pin.sym} 680 390 0 0 {name=p63 sig_type=std_logic lab=g1b}
N 640 360 640 360 {lab=g1}
C {devices/lab_pin.sym} 640 360 0 1 {name=p64 sig_type=std_logic lab=g1}
N 680 330 680 330 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 330 0 0 {name=p65 sig_type=std_logic lab=vr_ana2}
N 680 360 680 360 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 360 0 0 {name=p66 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=inv1n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=g1b}
C {devices/lab_pin.sym} 900 330 0 0 {name=p67 sig_type=std_logic lab=g1b}
N 860 360 860 360 {lab=g1}
C {devices/lab_pin.sym} 860 360 0 1 {name=p68 sig_type=std_logic lab=g1}
N 900 390 900 390 {lab=0}
C {devices/lab_pin.sym} 900 390 0 0 {name=p69 sig_type=std_logic lab=0}
N 900 360 900 360 {lab=0}
C {devices/lab_pin.sym} 900 360 0 0 {name=p70 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 360 0 0 {name=p00a
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 330 1120 330 {lab=mid00}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p71 sig_type=std_logic lab=mid00}
N 1080 360 1080 360 {lab=g0b}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p72 sig_type=std_logic lab=g0b}
N 1120 390 1120 390 {lab=att_in}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p73 sig_type=std_logic lab=att_in}
N 1120 360 1120 360 {lab=0}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p74 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 480 0 0 {name=p00b
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 450 20 450 {lab=rf_out}
C {devices/lab_pin.sym} 20 450 0 0 {name=p75 sig_type=std_logic lab=rf_out}
N -20 480 -20 480 {lab=g1b}
C {devices/lab_pin.sym} -20 480 0 1 {name=p76 sig_type=std_logic lab=g1b}
N 20 510 20 510 {lab=mid00}
C {devices/lab_pin.sym} 20 510 0 0 {name=p77 sig_type=std_logic lab=mid00}
N 20 480 20 480 {lab=0}
C {devices/lab_pin.sym} 20 480 0 0 {name=p78 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 480 0 0 {name=p01a
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 450 240 450 {lab=mid01}
C {devices/lab_pin.sym} 240 450 0 0 {name=p79 sig_type=std_logic lab=mid01}
N 200 480 200 480 {lab=g0}
C {devices/lab_pin.sym} 200 480 0 1 {name=p80 sig_type=std_logic lab=g0}
N 240 510 240 510 {lab=n6}
C {devices/lab_pin.sym} 240 510 0 0 {name=p81 sig_type=std_logic lab=n6}
N 240 480 240 480 {lab=0}
C {devices/lab_pin.sym} 240 480 0 0 {name=p82 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 480 0 0 {name=p01b
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 450 460 450 {lab=rf_out}
C {devices/lab_pin.sym} 460 450 0 0 {name=p83 sig_type=std_logic lab=rf_out}
N 420 480 420 480 {lab=g1b}
C {devices/lab_pin.sym} 420 480 0 1 {name=p84 sig_type=std_logic lab=g1b}
N 460 510 460 510 {lab=mid01}
C {devices/lab_pin.sym} 460 510 0 0 {name=p85 sig_type=std_logic lab=mid01}
N 460 480 460 480 {lab=0}
C {devices/lab_pin.sym} 460 480 0 0 {name=p86 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 480 0 0 {name=p10a
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 450 680 450 {lab=mid10}
C {devices/lab_pin.sym} 680 450 0 0 {name=p87 sig_type=std_logic lab=mid10}
N 640 480 640 480 {lab=g0b}
C {devices/lab_pin.sym} 640 480 0 1 {name=p88 sig_type=std_logic lab=g0b}
N 680 510 680 510 {lab=n12}
C {devices/lab_pin.sym} 680 510 0 0 {name=p89 sig_type=std_logic lab=n12}
N 680 480 680 480 {lab=0}
C {devices/lab_pin.sym} 680 480 0 0 {name=p90 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 480 0 0 {name=p10b
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 450 900 450 {lab=rf_out}
C {devices/lab_pin.sym} 900 450 0 0 {name=p91 sig_type=std_logic lab=rf_out}
N 860 480 860 480 {lab=g1}
C {devices/lab_pin.sym} 860 480 0 1 {name=p92 sig_type=std_logic lab=g1}
N 900 510 900 510 {lab=mid10}
C {devices/lab_pin.sym} 900 510 0 0 {name=p93 sig_type=std_logic lab=mid10}
N 900 480 900 480 {lab=0}
C {devices/lab_pin.sym} 900 480 0 0 {name=p94 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 480 0 0 {name=p11a
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 450 1120 450 {lab=mid11}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p95 sig_type=std_logic lab=mid11}
N 1080 480 1080 480 {lab=g0}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p96 sig_type=std_logic lab=g0}
N 1120 510 1120 510 {lab=n24}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p97 sig_type=std_logic lab=n24}
N 1120 480 1120 480 {lab=0}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p98 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 600 0 0 {name=p11b
w=80u
l=0.13u
ng=16
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 570 20 570 {lab=rf_out}
C {devices/lab_pin.sym} 20 570 0 0 {name=p99 sig_type=std_logic lab=rf_out}
N -20 600 -20 600 {lab=g1}
C {devices/lab_pin.sym} -20 600 0 1 {name=p100 sig_type=std_logic lab=g1}
N 20 630 20 630 {lab=mid11}
C {devices/lab_pin.sym} 20 630 0 0 {name=p101 sig_type=std_logic lab=mid11}
N 20 600 20 600 {lab=0}
C {devices/lab_pin.sym} 20 600 0 0 {name=p102 sig_type=std_logic lab=0}
C {devices/res.sym} 220 600 0 0 {name=rout_dc
value=10k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 570 220 570 {lab=rf_out}
C {devices/lab_pin.sym} 220 570 0 0 {name=p103 sig_type=std_logic lab=rf_out}
N 220 630 220 630 {lab=0}
C {devices/lab_pin.sym} 220 630 0 0 {name=p104 sig_type=std_logic lab=0}
C {devices/res.sym} 440 600 0 0 {name=r_iref_tie
value=1
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 570 440 570 {lab=iref}
C {devices/lab_pin.sym} 440 570 0 0 {name=p105 sig_type=std_logic lab=iref}
N 440 630 440 630 {lab=vbias}
C {devices/lab_pin.sym} 440 630 0 0 {name=p106 sig_type=std_logic lab=vbias}
