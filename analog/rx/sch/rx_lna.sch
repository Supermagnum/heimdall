v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_lna_P39j_DCservo_noPeak}
C {devices/iopin.sym} -200 -40 0 0 {name=rf_in lab=rf_in}
C {devices/iopin.sym} 1200 -80 0 0 {name=rf_out lab=rf_out}
C {devices/iopin.sym} -200 -120 0 0 {name=vr_ana2 lab=vr_ana2}
C {devices/iopin.sym} -200 -160 0 0 {name=0 lab=0}
C {devices/iopin.sym} -200 -200 0 0 {name=iref lab=iref}
C {devices/iopin.sym} -200 -240 0 0 {name=vcas lab=vcas}
C {devices/iopin.sym} -200 -280 0 0 {name=g0 lab=g0}
C {devices/iopin.sym} -200 -320 0 0 {name=g1 lab=g1}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=mref
w=7.5u
l=0.13u
ng=1
m=1
ad=2.55p
as=2.55p
pd=15.7u
ps=15.7u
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
w=150u
l=0.13u
ng=30
m=1
ad=29.70p
as=29.70p
pd=169.9u
ps=169.9u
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
w=150u
l=0.13u
ng=30
m=1
ad=29.70p
as=29.70p
pd=169.9u
ps=169.9u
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
value=8.2n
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
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=mload
w=1100u
l=0.5u
ng=110
m=1
ad=212p
as=212p
pd=1162.4u
ps=1162.4u
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=drain}
C {devices/lab_pin.sym} 240 150 0 0 {name=p21 sig_type=std_logic lab=drain}
N 200 120 200 120 {lab=vgld}
C {devices/lab_pin.sym} 200 120 0 1 {name=p22 sig_type=std_logic lab=vgld}
N 240 90 240 90 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 90 0 0 {name=p23 sig_type=std_logic lab=vr_ana2}
N 240 120 240 120 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 120 0 0 {name=p24 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 120 0 0 {name=mrep
w=112u
l=0.5u
ng=11
m=1
ad=22.48p
as=22.48p
pd=125.6u
ps=125.6u
model=sg13_lv_pmos
spiceprefix=X
}
N 460 150 460 150 {lab=vrep}
C {devices/lab_pin.sym} 460 150 0 0 {name=p25 sig_type=std_logic lab=vrep}
N 420 120 420 120 {lab=vrep}
C {devices/lab_pin.sym} 420 120 0 1 {name=p26 sig_type=std_logic lab=vrep}
N 460 90 460 90 {lab=vr_ana2}
C {devices/lab_pin.sym} 460 90 0 0 {name=p27 sig_type=std_logic lab=vr_ana2}
N 460 120 460 120 {lab=vr_ana2}
C {devices/lab_pin.sym} 460 120 0 0 {name=p28 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=ms_r
w=14.5u
l=0.13u
ng=2
m=1
ad=3.84p
as=3.84p
pd=22.8u
ps=22.8u
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=cas_r}
C {devices/lab_pin.sym} 680 90 0 0 {name=p29 sig_type=std_logic lab=cas_r}
N 640 120 640 120 {lab=gate}
C {devices/lab_pin.sym} 640 120 0 1 {name=p30 sig_type=std_logic lab=gate}
N 680 150 680 150 {lab=0}
C {devices/lab_pin.sym} 680 150 0 0 {name=p31 sig_type=std_logic lab=0}
N 680 120 680 120 {lab=0}
C {devices/lab_pin.sym} 680 120 0 0 {name=p32 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 120 0 0 {name=mc_r
w=14.5u
l=0.13u
ng=2
m=1
ad=3.84p
as=3.84p
pd=22.8u
ps=22.8u
model=sg13_lv_nmos
spiceprefix=X
}
N 900 90 900 90 {lab=vrep}
C {devices/lab_pin.sym} 900 90 0 0 {name=p33 sig_type=std_logic lab=vrep}
N 860 120 860 120 {lab=vcas}
C {devices/lab_pin.sym} 860 120 0 1 {name=p34 sig_type=std_logic lab=vcas}
N 900 150 900 150 {lab=cas_r}
C {devices/lab_pin.sym} 900 150 0 0 {name=p35 sig_type=std_logic lab=cas_r}
N 900 120 900 120 {lab=0}
C {devices/lab_pin.sym} 900 120 0 0 {name=p36 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 120 0 0 {name=cvrep
value=20p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 90 1100 90 {lab=vrep}
C {devices/lab_pin.sym} 1100 90 0 0 {name=p37 sig_type=std_logic lab=vrep}
N 1100 150 1100 150 {lab=0}
C {devices/lab_pin.sym} 1100 150 0 0 {name=p38 sig_type=std_logic lab=0}
C {devices/res.sym} 0 240 0 0 {name=rsns
value=2Meg
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 210 0 210 {lab=drain}
C {devices/lab_pin.sym} 0 210 0 0 {name=p39 sig_type=std_logic lab=drain}
N 0 270 0 270 {lab=vsns}
C {devices/lab_pin.sym} 0 270 0 0 {name=p40 sig_type=std_logic lab=vsns}
C {devices/capa.sym} 220 240 0 0 {name=csns
value=10p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 210 220 210 {lab=vsns}
C {devices/lab_pin.sym} 220 210 0 0 {name=p41 sig_type=std_logic lab=vsns}
N 220 270 220 270 {lab=0}
C {devices/lab_pin.sym} 220 270 0 0 {name=p42 sig_type=std_logic lab=0}
C {devices/res.sym} 440 240 0 0 {name=rref1
value=175k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 210 440 210 {lab=vr_ana2}
C {devices/lab_pin.sym} 440 210 0 0 {name=p43 sig_type=std_logic lab=vr_ana2}
N 440 270 440 270 {lab=vref}
C {devices/lab_pin.sym} 440 270 0 0 {name=p44 sig_type=std_logic lab=vref}
C {devices/res.sym} 660 240 0 0 {name=rref2
value=425k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 210 660 210 {lab=vref}
C {devices/lab_pin.sym} 660 210 0 0 {name=p45 sig_type=std_logic lab=vref}
N 660 270 660 270 {lab=0}
C {devices/lab_pin.sym} 660 270 0 0 {name=p46 sig_type=std_logic lab=0}
C {devices/capa.sym} 880 240 0 0 {name=cgate
value=20p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 880 210 880 210 {lab=vgld}
C {devices/lab_pin.sym} 880 210 0 0 {name=p47 sig_type=std_logic lab=vgld}
N 880 270 880 270 {lab=0}
C {devices/lab_pin.sym} 880 270 0 0 {name=p48 sig_type=std_logic lab=0}
C {devices/res.sym} 1100 240 0 0 {name=rtrim
value=100k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 210 1100 210 {lab=vrep}
C {devices/lab_pin.sym} 1100 210 0 0 {name=p49 sig_type=std_logic lab=vrep}
N 1100 270 1100 270 {lab=vgld}
C {devices/lab_pin.sym} 1100 270 0 0 {name=p50 sig_type=std_logic lab=vgld}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 360 0 0 {name=mt_srv
w=0.5u
l=4u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 330 20 330 {lab=tail_s}
C {devices/lab_pin.sym} 20 330 0 0 {name=p51 sig_type=std_logic lab=tail_s}
N -20 360 -20 360 {lab=vbias}
C {devices/lab_pin.sym} -20 360 0 1 {name=p52 sig_type=std_logic lab=vbias}
N 20 390 20 390 {lab=0}
C {devices/lab_pin.sym} 20 390 0 0 {name=p53 sig_type=std_logic lab=0}
N 20 360 20 360 {lab=0}
C {devices/lab_pin.sym} 20 360 0 0 {name=p54 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 360 0 0 {name=mn_sns
w=4u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 330 240 330 {lab=n_sns}
C {devices/lab_pin.sym} 240 330 0 0 {name=p55 sig_type=std_logic lab=n_sns}
N 200 360 200 360 {lab=vref}
C {devices/lab_pin.sym} 200 360 0 1 {name=p56 sig_type=std_logic lab=vref}
N 240 390 240 390 {lab=tail_s}
C {devices/lab_pin.sym} 240 390 0 0 {name=p57 sig_type=std_logic lab=tail_s}
N 240 360 240 360 {lab=0}
C {devices/lab_pin.sym} 240 360 0 0 {name=p58 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 360 0 0 {name=mn_ref
w=4u
l=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 330 460 330 {lab=n_ref}
C {devices/lab_pin.sym} 460 330 0 0 {name=p59 sig_type=std_logic lab=n_ref}
N 420 360 420 360 {lab=vsns}
C {devices/lab_pin.sym} 420 360 0 1 {name=p60 sig_type=std_logic lab=vsns}
N 460 390 460 390 {lab=tail_s}
C {devices/lab_pin.sym} 460 390 0 0 {name=p61 sig_type=std_logic lab=tail_s}
N 460 360 460 360 {lab=0}
C {devices/lab_pin.sym} 460 360 0 0 {name=p62 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=mp_sns
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=n_sns}
C {devices/lab_pin.sym} 680 390 0 0 {name=p63 sig_type=std_logic lab=n_sns}
N 640 360 640 360 {lab=n_ref}
C {devices/lab_pin.sym} 640 360 0 1 {name=p64 sig_type=std_logic lab=n_ref}
N 680 330 680 330 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 330 0 0 {name=p65 sig_type=std_logic lab=vr_ana2}
N 680 360 680 360 {lab=vr_ana2}
C {devices/lab_pin.sym} 680 360 0 0 {name=p66 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 360 0 0 {name=mp_ref
w=4u
l=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 390 900 390 {lab=n_ref}
C {devices/lab_pin.sym} 900 390 0 0 {name=p67 sig_type=std_logic lab=n_ref}
N 860 360 860 360 {lab=n_ref}
C {devices/lab_pin.sym} 860 360 0 1 {name=p68 sig_type=std_logic lab=n_ref}
N 900 330 900 330 {lab=vr_ana2}
C {devices/lab_pin.sym} 900 330 0 0 {name=p69 sig_type=std_logic lab=vr_ana2}
N 900 360 900 360 {lab=vr_ana2}
C {devices/lab_pin.sym} 900 360 0 0 {name=p70 sig_type=std_logic lab=vr_ana2}
C {devices/res.sym} 1100 360 0 0 {name=rgdrv
value=20k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 330 1100 330 {lab=n_sns}
C {devices/lab_pin.sym} 1100 330 0 0 {name=p71 sig_type=std_logic lab=n_sns}
N 1100 390 1100 390 {lab=vgld}
C {devices/lab_pin.sym} 1100 390 0 0 {name=p72 sig_type=std_logic lab=vgld}
C {devices/capa.sym} 0 480 0 0 {name=cout
value=20p
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 450 0 450 {lab=drain}
C {devices/lab_pin.sym} 0 450 0 0 {name=p73 sig_type=std_logic lab=drain}
N 0 510 0 510 {lab=att_in}
C {devices/lab_pin.sym} 0 510 0 0 {name=p74 sig_type=std_logic lab=att_in}
C {devices/res.sym} 220 480 0 0 {name=rbleed
value=20k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 450 220 450 {lab=att_in}
C {devices/lab_pin.sym} 220 450 0 0 {name=p75 sig_type=std_logic lab=att_in}
N 220 510 220 510 {lab=0}
C {devices/lab_pin.sym} 220 510 0 0 {name=p76 sig_type=std_logic lab=0}
C {devices/res.sym} 440 480 0 0 {name=rs6
value=820
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 450 440 450 {lab=att_in}
C {devices/lab_pin.sym} 440 450 0 0 {name=p77 sig_type=std_logic lab=att_in}
N 440 510 440 510 {lab=n6}
C {devices/lab_pin.sym} 440 510 0 0 {name=p78 sig_type=std_logic lab=n6}
C {devices/res.sym} 660 480 0 0 {name=rs12
value=2700
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 450 660 450 {lab=att_in}
C {devices/lab_pin.sym} 660 450 0 0 {name=p79 sig_type=std_logic lab=att_in}
N 660 510 660 510 {lab=n12}
C {devices/lab_pin.sym} 660 510 0 0 {name=p80 sig_type=std_logic lab=n12}
C {devices/res.sym} 880 480 0 0 {name=rs24
value=12000
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 450 880 450 {lab=att_in}
C {devices/lab_pin.sym} 880 450 0 0 {name=p81 sig_type=std_logic lab=att_in}
N 880 510 880 510 {lab=n24}
C {devices/lab_pin.sym} 880 510 0 0 {name=p82 sig_type=std_logic lab=n24}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 480 0 0 {name=inv0p
w=1u
l=0.13u
ng=1
m=1
ad=0.34p
as=0.34p
pd=2.7u
ps=2.7u
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 510 1120 510 {lab=g0b}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p83 sig_type=std_logic lab=g0b}
N 1080 480 1080 480 {lab=g0}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p84 sig_type=std_logic lab=g0}
N 1120 450 1120 450 {lab=vr_ana2}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p85 sig_type=std_logic lab=vr_ana2}
N 1120 480 1120 480 {lab=vr_ana2}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p86 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 600 0 0 {name=inv0n
w=0.5u
l=0.13u
ng=1
m=1
ad=0.17p
as=0.17p
pd=1.7u
ps=1.7u
model=sg13_lv_nmos
spiceprefix=X
}
N 20 570 20 570 {lab=g0b}
C {devices/lab_pin.sym} 20 570 0 0 {name=p87 sig_type=std_logic lab=g0b}
N -20 600 -20 600 {lab=g0}
C {devices/lab_pin.sym} -20 600 0 1 {name=p88 sig_type=std_logic lab=g0}
N 20 630 20 630 {lab=0}
C {devices/lab_pin.sym} 20 630 0 0 {name=p89 sig_type=std_logic lab=0}
N 20 600 20 600 {lab=0}
C {devices/lab_pin.sym} 20 600 0 0 {name=p90 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 600 0 0 {name=inv1p
w=1u
l=0.13u
ng=1
m=1
ad=0.34p
as=0.34p
pd=2.7u
ps=2.7u
model=sg13_lv_pmos
spiceprefix=X
}
N 240 630 240 630 {lab=g1b}
C {devices/lab_pin.sym} 240 630 0 0 {name=p91 sig_type=std_logic lab=g1b}
N 200 600 200 600 {lab=g1}
C {devices/lab_pin.sym} 200 600 0 1 {name=p92 sig_type=std_logic lab=g1}
N 240 570 240 570 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 570 0 0 {name=p93 sig_type=std_logic lab=vr_ana2}
N 240 600 240 600 {lab=vr_ana2}
C {devices/lab_pin.sym} 240 600 0 0 {name=p94 sig_type=std_logic lab=vr_ana2}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 600 0 0 {name=inv1n
w=0.5u
l=0.13u
ng=1
m=1
ad=0.17p
as=0.17p
pd=1.7u
ps=1.7u
model=sg13_lv_nmos
spiceprefix=X
}
N 460 570 460 570 {lab=g1b}
C {devices/lab_pin.sym} 460 570 0 0 {name=p95 sig_type=std_logic lab=g1b}
N 420 600 420 600 {lab=g1}
C {devices/lab_pin.sym} 420 600 0 1 {name=p96 sig_type=std_logic lab=g1}
N 460 630 460 630 {lab=0}
C {devices/lab_pin.sym} 460 630 0 0 {name=p97 sig_type=std_logic lab=0}
N 460 600 460 600 {lab=0}
C {devices/lab_pin.sym} 460 600 0 0 {name=p98 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 600 0 0 {name=p00a
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 680 570 680 570 {lab=mid00}
C {devices/lab_pin.sym} 680 570 0 0 {name=p99 sig_type=std_logic lab=mid00}
N 640 600 640 600 {lab=g0b}
C {devices/lab_pin.sym} 640 600 0 1 {name=p100 sig_type=std_logic lab=g0b}
N 680 630 680 630 {lab=att_in}
C {devices/lab_pin.sym} 680 630 0 0 {name=p101 sig_type=std_logic lab=att_in}
N 680 600 680 600 {lab=0}
C {devices/lab_pin.sym} 680 600 0 0 {name=p102 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 600 0 0 {name=p00b
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 900 570 900 570 {lab=rf_out}
C {devices/lab_pin.sym} 900 570 0 0 {name=p103 sig_type=std_logic lab=rf_out}
N 860 600 860 600 {lab=g1b}
C {devices/lab_pin.sym} 860 600 0 1 {name=p104 sig_type=std_logic lab=g1b}
N 900 630 900 630 {lab=mid00}
C {devices/lab_pin.sym} 900 630 0 0 {name=p105 sig_type=std_logic lab=mid00}
N 900 600 900 600 {lab=0}
C {devices/lab_pin.sym} 900 600 0 0 {name=p106 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 600 0 0 {name=p01a
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 570 1120 570 {lab=mid01}
C {devices/lab_pin.sym} 1120 570 0 0 {name=p107 sig_type=std_logic lab=mid01}
N 1080 600 1080 600 {lab=g0}
C {devices/lab_pin.sym} 1080 600 0 1 {name=p108 sig_type=std_logic lab=g0}
N 1120 630 1120 630 {lab=n6}
C {devices/lab_pin.sym} 1120 630 0 0 {name=p109 sig_type=std_logic lab=n6}
N 1120 600 1120 600 {lab=0}
C {devices/lab_pin.sym} 1120 600 0 0 {name=p110 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 720 0 0 {name=p01b
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 20 690 20 690 {lab=rf_out}
C {devices/lab_pin.sym} 20 690 0 0 {name=p111 sig_type=std_logic lab=rf_out}
N -20 720 -20 720 {lab=g1b}
C {devices/lab_pin.sym} -20 720 0 1 {name=p112 sig_type=std_logic lab=g1b}
N 20 750 20 750 {lab=mid01}
C {devices/lab_pin.sym} 20 750 0 0 {name=p113 sig_type=std_logic lab=mid01}
N 20 720 20 720 {lab=0}
C {devices/lab_pin.sym} 20 720 0 0 {name=p114 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 720 0 0 {name=p10a
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 240 690 240 690 {lab=mid10}
C {devices/lab_pin.sym} 240 690 0 0 {name=p115 sig_type=std_logic lab=mid10}
N 200 720 200 720 {lab=g0b}
C {devices/lab_pin.sym} 200 720 0 1 {name=p116 sig_type=std_logic lab=g0b}
N 240 750 240 750 {lab=n12}
C {devices/lab_pin.sym} 240 750 0 0 {name=p117 sig_type=std_logic lab=n12}
N 240 720 240 720 {lab=0}
C {devices/lab_pin.sym} 240 720 0 0 {name=p118 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 720 0 0 {name=p10b
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 460 690 460 690 {lab=rf_out}
C {devices/lab_pin.sym} 460 690 0 0 {name=p119 sig_type=std_logic lab=rf_out}
N 420 720 420 720 {lab=g1}
C {devices/lab_pin.sym} 420 720 0 1 {name=p120 sig_type=std_logic lab=g1}
N 460 750 460 750 {lab=mid10}
C {devices/lab_pin.sym} 460 750 0 0 {name=p121 sig_type=std_logic lab=mid10}
N 460 720 460 720 {lab=0}
C {devices/lab_pin.sym} 460 720 0 0 {name=p122 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 720 0 0 {name=p11a
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 680 690 680 690 {lab=mid11}
C {devices/lab_pin.sym} 680 690 0 0 {name=p123 sig_type=std_logic lab=mid11}
N 640 720 640 720 {lab=g0}
C {devices/lab_pin.sym} 640 720 0 1 {name=p124 sig_type=std_logic lab=g0}
N 680 750 680 750 {lab=n24}
C {devices/lab_pin.sym} 680 750 0 0 {name=p125 sig_type=std_logic lab=n24}
N 680 720 680 720 {lab=0}
C {devices/lab_pin.sym} 680 720 0 0 {name=p126 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 720 0 0 {name=p11b
w=80u
l=0.13u
ng=16
m=1
ad=15.84p
as=15.84p
pd=90.6u
ps=90.6u
model=sg13_lv_nmos
spiceprefix=X
}
N 900 690 900 690 {lab=rf_out}
C {devices/lab_pin.sym} 900 690 0 0 {name=p127 sig_type=std_logic lab=rf_out}
N 860 720 860 720 {lab=g1}
C {devices/lab_pin.sym} 860 720 0 1 {name=p128 sig_type=std_logic lab=g1}
N 900 750 900 750 {lab=mid11}
C {devices/lab_pin.sym} 900 750 0 0 {name=p129 sig_type=std_logic lab=mid11}
N 900 720 900 720 {lab=0}
C {devices/lab_pin.sym} 900 720 0 0 {name=p130 sig_type=std_logic lab=0}
C {devices/res.sym} 1100 720 0 0 {name=rout_dc
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 690 1100 690 {lab=rf_out}
C {devices/lab_pin.sym} 1100 690 0 0 {name=p131 sig_type=std_logic lab=rf_out}
N 1100 750 1100 750 {lab=0}
C {devices/lab_pin.sym} 1100 750 0 0 {name=p132 sig_type=std_logic lab=0}
C {devices/res.sym} 0 840 0 0 {name=r_iref_tie
value=1
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 810 0 810 {lab=iref}
C {devices/lab_pin.sym} 0 810 0 0 {name=p133 sig_type=std_logic lab=iref}
N 0 870 0 870 {lab=vbias}
C {devices/lab_pin.sym} 0 870 0 0 {name=p134 sig_type=std_logic lab=vbias}
