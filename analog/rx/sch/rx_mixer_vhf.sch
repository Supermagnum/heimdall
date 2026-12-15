v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=rx_mixer_vhf_P33_Bp_noAND}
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
C {devices/res.sym} 0 0 0 0 {name=riso_i
value=100
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 -30 0 -30 {lab=rf}
C {devices/lab_pin.sym} 0 -30 0 0 {name=p1 sig_type=std_logic lab=rf}
N 0 30 0 30 {lab=rf_i}
C {devices/lab_pin.sym} 0 30 0 0 {name=p2 sig_type=std_logic lab=rf_i}
C {devices/res.sym} 220 0 0 0 {name=riso_q
value=100
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 -30 220 -30 {lab=rf}
C {devices/lab_pin.sym} 220 -30 0 0 {name=p3 sig_type=std_logic lab=rf}
N 220 30 220 30 {lab=rf_q}
C {devices/lab_pin.sym} 220 30 0 0 {name=p4 sig_type=std_logic lab=rf_q}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=swi0
w=40u
l=0.13u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=rf_i}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p5 sig_type=std_logic lab=rf_i}
N 420 0 420 0 {lab=loc0}
C {devices/lab_pin.sym} 420 0 0 1 {name=p6 sig_type=std_logic lab=loc0}
N 460 30 460 30 {lab=bbi0}
C {devices/lab_pin.sym} 460 30 0 0 {name=p7 sig_type=std_logic lab=bbi0}
N 460 0 460 0 {lab=vss}
C {devices/lab_pin.sym} 460 0 0 0 {name=p8 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 0 0 0 {name=swq1
w=40u
l=0.13u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 -30 680 -30 {lab=rf_q}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p9 sig_type=std_logic lab=rf_q}
N 640 0 640 0 {lab=loc1}
C {devices/lab_pin.sym} 640 0 0 1 {name=p10 sig_type=std_logic lab=loc1}
N 680 30 680 30 {lab=bbq1}
C {devices/lab_pin.sym} 680 30 0 0 {name=p11 sig_type=std_logic lab=bbq1}
N 680 0 680 0 {lab=vss}
C {devices/lab_pin.sym} 680 0 0 0 {name=p12 sig_type=std_logic lab=vss}
C {devices/res.sym} 880 0 0 0 {name=ri0
value=200
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 -30 880 -30 {lab=bbi0}
C {devices/lab_pin.sym} 880 -30 0 0 {name=p13 sig_type=std_logic lab=bbi0}
N 880 30 880 30 {lab=vg_i}
C {devices/lab_pin.sym} 880 30 0 0 {name=p14 sig_type=std_logic lab=vg_i}
C {devices/res.sym} 1100 0 0 0 {name=ri1
value=141
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 -30 1100 -30 {lab=bbi1}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p15 sig_type=std_logic lab=bbi1}
N 1100 30 1100 30 {lab=vg_i}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p16 sig_type=std_logic lab=vg_i}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 120 0 0 {name=d10p
w=24u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 150 20 150 {lab=mid0}
C {devices/lab_pin.sym} 20 150 0 0 {name=p17 sig_type=std_logic lab=mid0}
N -20 120 -20 120 {lab=lo0}
C {devices/lab_pin.sym} -20 120 0 1 {name=p18 sig_type=std_logic lab=lo0}
N 20 90 20 90 {lab=vdd}
C {devices/lab_pin.sym} 20 90 0 0 {name=p19 sig_type=std_logic lab=vdd}
N 20 120 20 120 {lab=vdd}
C {devices/lab_pin.sym} 20 120 0 0 {name=p20 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 120 0 0 {name=d10n
w=12u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 90 240 90 {lab=mid0}
C {devices/lab_pin.sym} 240 90 0 0 {name=p21 sig_type=std_logic lab=mid0}
N 200 120 200 120 {lab=lo0}
C {devices/lab_pin.sym} 200 120 0 1 {name=p22 sig_type=std_logic lab=lo0}
N 240 150 240 150 {lab=vss}
C {devices/lab_pin.sym} 240 150 0 0 {name=p23 sig_type=std_logic lab=vss}
N 240 120 240 120 {lab=vss}
C {devices/lab_pin.sym} 240 120 0 0 {name=p24 sig_type=std_logic lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 440 120 0 0 {name=d20p
w=24u
l=0.13u
ng=2
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 460 150 460 150 {lab=loc0}
C {devices/lab_pin.sym} 460 150 0 0 {name=p25 sig_type=std_logic lab=loc0}
N 420 120 420 120 {lab=mid0}
C {devices/lab_pin.sym} 420 120 0 1 {name=p26 sig_type=std_logic lab=mid0}
N 460 90 460 90 {lab=vdd}
C {devices/lab_pin.sym} 460 90 0 0 {name=p27 sig_type=std_logic lab=vdd}
N 460 120 460 120 {lab=vdd}
C {devices/lab_pin.sym} 460 120 0 0 {name=p28 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 120 0 0 {name=d20n
w=12u
l=0.13u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 90 680 90 {lab=loc0}
C {devices/lab_pin.sym} 680 90 0 0 {name=p29 sig_type=std_logic lab=loc0}
N 640 120 640 120 {lab=mid0}
C {devices/lab_pin.sym} 640 120 0 1 {name=p30 sig_type=std_logic lab=mid0}
N 680 150 680 150 {lab=vss}
C {devices/lab_pin.sym} 680 150 0 0 {name=p31 sig_type=std_logic lab=vss}
N 680 120 680 120 {lab=vss}
C {devices/lab_pin.sym} 680 120 0 0 {name=p32 sig_type=std_logic lab=vss}
