v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_mixer_vhf_P32c_Bp_50_VGTIA}
C {devices/iopin.sym} -200 -40 0 0 {name=rf lab=rf}
C {devices/iopin.sym} 1200 -80 0 0 {name=if_i lab=if_i}
C {devices/iopin.sym} 1200 -120 0 0 {name=if_ib lab=if_ib}
C {devices/iopin.sym} 1200 -160 0 0 {name=if_q lab=if_q}
C {devices/iopin.sym} 1200 -200 0 0 {name=if_qb lab=if_qb}
C {devices/iopin.sym} -200 -240 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -280 0 0 {name=vss lab=vss}
C {devices/iopin.sym} -200 -320 0 0 {name=lo0 lab=lo0}
C {devices/iopin.sym} -200 -360 0 0 {name=lo1 lab=lo1}
C {devices/iopin.sym} -200 -400 0 0 {name=lo2 lab=lo2}
C {devices/iopin.sym} -200 -440 0 0 {name=lo3 lab=lo3}
C {devices/iopin.sym} -200 -480 0 0 {name=lo4 lab=lo4}
C {devices/iopin.sym} -200 -520 0 0 {name=lo5 lab=lo5}
C {devices/iopin.sym} -200 -560 0 0 {name=lo6 lab=lo6}
C {devices/iopin.sym} -200 -600 0 0 {name=lo7 lab=lo7}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=na0p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=nnd0}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=nnd0}
N -20 0 -20 0 {lab=lo0}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=lo0}
N 20 -30 20 -30 {lab=vdd}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=vdd}
N 20 0 20 0 {lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 0 0 0 {name=nb0p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 30 240 30 {lab=nnd0}
C {devices/lab_pin.sym} 240 30 0 0 {name=p5 sig_type=std_logic lab=nnd0}
N 200 0 200 0 {lab=lo5}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=lo5}
N 240 -30 240 -30 {lab=vdd}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p7 sig_type=std_logic lab=vdd}
N 240 0 240 0 {lab=vdd}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=na0n
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=nnd0}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=nnd0}
N 420 0 420 0 {lab=lo0}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=lo0}
N 460 30 460 30 {lab=nmid0}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=nmid0}
N 460 0 460 0 {lab=vss}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=nb0n
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=nmid0}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p13 sig_type=std_logic lab=nmid0}
N 640 0 640 0 {lab=lo5}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=lo5}
N 680 30 680 30 {lab=vss}
C {devices/lab_pin.sym} 680 30 0 0 {name=p15 sig_type=std_logic lab=vss}
N 680 0 680 0 {lab=vss}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 880 0 0 0 {name=pi0p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 900 30 900 30 {lab=pls0}
C {devices/lab_pin.sym} 900 30 0 0 {name=p17 sig_type=std_logic lab=pls0}
N 860 0 860 0 {lab=nnd0}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=nnd0}
N 900 -30 900 -30 {lab=vdd}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p19 sig_type=std_logic lab=vdd}
N 900 0 900 0 {lab=vdd}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 0 0 0 {name=pi0n
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 -30 1120 -30 {lab=pls0}
C {devices/lab_pin.sym} 1120 -30 0 0 {name=p21 sig_type=std_logic lab=pls0}
N 1080 0 1080 0 {lab=nnd0}
C {devices/lab_pin.sym} 1080 0 0 1 {name=p22 sig_type=std_logic lab=nnd0}
N 1120 30 1120 30 {lab=vss}
C {devices/lab_pin.sym} 1120 30 0 0 {name=p23 sig_type=std_logic lab=vss}
N 1120 0 1120 0 {lab=vss}
C {devices/lab_pin.sym} 1120 0 0 0 {name=p24 sig_type=std_logic lab=vss}
C {devices/res.sym} 0 120 0 0 {name=riso_i
value=100
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 90 0 90 {lab=rf}
C {devices/lab_pin.sym} 0 90 0 0 {name=p25 sig_type=std_logic lab=rf}
N 0 150 0 150 {lab=rf_i}
C {devices/lab_pin.sym} 0 150 0 0 {name=p26 sig_type=std_logic lab=rf_i}
C {devices/res.sym} 220 120 0 0 {name=riso_q
value=100
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 90 220 90 {lab=rf}
C {devices/lab_pin.sym} 220 90 0 0 {name=p27 sig_type=std_logic lab=rf}
N 220 150 220 150 {lab=rf_q}
C {devices/lab_pin.sym} 220 150 0 0 {name=p28 sig_type=std_logic lab=rf_q}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=swi0
w=40u
l=0.13u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=rf_i}
C {devices/lab_pin.sym} 460 90 0 0 {name=p29 sig_type=std_logic lab=rf_i}
N 420 120 420 120 {lab=loc0}
C {devices/lab_pin.sym} 420 120 0 1 {name=p30 sig_type=std_logic lab=loc0}
N 460 150 460 150 {lab=bbi0}
C {devices/lab_pin.sym} 460 150 0 0 {name=p31 sig_type=std_logic lab=bbi0}
N 460 120 460 120 {lab=vss}
C {devices/lab_pin.sym} 460 120 0 0 {name=p32 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=swq1
w=40u
l=0.13u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=rf_q}
C {devices/lab_pin.sym} 680 90 0 0 {name=p33 sig_type=std_logic lab=rf_q}
N 640 120 640 120 {lab=loc1}
C {devices/lab_pin.sym} 640 120 0 1 {name=p34 sig_type=std_logic lab=loc1}
N 680 150 680 150 {lab=bbq1}
C {devices/lab_pin.sym} 680 150 0 0 {name=p35 sig_type=std_logic lab=bbq1}
N 680 120 680 120 {lab=vss}
C {devices/lab_pin.sym} 680 120 0 0 {name=p36 sig_type=std_logic lab=vss}
C {devices/res.sym} 880 120 0 0 {name=ri0
value=200
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 90 880 90 {lab=bbi0}
C {devices/lab_pin.sym} 880 90 0 0 {name=p37 sig_type=std_logic lab=bbi0}
N 880 150 880 150 {lab=vg_i}
C {devices/lab_pin.sym} 880 150 0 0 {name=p38 sig_type=std_logic lab=vg_i}
C {devices/res.sym} 1100 120 0 0 {name=ri1
value=141
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 90 1100 90 {lab=bbi1}
C {devices/lab_pin.sym} 1100 90 0 0 {name=p39 sig_type=std_logic lab=bbi1}
N 1100 150 1100 150 {lab=vg_i}
C {devices/lab_pin.sym} 1100 150 0 0 {name=p40 sig_type=std_logic lab=vg_i}
C {devices/res.sym} 0 240 0 0 {name=ri2
value=200
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 210 0 210 {lab=bbi2}
C {devices/lab_pin.sym} 0 210 0 0 {name=p41 sig_type=std_logic lab=bbi2}
N 0 270 0 270 {lab=vg_i}
C {devices/lab_pin.sym} 0 270 0 0 {name=p42 sig_type=std_logic lab=vg_i}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=d10p
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=mid0}
C {devices/lab_pin.sym} 240 270 0 0 {name=p43 sig_type=std_logic lab=mid0}
N 200 240 200 240 {lab=lo0}
C {devices/lab_pin.sym} 200 240 0 1 {name=p44 sig_type=std_logic lab=lo0}
N 240 210 240 210 {lab=vdd}
C {devices/lab_pin.sym} 240 210 0 0 {name=p45 sig_type=std_logic lab=vdd}
N 240 240 240 240 {lab=vdd}
C {devices/lab_pin.sym} 240 240 0 0 {name=p46 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=d10n
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=mid0}
C {devices/lab_pin.sym} 460 210 0 0 {name=p47 sig_type=std_logic lab=mid0}
N 420 240 420 240 {lab=lo0}
C {devices/lab_pin.sym} 420 240 0 1 {name=p48 sig_type=std_logic lab=lo0}
N 460 270 460 270 {lab=vss}
C {devices/lab_pin.sym} 460 270 0 0 {name=p49 sig_type=std_logic lab=vss}
N 460 240 460 240 {lab=vss}
C {devices/lab_pin.sym} 460 240 0 0 {name=p50 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 240 0 0 {name=d20p
w=4u
l=0.13u
ng=2
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 270 680 270 {lab=loc0}
C {devices/lab_pin.sym} 680 270 0 0 {name=p51 sig_type=std_logic lab=loc0}
N 640 240 640 240 {lab=mid0}
C {devices/lab_pin.sym} 640 240 0 1 {name=p52 sig_type=std_logic lab=mid0}
N 680 210 680 210 {lab=vdd}
C {devices/lab_pin.sym} 680 210 0 0 {name=p53 sig_type=std_logic lab=vdd}
N 680 240 680 240 {lab=vdd}
C {devices/lab_pin.sym} 680 240 0 0 {name=p54 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 240 0 0 {name=d20n
w=2u
l=0.13u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 210 900 210 {lab=loc0}
C {devices/lab_pin.sym} 900 210 0 0 {name=p55 sig_type=std_logic lab=loc0}
N 860 240 860 240 {lab=mid0}
C {devices/lab_pin.sym} 860 240 0 1 {name=p56 sig_type=std_logic lab=mid0}
N 900 270 900 270 {lab=vss}
C {devices/lab_pin.sym} 900 270 0 0 {name=p57 sig_type=std_logic lab=vss}
N 900 240 900 240 {lab=vss}
C {devices/lab_pin.sym} 900 240 0 0 {name=p58 sig_type=std_logic lab=vss}
