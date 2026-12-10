v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=vin lab=vin}
C {devices/iopin.sym} -200 -80 0 0 {name=vout lab=vout}
C {devices/iopin.sym} -200 -120 0 0 {name=nref0 lab=nref0}
C {devices/iopin.sym} -200 -160 0 0 {name=en_bp lab=en_bp}
C {devices/iopin.sym} -200 -200 0 0 {name=en_bpb lab=en_bpb}
C {devices/iopin.sym} -200 -240 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo_cout100_mos_cg300_hier}
C {vr_lo_ref.sym} 0 0 0 0 {name=xref
nref0=nref0
vref=vref
gnd=gnd
}
N -100 -8 -80 -8 {}
C {devices/lab_pin.sym} -100 -8 0 0 {name=l_xref_nref0 lab=nref0}
N -100 0 -80 0 {}
C {devices/lab_pin.sym} -100 0 0 0 {name=l_xref_vref lab=vref}
N -100 8 -80 8 {}
C {devices/lab_pin.sym} -100 8 0 0 {name=l_xref_gnd lab=gnd}
C {vr_lo_tg.sym} 0 120 0 0 {name=xtg
nref0=nref0
vref=vref
en_bp=en_bp
en_bpb=en_bpb
}
N -100 108 -80 108 {}
C {devices/lab_pin.sym} -100 108 0 0 {name=l_xtg_nref0 lab=nref0}
N -100 116 -80 116 {}
C {devices/lab_pin.sym} -100 116 0 0 {name=l_xtg_vref lab=vref}
N -100 124 -80 124 {}
C {devices/lab_pin.sym} -100 124 0 0 {name=l_xtg_en_bp lab=en_bp}
N -100 132 -80 132 {}
C {devices/lab_pin.sym} -100 132 0 0 {name=l_xtg_en_bpb lab=en_bpb}
C {vr_lo_pass.sym} 0 240 0 0 {name=xpass
vout=vout
vg=vg
vin=vin
}
N -100 232 -80 232 {}
C {devices/lab_pin.sym} -100 232 0 0 {name=l_xpass_vout lab=vout}
N -100 240 -80 240 {}
C {devices/lab_pin.sym} -100 240 0 0 {name=l_xpass_vg lab=vg}
N -100 248 -80 248 {}
C {devices/lab_pin.sym} -100 248 0 0 {name=l_xpass_vin lab=vin}
C {vr_lo_amp.sym} 220 0 0 0 {name=xamp
vin=vin
mid=mid
vref=vref
vg=vg
ncg=ncg
gnd=gnd
}
N 120 -20 140 -20 {}
C {devices/lab_pin.sym} 120 -20 0 0 {name=l_xamp_vin lab=vin}
N 120 -12 140 -12 {}
C {devices/lab_pin.sym} 120 -12 0 0 {name=l_xamp_mid lab=mid}
N 120 -4 140 -4 {}
C {devices/lab_pin.sym} 120 -4 0 0 {name=l_xamp_vref lab=vref}
N 120 4 140 4 {}
C {devices/lab_pin.sym} 120 4 0 0 {name=l_xamp_vg lab=vg}
N 120 12 140 12 {}
C {devices/lab_pin.sym} 120 12 0 0 {name=l_xamp_ncg lab=ncg}
N 120 20 140 20 {}
C {devices/lab_pin.sym} 120 20 0 0 {name=l_xamp_gnd lab=gnd}
C {vr_lo_rf.sym} 220 200 0 0 {name=xrf
vout=vout
mid=mid
gnd=gnd
}
N 120 192 140 192 {}
C {devices/lab_pin.sym} 120 192 0 0 {name=l_xrf_vout lab=vout}
N 120 200 140 200 {}
C {devices/lab_pin.sym} 120 200 0 0 {name=l_xrf_mid lab=mid}
N 120 208 140 208 {}
C {devices/lab_pin.sym} 120 208 0 0 {name=l_xrf_gnd lab=gnd}
C {vr_lo_caps.sym} 220 320 0 0 {name=xcaps
vout=vout
mid=mid
ncg=ncg
gnd=gnd
}
N 120 308 140 308 {}
C {devices/lab_pin.sym} 120 308 0 0 {name=l_xcaps_vout lab=vout}
N 120 316 140 316 {}
C {devices/lab_pin.sym} 120 316 0 0 {name=l_xcaps_mid lab=mid}
N 120 324 140 324 {}
C {devices/lab_pin.sym} 120 324 0 0 {name=l_xcaps_ncg lab=ncg}
N 120 332 140 332 {}
C {devices/lab_pin.sym} 120 332 0 0 {name=l_xcaps_gnd lab=gnd}
C {vr_lo_cout.sym} 440 100 0 0 {name=xcout
vout=vout
gnd=gnd
}
N 340 96 360 96 {}
C {devices/lab_pin.sym} 340 96 0 0 {name=l_xcout_vout lab=vout}
N 340 104 360 104 {}
C {devices/lab_pin.sym} 340 104 0 0 {name=l_xcout_gnd lab=gnd}
