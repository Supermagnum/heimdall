v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.4"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=lo_div_supply_star_VR_LO_domains}
C {devices/iopin.sym} -400 -40 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -400 -80 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -400 -120 0 0 {name=en_bp lab=en_bp}
C {devices/iopin.sym} -400 -160 0 0 {name=en_bpb lab=en_bpb}
C {devices/iopin.sym} -400 -200 0 0 {name=gnd lab=gnd}
C {devices/iopin.sym} -400 -240 0 0 {name=vout lab=vout}
C {../vco/sch/vr_lo.sym} 0 0 0 0 {name=xvrlo
vin=vin
vout=vout
nref0=nref0
en_bp=en_bp
en_bpb=en_bpb
gnd=gnd
}
N -100 -16 -80 -16 {}
C {devices/lab_pin.sym} -100 -16 0 0 {name=l_xvrlo_vin lab=vin}
N -100 -8 -80 -8 {}
C {devices/lab_pin.sym} -100 -8 0 0 {name=l_xvrlo_vout lab=vout}
N -100 0 -80 0 {}
C {devices/lab_pin.sym} -100 0 0 0 {name=l_xvrlo_nref0 lab=nref0}
N -100 8 -80 8 {}
C {devices/lab_pin.sym} -100 8 0 0 {name=l_xvrlo_en_bp lab=en_bp}
N -100 16 -80 16 {}
C {devices/lab_pin.sym} -100 16 0 0 {name=l_xvrlo_en_bpb lab=en_bpb}
N -100 24 -80 24 {}
C {devices/lab_pin.sym} -100 24 0 0 {name=l_xvrlo_gnd lab=gnd}
C {lo_uhf_top.sym} 400 0 0 0 {name=xuhf
tp=u_tp
tn=u_tn
nbias=u_nbias
en_lodiv=u_en_lodiv
x_p0=u_x_p0
x_p1=u_x_p1
x_p2=u_x_p2
x_p3=u_x_p3
vbuf=vout
vdv=vout
vcv=vout
vdg=vout
vdd=vout
0=gnd
}
C {lo_vhf_top.sym} 800 0 0 0 {name=xvhf
tp=v_tp
tn=v_tn
nbias=v_nbias
en_lodiv=v_en_lodiv
vref=v_vref
x_r1=v_x_r1
x_r2=v_x_r2
x_r3=v_x_r3
x_r4=v_x_r4
x_r1b=v_x_r1b
x_r2b=v_x_r2b
x_r3b=v_x_r3b
x_r4b=v_x_r4b
vbuf=vout
vdv=vout
vcv=vout
vdg=vout
vdd=vout
0=gnd
}
C {devices/lab_pin.sym} 200 -80 0 0 {name=lstar lab=star_at_vout_five_domains}
C {devices/iopin.sym} -400 -280 0 0 {name=u_tp lab=u_tp}
C {devices/iopin.sym} -400 -320 0 0 {name=u_tn lab=u_tn}
C {devices/iopin.sym} -400 -360 0 0 {name=v_tp lab=v_tp}
C {devices/iopin.sym} -400 -400 0 0 {name=v_tn lab=v_tn}
