v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -80 0 0 {name=gnd lab=gnd}
C {devices/iopin.sym} -200 -120 0 0 {name=tp lab=tp}
C {devices/iopin.sym} -200 -160 0 0 {name=tn lab=tn}
C {devices/iopin.sym} -200 -200 0 0 {name=ct lab=ct}
C {devices/iopin.sym} -200 -240 0 0 {name=vt lab=vt}
C {devices/iopin.sym} -200 -280 0 0 {name=vbp lab=vbp}
C {devices/iopin.sym} -200 -320 0 0 {name=vbp_tail lab=vbp_tail}
C {devices/iopin.sym} -200 -360 0 0 {name=cmp lab=cmp}
C {devices/iopin.sym} -200 -400 0 0 {name=tail lab=tail}
C {devices/iopin.sym} -200 -440 0 0 {name=hold lab=hold}
C {devices/iopin.sym} -200 -480 0 0 {name=rep lab=rep}
C {devices/iopin.sym} -200 -520 0 0 {name=en lab=en}
C {devices/iopin.sym} -200 -560 0 0 {name=vthn lab=vthn}
C {devices/iopin.sym} -200 -600 0 0 {name=g0 lab=g0}
C {devices/iopin.sym} -200 -640 0 0 {name=g1 lab=g1}
C {devices/iopin.sym} -200 -680 0 0 {name=g2 lab=g2}
C {devices/iopin.sym} -200 -720 0 0 {name=g3 lab=g3}
C {devices/iopin.sym} -200 -760 0 0 {name=g4 lab=g4}
C {devices/iopin.sym} -200 -800 0 0 {name=g5 lab=g5}
C {devices/iopin.sym} -200 -840 0 0 {name=g6 lab=g6}
C {devices/iopin.sym} -200 -880 0 0 {name=g7 lab=g7}
C {devices/iopin.sym} -200 -920 0 0 {name=g8 lab=g8}
C {devices/iopin.sym} -200 -960 0 0 {name=g9 lab=g9}
C {devices/iopin.sym} -200 -1000 0 0 {name=g10 lab=g10}
C {devices/iopin.sym} -200 -1040 0 0 {name=g11 lab=g11}
C {devices/iopin.sym} -200 -1080 0 0 {name=code0 lab=code0}
C {devices/iopin.sym} -200 -1120 0 0 {name=code1 lab=code1}
C {devices/iopin.sym} -200 -1160 0 0 {name=code2 lab=code2}
C {devices/iopin.sym} -200 -1200 0 0 {name=code3 lab=code3}
C {devices/iopin.sym} -200 -1240 0 0 {name=code4 lab=code4}
C {devices/iopin.sym} -200 -1280 0 0 {name=nbias lab=nbias}
C {devices/iopin.sym} -200 -1320 0 0 {name=en_lodiv lab=en_lodiv}
C {devices/iopin.sym} -200 -1360 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -1400 0 0 {name=x_r1 lab=x_r1}
C {devices/iopin.sym} -200 -1440 0 0 {name=x_r2 lab=x_r2}
C {devices/iopin.sym} -200 -1480 0 0 {name=x_r3 lab=x_r3}
C {devices/iopin.sym} -200 -1520 0 0 {name=x_r4 lab=x_r4}
C {devices/iopin.sym} -200 -1560 0 0 {name=x_r1b lab=x_r1b}
C {devices/iopin.sym} -200 -1600 0 0 {name=x_r2b lab=x_r2b}
C {devices/iopin.sym} -200 -1640 0 0 {name=x_r3b lab=x_r3b}
C {devices/iopin.sym} -200 -1680 0 0 {name=x_r4b lab=x_r4b}
C {devices/iopin.sym} -200 -1720 0 0 {name=vbuf lab=vbuf}
C {devices/iopin.sym} -200 -1760 0 0 {name=vdv lab=vdv}
C {devices/iopin.sym} -200 -1800 0 0 {name=vcv lab=vcv}
C {devices/iopin.sym} -200 -1840 0 0 {name=vdg lab=vdg}
C {devices/iopin.sym} -200 -1880 0 0 {name=x_p0 lab=x_p0}
C {devices/iopin.sym} -200 -1920 0 0 {name=x_p1 lab=x_p1}
C {devices/iopin.sym} -200 -1960 0 0 {name=x_p2 lab=x_p2}
C {devices/iopin.sym} -200 -2000 0 0 {name=x_p3 lab=x_p3}
C {devices/iopin.sym} -200 -2040 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -2080 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -2120 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -200 -2160 0 0 {name=en_bp lab=en_bp}
C {devices/iopin.sym} -200 -2200 0 0 {name=en_bpb lab=en_bpb}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=P2.7.8c synth_island design intent}
C {synth_island_vco.sym} -600 0 0 0 {name=xvco
tp=tp
tn=tn
ct=ct
vt=vt
vdd=vdd
gnd=gnd
vbp=vbp
vbp_tail=vbp_tail
cmp=cmp
tail=tail
hold=hold
rep=rep
en=en
vthn=vthn
g0=g0
g1=g1
g2=g2
g3=g3
g4=g4
g5=g5
g6=g6
g7=g7
g8=g8
g9=g9
g10=g10
g11=g11
code0=code0
code1=code1
code2=code2
code3=code3
code4=code4
}
N -700 -120 -680 -120 {}
C {devices/lab_pin.sym} -700 -120 0 0 {name=l_xvco_tp lab=tp}
N -700 -112 -680 -112 {}
C {devices/lab_pin.sym} -700 -112 0 0 {name=l_xvco_tn lab=tn}
N -700 -104 -680 -104 {}
C {devices/lab_pin.sym} -700 -104 0 0 {name=l_xvco_ct lab=ct}
N -700 -96 -680 -96 {}
C {devices/lab_pin.sym} -700 -96 0 0 {name=l_xvco_vt lab=vt}
N -700 -88 -680 -88 {}
C {devices/lab_pin.sym} -700 -88 0 0 {name=l_xvco_vdd lab=vdd}
N -700 -80 -680 -80 {}
C {devices/lab_pin.sym} -700 -80 0 0 {name=l_xvco_gnd lab=gnd}
N -700 -72 -680 -72 {}
C {devices/lab_pin.sym} -700 -72 0 0 {name=l_xvco_vbp lab=vbp}
N -700 -64 -680 -64 {}
C {devices/lab_pin.sym} -700 -64 0 0 {name=l_xvco_vbp_tail lab=vbp_tail}
N -700 -56 -680 -56 {}
C {devices/lab_pin.sym} -700 -56 0 0 {name=l_xvco_cmp lab=cmp}
N -700 -48 -680 -48 {}
C {devices/lab_pin.sym} -700 -48 0 0 {name=l_xvco_tail lab=tail}
N -700 -40 -680 -40 {}
C {devices/lab_pin.sym} -700 -40 0 0 {name=l_xvco_hold lab=hold}
N -700 -32 -680 -32 {}
C {devices/lab_pin.sym} -700 -32 0 0 {name=l_xvco_rep lab=rep}
N -700 -24 -680 -24 {}
C {devices/lab_pin.sym} -700 -24 0 0 {name=l_xvco_en lab=en}
N -700 -16 -680 -16 {}
C {devices/lab_pin.sym} -700 -16 0 0 {name=l_xvco_vthn lab=vthn}
N -700 -8 -680 -8 {}
C {devices/lab_pin.sym} -700 -8 0 0 {name=l_xvco_g0 lab=g0}
N -700 0 -680 0 {}
C {devices/lab_pin.sym} -700 0 0 0 {name=l_xvco_g1 lab=g1}
N -700 8 -680 8 {}
C {devices/lab_pin.sym} -700 8 0 0 {name=l_xvco_g2 lab=g2}
N -700 16 -680 16 {}
C {devices/lab_pin.sym} -700 16 0 0 {name=l_xvco_g3 lab=g3}
N -700 24 -680 24 {}
C {devices/lab_pin.sym} -700 24 0 0 {name=l_xvco_g4 lab=g4}
N -700 32 -680 32 {}
C {devices/lab_pin.sym} -700 32 0 0 {name=l_xvco_g5 lab=g5}
N -700 40 -680 40 {}
C {devices/lab_pin.sym} -700 40 0 0 {name=l_xvco_g6 lab=g6}
N -700 48 -680 48 {}
C {devices/lab_pin.sym} -700 48 0 0 {name=l_xvco_g7 lab=g7}
N -700 56 -680 56 {}
C {devices/lab_pin.sym} -700 56 0 0 {name=l_xvco_g8 lab=g8}
N -700 64 -680 64 {}
C {devices/lab_pin.sym} -700 64 0 0 {name=l_xvco_g9 lab=g9}
N -700 72 -680 72 {}
C {devices/lab_pin.sym} -700 72 0 0 {name=l_xvco_g10 lab=g10}
N -700 80 -680 80 {}
C {devices/lab_pin.sym} -700 80 0 0 {name=l_xvco_g11 lab=g11}
N -700 88 -680 88 {}
C {devices/lab_pin.sym} -700 88 0 0 {name=l_xvco_code0 lab=code0}
N -700 96 -680 96 {}
C {devices/lab_pin.sym} -700 96 0 0 {name=l_xvco_code1 lab=code1}
N -700 104 -680 104 {}
C {devices/lab_pin.sym} -700 104 0 0 {name=l_xvco_code2 lab=code2}
N -700 112 -680 112 {}
C {devices/lab_pin.sym} -700 112 0 0 {name=l_xvco_code3 lab=code3}
N -700 120 -680 120 {}
C {devices/lab_pin.sym} -700 120 0 0 {name=l_xvco_code4 lab=code4}
C {synth_island_vhf.sym} -100 0 0 0 {name=xvhf
tp=tp
tn=tn
nbias=nbias
en_lodiv=en_lodiv
vref=vref
x_r1=x_r1
x_r2=x_r2
x_r3=x_r3
x_r4=x_r4
x_r1b=x_r1b
x_r2b=x_r2b
x_r3b=x_r3b
x_r4b=x_r4b
vbuf=vbuf
vdv=vdv
vcv=vcv
vdg=vdg
vdd=vdd
gnd=gnd
}
N -200 -72 -180 -72 {}
C {devices/lab_pin.sym} -200 -72 0 0 {name=l_xvhf_tp lab=tp}
N -200 -64 -180 -64 {}
C {devices/lab_pin.sym} -200 -64 0 0 {name=l_xvhf_tn lab=tn}
N -200 -56 -180 -56 {}
C {devices/lab_pin.sym} -200 -56 0 0 {name=l_xvhf_nbias lab=nbias}
N -200 -48 -180 -48 {}
C {devices/lab_pin.sym} -200 -48 0 0 {name=l_xvhf_en_lodiv lab=en_lodiv}
N -200 -40 -180 -40 {}
C {devices/lab_pin.sym} -200 -40 0 0 {name=l_xvhf_vref lab=vref}
N -200 -32 -180 -32 {}
C {devices/lab_pin.sym} -200 -32 0 0 {name=l_xvhf_x_r1 lab=x_r1}
N -200 -24 -180 -24 {}
C {devices/lab_pin.sym} -200 -24 0 0 {name=l_xvhf_x_r2 lab=x_r2}
N -200 -16 -180 -16 {}
C {devices/lab_pin.sym} -200 -16 0 0 {name=l_xvhf_x_r3 lab=x_r3}
N -200 -8 -180 -8 {}
C {devices/lab_pin.sym} -200 -8 0 0 {name=l_xvhf_x_r4 lab=x_r4}
N -200 0 -180 0 {}
C {devices/lab_pin.sym} -200 0 0 0 {name=l_xvhf_x_r1b lab=x_r1b}
N -200 8 -180 8 {}
C {devices/lab_pin.sym} -200 8 0 0 {name=l_xvhf_x_r2b lab=x_r2b}
N -200 16 -180 16 {}
C {devices/lab_pin.sym} -200 16 0 0 {name=l_xvhf_x_r3b lab=x_r3b}
N -200 24 -180 24 {}
C {devices/lab_pin.sym} -200 24 0 0 {name=l_xvhf_x_r4b lab=x_r4b}
N -200 32 -180 32 {}
C {devices/lab_pin.sym} -200 32 0 0 {name=l_xvhf_vbuf lab=vbuf}
N -200 40 -180 40 {}
C {devices/lab_pin.sym} -200 40 0 0 {name=l_xvhf_vdv lab=vdv}
N -200 48 -180 48 {}
C {devices/lab_pin.sym} -200 48 0 0 {name=l_xvhf_vcv lab=vcv}
N -200 56 -180 56 {}
C {devices/lab_pin.sym} -200 56 0 0 {name=l_xvhf_vdg lab=vdg}
N -200 64 -180 64 {}
C {devices/lab_pin.sym} -200 64 0 0 {name=l_xvhf_vdd lab=vdd}
N -200 72 -180 72 {}
C {devices/lab_pin.sym} -200 72 0 0 {name=l_xvhf_gnd lab=gnd}
C {synth_island_uhf.sym} 300 0 0 0 {name=xuhf
tp=tp
tn=tn
nbias=nbias
en_lodiv=en_lodiv
x_p0=x_p0
x_p1=x_p1
x_p2=x_p2
x_p3=x_p3
vbuf=vbuf
vdv=vdv
vcv=vcv
vdg=vdg
vdd=vdd
gnd=gnd
}
N 200 -52 220 -52 {}
C {devices/lab_pin.sym} 200 -52 0 0 {name=l_xuhf_tp lab=tp}
N 200 -44 220 -44 {}
C {devices/lab_pin.sym} 200 -44 0 0 {name=l_xuhf_tn lab=tn}
N 200 -36 220 -36 {}
C {devices/lab_pin.sym} 200 -36 0 0 {name=l_xuhf_nbias lab=nbias}
N 200 -28 220 -28 {}
C {devices/lab_pin.sym} 200 -28 0 0 {name=l_xuhf_en_lodiv lab=en_lodiv}
N 200 -20 220 -20 {}
C {devices/lab_pin.sym} 200 -20 0 0 {name=l_xuhf_x_p0 lab=x_p0}
N 200 -12 220 -12 {}
C {devices/lab_pin.sym} 200 -12 0 0 {name=l_xuhf_x_p1 lab=x_p1}
N 200 -4 220 -4 {}
C {devices/lab_pin.sym} 200 -4 0 0 {name=l_xuhf_x_p2 lab=x_p2}
N 200 4 220 4 {}
C {devices/lab_pin.sym} 200 4 0 0 {name=l_xuhf_x_p3 lab=x_p3}
N 200 12 220 12 {}
C {devices/lab_pin.sym} 200 12 0 0 {name=l_xuhf_vbuf lab=vbuf}
N 200 20 220 20 {}
C {devices/lab_pin.sym} 200 20 0 0 {name=l_xuhf_vdv lab=vdv}
N 200 28 220 28 {}
C {devices/lab_pin.sym} 200 28 0 0 {name=l_xuhf_vcv lab=vcv}
N 200 36 220 36 {}
C {devices/lab_pin.sym} 200 36 0 0 {name=l_xuhf_vdg lab=vdg}
N 200 44 220 44 {}
C {devices/lab_pin.sym} 200 44 0 0 {name=l_xuhf_vdd lab=vdd}
N 200 52 220 52 {}
C {devices/lab_pin.sym} 200 52 0 0 {name=l_xuhf_gnd lab=gnd}
C {synth_island_vr.sym} -600 400 0 0 {name=xvr
vin=vin
vout=vout
nref0=nref0
en_bp=en_bp
en_bpb=en_bpb
gnd=gnd
}
N -700 380 -680 380 {}
C {devices/lab_pin.sym} -700 380 0 0 {name=l_xvr_vin lab=vin}
N -700 388 -680 388 {}
C {devices/lab_pin.sym} -700 388 0 0 {name=l_xvr_vout lab=vout}
N -700 396 -680 396 {}
C {devices/lab_pin.sym} -700 396 0 0 {name=l_xvr_nref0 lab=nref0}
N -700 404 -680 404 {}
C {devices/lab_pin.sym} -700 404 0 0 {name=l_xvr_en_bp lab=en_bp}
N -700 412 -680 412 {}
C {devices/lab_pin.sym} -700 412 0 0 {name=l_xvr_en_bpb lab=en_bpb}
N -700 420 -680 420 {}
C {devices/lab_pin.sym} -700 420 0 0 {name=l_xvr_gnd lab=gnd}
C {devices/code.sym} 0 0 0 0 {name=intent
only_toplevel=false
value="* tp/tn shared (tank feed). LO domain rails and vr_lo.vout stay separate until lo_div_supply_star joins them in the GDS."
}
