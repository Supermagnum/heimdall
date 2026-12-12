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
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=vr_lo}
C {devices/code.sym} 0 0 0 0 {name=inc
only_toplevel=false
value="* device body from leaf spice — see netlists/synth_island_vr_body.spice"
}
