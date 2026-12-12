v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 -40 0 0 {name=tp lab=tp}
C {devices/iopin.sym} -200 -80 0 0 {name=tn lab=tn}
C {devices/iopin.sym} -200 -120 0 0 {name=nbias lab=nbias}
C {devices/iopin.sym} -200 -160 0 0 {name=en_lodiv lab=en_lodiv}
C {devices/iopin.sym} -200 -200 0 0 {name=vref lab=vref}
C {devices/iopin.sym} -200 -240 0 0 {name=x_r1 lab=x_r1}
C {devices/iopin.sym} -200 -280 0 0 {name=x_r2 lab=x_r2}
C {devices/iopin.sym} -200 -320 0 0 {name=x_r3 lab=x_r3}
C {devices/iopin.sym} -200 -360 0 0 {name=x_r4 lab=x_r4}
C {devices/iopin.sym} -200 -400 0 0 {name=x_r1b lab=x_r1b}
C {devices/iopin.sym} -200 -440 0 0 {name=x_r2b lab=x_r2b}
C {devices/iopin.sym} -200 -480 0 0 {name=x_r3b lab=x_r3b}
C {devices/iopin.sym} -200 -520 0 0 {name=x_r4b lab=x_r4b}
C {devices/iopin.sym} -200 -560 0 0 {name=vbuf lab=vbuf}
C {devices/iopin.sym} -200 -600 0 0 {name=vdv lab=vdv}
C {devices/iopin.sym} -200 -640 0 0 {name=vcv lab=vcv}
C {devices/iopin.sym} -200 -680 0 0 {name=vdg lab=vdg}
C {devices/iopin.sym} -200 -720 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -760 0 0 {name=gnd lab=gnd}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=lo_vhf_top}
C {devices/code.sym} 0 0 0 0 {name=inc
only_toplevel=false
value="* device body from leaf spice — see netlists/synth_island_vhf_body.spice"
}
