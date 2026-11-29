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
C {devices/iopin.sym} -200 -200 0 0 {name=x_p0 lab=x_p0}
C {devices/iopin.sym} -200 -240 0 0 {name=x_p1 lab=x_p1}
C {devices/iopin.sym} -200 -280 0 0 {name=x_p2 lab=x_p2}
C {devices/iopin.sym} -200 -320 0 0 {name=x_p3 lab=x_p3}
C {devices/iopin.sym} -200 -360 0 0 {name=vbuf lab=vbuf}
C {devices/iopin.sym} -200 -400 0 0 {name=vdv lab=vdv}
C {devices/iopin.sym} -200 -440 0 0 {name=vcv lab=vcv}
C {devices/iopin.sym} -200 -480 0 0 {name=vdg lab=vdg}
C {devices/iopin.sym} -200 -520 0 0 {name=vdd lab=vdd}
C {devices/iopin.sym} -200 -560 0 0 {name=0 lab=0}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P2.7.1"}
C {devices/lab_pin.sym} 200 40 0 0 {name=ttitle lab=lo_uhf_top_flat}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=xenb_p
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 20 30 20 30 {lab=en_n}
C {devices/lab_pin.sym} 20 30 0 0 {name=p1 sig_type=std_logic lab=en_n}
N -20 0 -20 0 {lab=en_lodiv}
C {devices/lab_pin.sym} -20 0 0 1 {name=p2 sig_type=std_logic lab=en_lodiv}
N 20 -30 20 -30 {lab=vdd}
C {devices/lab_pin.sym} 20 -30 0 0 {name=p3 sig_type=std_logic lab=vdd}
N 20 0 20 0 {lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=p4 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 0 0 0 {name=xenb_n
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 -30 240 -30 {lab=en_n}
C {devices/lab_pin.sym} 240 -30 0 0 {name=p5 sig_type=std_logic lab=en_n}
N 200 0 200 0 {lab=en_lodiv}
C {devices/lab_pin.sym} 200 0 0 1 {name=p6 sig_type=std_logic lab=en_lodiv}
N 240 30 240 30 {lab=0}
C {devices/lab_pin.sym} 240 30 0 0 {name=p7 sig_type=std_logic lab=0}
N 240 0 240 0 {lab=0}
C {devices/lab_pin.sym} 240 0 0 0 {name=p8 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 0 0 0 {name=tgn
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 -30 460 -30 {lab=nb_lo}
C {devices/lab_pin.sym} 460 -30 0 0 {name=p9 sig_type=std_logic lab=nb_lo}
N 420 0 420 0 {lab=en_lodiv}
C {devices/lab_pin.sym} 420 0 0 1 {name=p10 sig_type=std_logic lab=en_lodiv}
N 460 30 460 30 {lab=nbias}
C {devices/lab_pin.sym} 460 30 0 0 {name=p11 sig_type=std_logic lab=nbias}
N 460 0 460 0 {lab=0}
C {devices/lab_pin.sym} 460 0 0 0 {name=p12 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 0 0 0 {name=tgp
w=8u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 30 680 30 {lab=nb_lo}
C {devices/lab_pin.sym} 680 30 0 0 {name=p13 sig_type=std_logic lab=nb_lo}
N 640 0 640 0 {lab=en_n}
C {devices/lab_pin.sym} 640 0 0 1 {name=p14 sig_type=std_logic lab=en_n}
N 680 -30 680 -30 {lab=nbias}
C {devices/lab_pin.sym} 680 -30 0 0 {name=p15 sig_type=std_logic lab=nbias}
N 680 0 680 0 {lab=vdd}
C {devices/lab_pin.sym} 680 0 0 0 {name=p16 sig_type=std_logic lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 0 0 0 {name=mpd
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 -30 900 -30 {lab=nb_lo}
C {devices/lab_pin.sym} 900 -30 0 0 {name=p17 sig_type=std_logic lab=nb_lo}
N 860 0 860 0 {lab=en_n}
C {devices/lab_pin.sym} 860 0 0 1 {name=p18 sig_type=std_logic lab=en_n}
N 900 30 900 30 {lab=0}
C {devices/lab_pin.sym} 900 30 0 0 {name=p19 sig_type=std_logic lab=0}
N 900 0 900 0 {lab=0}
C {devices/lab_pin.sym} 900 0 0 0 {name=p20 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 0 0 0 {name=ccp
value=100f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 -30 1100 -30 {lab=tp}
C {devices/lab_pin.sym} 1100 -30 0 0 {name=p21 sig_type=std_logic lab=tp}
N 1100 30 1100 30 {lab=x_bip}
C {devices/lab_pin.sym} 1100 30 0 0 {name=p22 sig_type=std_logic lab=x_bip}
C {devices/res.sym} 0 120 0 0 {name=rfp
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 90 0 90 {lab=x_bip}
C {devices/lab_pin.sym} 0 90 0 0 {name=p23 sig_type=std_logic lab=x_bip}
N 0 150 0 150 {lab=x_bop}
C {devices/lab_pin.sym} 0 150 0 0 {name=p24 sig_type=std_logic lab=x_bop}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 120 0 0 {name=xb1pp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 150 240 150 {lab=x_bop}
C {devices/lab_pin.sym} 240 150 0 0 {name=p25 sig_type=std_logic lab=x_bop}
N 200 120 200 120 {lab=x_bip}
C {devices/lab_pin.sym} 200 120 0 1 {name=p26 sig_type=std_logic lab=x_bip}
N 240 90 240 90 {lab=vbuf}
C {devices/lab_pin.sym} 240 90 0 0 {name=p27 sig_type=std_logic lab=vbuf}
N 240 120 240 120 {lab=vbuf}
C {devices/lab_pin.sym} 240 120 0 0 {name=p28 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 120 0 0 {name=xb1pn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 90 460 90 {lab=x_bop}
C {devices/lab_pin.sym} 460 90 0 0 {name=p29 sig_type=std_logic lab=x_bop}
N 420 120 420 120 {lab=x_bip}
C {devices/lab_pin.sym} 420 120 0 1 {name=p30 sig_type=std_logic lab=x_bip}
N 460 150 460 150 {lab=0}
C {devices/lab_pin.sym} 460 150 0 0 {name=p31 sig_type=std_logic lab=0}
N 460 120 460 120 {lab=0}
C {devices/lab_pin.sym} 460 120 0 0 {name=p32 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 120 0 0 {name=ccmp
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 90 660 90 {lab=x_bop}
C {devices/lab_pin.sym} 660 90 0 0 {name=p33 sig_type=std_logic lab=x_bop}
N 660 150 660 150 {lab=x_mip}
C {devices/lab_pin.sym} 660 150 0 0 {name=p34 sig_type=std_logic lab=x_mip}
C {devices/res.sym} 880 120 0 0 {name=rfmp
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 90 880 90 {lab=x_mip}
C {devices/lab_pin.sym} 880 90 0 0 {name=p35 sig_type=std_logic lab=x_mip}
N 880 150 880 150 {lab=x_bmp}
C {devices/lab_pin.sym} 880 150 0 0 {name=p36 sig_type=std_logic lab=x_bmp}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 120 0 0 {name=xbmpp
w=6u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 150 1120 150 {lab=x_bmp}
C {devices/lab_pin.sym} 1120 150 0 0 {name=p37 sig_type=std_logic lab=x_bmp}
N 1080 120 1080 120 {lab=x_mip}
C {devices/lab_pin.sym} 1080 120 0 1 {name=p38 sig_type=std_logic lab=x_mip}
N 1120 90 1120 90 {lab=vbuf}
C {devices/lab_pin.sym} 1120 90 0 0 {name=p39 sig_type=std_logic lab=vbuf}
N 1120 120 1120 120 {lab=vbuf}
C {devices/lab_pin.sym} 1120 120 0 0 {name=p40 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 240 0 0 {name=xbmpn
w=3u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 210 20 210 {lab=x_bmp}
C {devices/lab_pin.sym} 20 210 0 0 {name=p41 sig_type=std_logic lab=x_bmp}
N -20 240 -20 240 {lab=x_mip}
C {devices/lab_pin.sym} -20 240 0 1 {name=p42 sig_type=std_logic lab=x_mip}
N 20 270 20 270 {lab=0}
C {devices/lab_pin.sym} 20 270 0 0 {name=p43 sig_type=std_logic lab=0}
N 20 240 20 240 {lab=0}
C {devices/lab_pin.sym} 20 240 0 0 {name=p44 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 240 0 0 {name=xb2pp
w=8.0u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 270 240 270 {lab=ckp}
C {devices/lab_pin.sym} 240 270 0 0 {name=p45 sig_type=std_logic lab=ckp}
N 200 240 200 240 {lab=x_bmp}
C {devices/lab_pin.sym} 200 240 0 1 {name=p46 sig_type=std_logic lab=x_bmp}
N 240 210 240 210 {lab=vbuf}
C {devices/lab_pin.sym} 240 210 0 0 {name=p47 sig_type=std_logic lab=vbuf}
N 240 240 240 240 {lab=vbuf}
C {devices/lab_pin.sym} 240 240 0 0 {name=p48 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 240 0 0 {name=xb2pn
w=4.0u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 210 460 210 {lab=ckp}
C {devices/lab_pin.sym} 460 210 0 0 {name=p49 sig_type=std_logic lab=ckp}
N 420 240 420 240 {lab=x_bmp}
C {devices/lab_pin.sym} 420 240 0 1 {name=p50 sig_type=std_logic lab=x_bmp}
N 460 270 460 270 {lab=0}
C {devices/lab_pin.sym} 460 270 0 0 {name=p51 sig_type=std_logic lab=0}
N 460 240 460 240 {lab=0}
C {devices/lab_pin.sym} 460 240 0 0 {name=p52 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 240 0 0 {name=ccn
value=100f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 210 660 210 {lab=tn}
C {devices/lab_pin.sym} 660 210 0 0 {name=p53 sig_type=std_logic lab=tn}
N 660 270 660 270 {lab=x_bin}
C {devices/lab_pin.sym} 660 270 0 0 {name=p54 sig_type=std_logic lab=x_bin}
C {devices/res.sym} 880 240 0 0 {name=rfn
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 210 880 210 {lab=x_bin}
C {devices/lab_pin.sym} 880 210 0 0 {name=p55 sig_type=std_logic lab=x_bin}
N 880 270 880 270 {lab=x_bon}
C {devices/lab_pin.sym} 880 270 0 0 {name=p56 sig_type=std_logic lab=x_bon}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 240 0 0 {name=xb1np
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 270 1120 270 {lab=x_bon}
C {devices/lab_pin.sym} 1120 270 0 0 {name=p57 sig_type=std_logic lab=x_bon}
N 1080 240 1080 240 {lab=x_bin}
C {devices/lab_pin.sym} 1080 240 0 1 {name=p58 sig_type=std_logic lab=x_bin}
N 1120 210 1120 210 {lab=vbuf}
C {devices/lab_pin.sym} 1120 210 0 0 {name=p59 sig_type=std_logic lab=vbuf}
N 1120 240 1120 240 {lab=vbuf}
C {devices/lab_pin.sym} 1120 240 0 0 {name=p60 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 360 0 0 {name=xb1nn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 330 20 330 {lab=x_bon}
C {devices/lab_pin.sym} 20 330 0 0 {name=p61 sig_type=std_logic lab=x_bon}
N -20 360 -20 360 {lab=x_bin}
C {devices/lab_pin.sym} -20 360 0 1 {name=p62 sig_type=std_logic lab=x_bin}
N 20 390 20 390 {lab=0}
C {devices/lab_pin.sym} 20 390 0 0 {name=p63 sig_type=std_logic lab=0}
N 20 360 20 360 {lab=0}
C {devices/lab_pin.sym} 20 360 0 0 {name=p64 sig_type=std_logic lab=0}
C {devices/capa.sym} 220 360 0 0 {name=ccmn
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 330 220 330 {lab=x_bon}
C {devices/lab_pin.sym} 220 330 0 0 {name=p65 sig_type=std_logic lab=x_bon}
N 220 390 220 390 {lab=x_min}
C {devices/lab_pin.sym} 220 390 0 0 {name=p66 sig_type=std_logic lab=x_min}
C {devices/res.sym} 440 360 0 0 {name=rfmn
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 330 440 330 {lab=x_min}
C {devices/lab_pin.sym} 440 330 0 0 {name=p67 sig_type=std_logic lab=x_min}
N 440 390 440 390 {lab=x_bmn}
C {devices/lab_pin.sym} 440 390 0 0 {name=p68 sig_type=std_logic lab=x_bmn}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 360 0 0 {name=xbmnp
w=6u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 390 680 390 {lab=x_bmn}
C {devices/lab_pin.sym} 680 390 0 0 {name=p69 sig_type=std_logic lab=x_bmn}
N 640 360 640 360 {lab=x_min}
C {devices/lab_pin.sym} 640 360 0 1 {name=p70 sig_type=std_logic lab=x_min}
N 680 330 680 330 {lab=vbuf}
C {devices/lab_pin.sym} 680 330 0 0 {name=p71 sig_type=std_logic lab=vbuf}
N 680 360 680 360 {lab=vbuf}
C {devices/lab_pin.sym} 680 360 0 0 {name=p72 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 360 0 0 {name=xbmnn
w=3u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 330 900 330 {lab=x_bmn}
C {devices/lab_pin.sym} 900 330 0 0 {name=p73 sig_type=std_logic lab=x_bmn}
N 860 360 860 360 {lab=x_min}
C {devices/lab_pin.sym} 860 360 0 1 {name=p74 sig_type=std_logic lab=x_min}
N 900 390 900 390 {lab=0}
C {devices/lab_pin.sym} 900 390 0 0 {name=p75 sig_type=std_logic lab=0}
N 900 360 900 360 {lab=0}
C {devices/lab_pin.sym} 900 360 0 0 {name=p76 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 360 0 0 {name=xb2np
w=8.0u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 390 1120 390 {lab=ckn}
C {devices/lab_pin.sym} 1120 390 0 0 {name=p77 sig_type=std_logic lab=ckn}
N 1080 360 1080 360 {lab=x_bmn}
C {devices/lab_pin.sym} 1080 360 0 1 {name=p78 sig_type=std_logic lab=x_bmn}
N 1120 330 1120 330 {lab=vbuf}
C {devices/lab_pin.sym} 1120 330 0 0 {name=p79 sig_type=std_logic lab=vbuf}
N 1120 360 1120 360 {lab=vbuf}
C {devices/lab_pin.sym} 1120 360 0 0 {name=p80 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 480 0 0 {name=xb2nn
w=4.0u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 450 20 450 {lab=ckn}
C {devices/lab_pin.sym} 20 450 0 0 {name=p81 sig_type=std_logic lab=ckn}
N -20 480 -20 480 {lab=x_bmn}
C {devices/lab_pin.sym} -20 480 0 1 {name=p82 sig_type=std_logic lab=x_bmn}
N 20 510 20 510 {lab=0}
C {devices/lab_pin.sym} 20 510 0 0 {name=p83 sig_type=std_logic lab=0}
N 20 480 20 480 {lab=0}
C {devices/lab_pin.sym} 20 480 0 0 {name=p84 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 480 0 0 {name=xbxpp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 510 240 510 {lab=x_bon}
C {devices/lab_pin.sym} 240 510 0 0 {name=p85 sig_type=std_logic lab=x_bon}
N 200 480 200 480 {lab=x_bop}
C {devices/lab_pin.sym} 200 480 0 1 {name=p86 sig_type=std_logic lab=x_bop}
N 240 450 240 450 {lab=vbuf}
C {devices/lab_pin.sym} 240 450 0 0 {name=p87 sig_type=std_logic lab=vbuf}
N 240 480 240 480 {lab=vbuf}
C {devices/lab_pin.sym} 240 480 0 0 {name=p88 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 480 0 0 {name=xbxpn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 450 460 450 {lab=x_bon}
C {devices/lab_pin.sym} 460 450 0 0 {name=p89 sig_type=std_logic lab=x_bon}
N 420 480 420 480 {lab=x_bop}
C {devices/lab_pin.sym} 420 480 0 1 {name=p90 sig_type=std_logic lab=x_bop}
N 460 510 460 510 {lab=0}
C {devices/lab_pin.sym} 460 510 0 0 {name=p91 sig_type=std_logic lab=0}
N 460 480 460 480 {lab=0}
C {devices/lab_pin.sym} 460 480 0 0 {name=p92 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 480 0 0 {name=xbxnp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 510 680 510 {lab=x_bop}
C {devices/lab_pin.sym} 680 510 0 0 {name=p93 sig_type=std_logic lab=x_bop}
N 640 480 640 480 {lab=x_bon}
C {devices/lab_pin.sym} 640 480 0 1 {name=p94 sig_type=std_logic lab=x_bon}
N 680 450 680 450 {lab=vbuf}
C {devices/lab_pin.sym} 680 450 0 0 {name=p95 sig_type=std_logic lab=vbuf}
N 680 480 680 480 {lab=vbuf}
C {devices/lab_pin.sym} 680 480 0 0 {name=p96 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 480 0 0 {name=xbxnn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 450 900 450 {lab=x_bop}
C {devices/lab_pin.sym} 900 450 0 0 {name=p97 sig_type=std_logic lab=x_bop}
N 860 480 860 480 {lab=x_bon}
C {devices/lab_pin.sym} 860 480 0 1 {name=p98 sig_type=std_logic lab=x_bon}
N 900 510 900 510 {lab=0}
C {devices/lab_pin.sym} 900 510 0 0 {name=p99 sig_type=std_logic lab=0}
N 900 480 900 480 {lab=0}
C {devices/lab_pin.sym} 900 480 0 0 {name=p100 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 480 0 0 {name=xbopp
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 510 1120 510 {lab=ckn}
C {devices/lab_pin.sym} 1120 510 0 0 {name=p101 sig_type=std_logic lab=ckn}
N 1080 480 1080 480 {lab=ckp}
C {devices/lab_pin.sym} 1080 480 0 1 {name=p102 sig_type=std_logic lab=ckp}
N 1120 450 1120 450 {lab=vbuf}
C {devices/lab_pin.sym} 1120 450 0 0 {name=p103 sig_type=std_logic lab=vbuf}
N 1120 480 1120 480 {lab=vbuf}
C {devices/lab_pin.sym} 1120 480 0 0 {name=p104 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 600 0 0 {name=xbopn
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 570 20 570 {lab=ckn}
C {devices/lab_pin.sym} 20 570 0 0 {name=p105 sig_type=std_logic lab=ckn}
N -20 600 -20 600 {lab=ckp}
C {devices/lab_pin.sym} -20 600 0 1 {name=p106 sig_type=std_logic lab=ckp}
N 20 630 20 630 {lab=0}
C {devices/lab_pin.sym} 20 630 0 0 {name=p107 sig_type=std_logic lab=0}
N 20 600 20 600 {lab=0}
C {devices/lab_pin.sym} 20 600 0 0 {name=p108 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 600 0 0 {name=xbonp
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 630 240 630 {lab=ckp}
C {devices/lab_pin.sym} 240 630 0 0 {name=p109 sig_type=std_logic lab=ckp}
N 200 600 200 600 {lab=ckn}
C {devices/lab_pin.sym} 200 600 0 1 {name=p110 sig_type=std_logic lab=ckn}
N 240 570 240 570 {lab=vbuf}
C {devices/lab_pin.sym} 240 570 0 0 {name=p111 sig_type=std_logic lab=vbuf}
N 240 600 240 600 {lab=vbuf}
C {devices/lab_pin.sym} 240 600 0 0 {name=p112 sig_type=std_logic lab=vbuf}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 600 0 0 {name=xbonn
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 570 460 570 {lab=ckp}
C {devices/lab_pin.sym} 460 570 0 0 {name=p113 sig_type=std_logic lab=ckp}
N 420 600 420 600 {lab=ckn}
C {devices/lab_pin.sym} 420 600 0 1 {name=p114 sig_type=std_logic lab=ckn}
N 460 630 460 630 {lab=0}
C {devices/lab_pin.sym} 460 630 0 0 {name=p115 sig_type=std_logic lab=0}
N 460 600 460 600 {lab=0}
C {devices/lab_pin.sym} 460 600 0 0 {name=p116 sig_type=std_logic lab=0}
C {devices/res.sym} 660 600 0 0 {name=rlamp
value=666.7
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 570 660 570 {lab=vdv}
C {devices/lab_pin.sym} 660 570 0 0 {name=p117 sig_type=std_logic lab=vdv}
N 660 630 660 630 {lab=map}
C {devices/lab_pin.sym} 660 630 0 0 {name=p118 sig_type=std_logic lab=map}
C {devices/res.sym} 880 600 0 0 {name=rlamn
value=666.7
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 570 880 570 {lab=vdv}
C {devices/lab_pin.sym} 880 570 0 0 {name=p119 sig_type=std_logic lab=vdv}
N 880 630 880 630 {lab=man}
C {devices/lab_pin.sym} 880 630 0 0 {name=p120 sig_type=std_logic lab=man}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 600 0 0 {name=mam1
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 570 1120 570 {lab=man}
C {devices/lab_pin.sym} 1120 570 0 0 {name=p121 sig_type=std_logic lab=man}
N 1080 600 1080 600 {lab=qn}
C {devices/lab_pin.sym} 1080 600 0 1 {name=p122 sig_type=std_logic lab=qn}
N 1120 630 1120 630 {lab=s1am}
C {devices/lab_pin.sym} 1120 630 0 0 {name=p123 sig_type=std_logic lab=s1am}
N 1120 600 1120 600 {lab=0}
C {devices/lab_pin.sym} 1120 600 0 0 {name=p124 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 720 0 0 {name=mam2
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 690 20 690 {lab=map}
C {devices/lab_pin.sym} 20 690 0 0 {name=p125 sig_type=std_logic lab=map}
N -20 720 -20 720 {lab=qp}
C {devices/lab_pin.sym} -20 720 0 1 {name=p126 sig_type=std_logic lab=qp}
N 20 750 20 750 {lab=s1am}
C {devices/lab_pin.sym} 20 750 0 0 {name=p127 sig_type=std_logic lab=s1am}
N 20 720 20 720 {lab=0}
C {devices/lab_pin.sym} 20 720 0 0 {name=p128 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 720 0 0 {name=mam3
w=11.25u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 690 240 690 {lab=man}
C {devices/lab_pin.sym} 240 690 0 0 {name=p129 sig_type=std_logic lab=man}
N 200 720 200 720 {lab=map}
C {devices/lab_pin.sym} 200 720 0 1 {name=p130 sig_type=std_logic lab=map}
N 240 750 240 750 {lab=s2am}
C {devices/lab_pin.sym} 240 750 0 0 {name=p131 sig_type=std_logic lab=s2am}
N 240 720 240 720 {lab=0}
C {devices/lab_pin.sym} 240 720 0 0 {name=p132 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 720 0 0 {name=mam4
w=11.25u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 690 460 690 {lab=map}
C {devices/lab_pin.sym} 460 690 0 0 {name=p133 sig_type=std_logic lab=map}
N 420 720 420 720 {lab=man}
C {devices/lab_pin.sym} 420 720 0 1 {name=p134 sig_type=std_logic lab=man}
N 460 750 460 750 {lab=s2am}
C {devices/lab_pin.sym} 460 750 0 0 {name=p135 sig_type=std_logic lab=s2am}
N 460 720 460 720 {lab=0}
C {devices/lab_pin.sym} 460 720 0 0 {name=p136 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 720 0 0 {name=mam5
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 690 680 690 {lab=s1am}
C {devices/lab_pin.sym} 680 690 0 0 {name=p137 sig_type=std_logic lab=s1am}
N 640 720 640 720 {lab=ckp}
C {devices/lab_pin.sym} 640 720 0 1 {name=p138 sig_type=std_logic lab=ckp}
N 680 750 680 750 {lab=tam}
C {devices/lab_pin.sym} 680 750 0 0 {name=p139 sig_type=std_logic lab=tam}
N 680 720 680 720 {lab=0}
C {devices/lab_pin.sym} 680 720 0 0 {name=p140 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 720 0 0 {name=mam6
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 690 900 690 {lab=s2am}
C {devices/lab_pin.sym} 900 690 0 0 {name=p141 sig_type=std_logic lab=s2am}
N 860 720 860 720 {lab=ckn}
C {devices/lab_pin.sym} 860 720 0 1 {name=p142 sig_type=std_logic lab=ckn}
N 900 750 900 750 {lab=tam}
C {devices/lab_pin.sym} 900 750 0 0 {name=p143 sig_type=std_logic lab=tam}
N 900 720 900 720 {lab=0}
C {devices/lab_pin.sym} 900 720 0 0 {name=p144 sig_type=std_logic lab=0}
C {devices/res.sym} 1100 720 0 0 {name=rlasp
value=666.7
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 690 1100 690 {lab=vdv}
C {devices/lab_pin.sym} 1100 690 0 0 {name=p145 sig_type=std_logic lab=vdv}
N 1100 750 1100 750 {lab=qp}
C {devices/lab_pin.sym} 1100 750 0 0 {name=p146 sig_type=std_logic lab=qp}
C {devices/res.sym} 0 840 0 0 {name=rlasn
value=666.7
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 810 0 810 {lab=vdv}
C {devices/lab_pin.sym} 0 810 0 0 {name=p147 sig_type=std_logic lab=vdv}
N 0 870 0 870 {lab=qn}
C {devices/lab_pin.sym} 0 870 0 0 {name=p148 sig_type=std_logic lab=qn}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 840 0 0 {name=mas1
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 810 240 810 {lab=qn}
C {devices/lab_pin.sym} 240 810 0 0 {name=p149 sig_type=std_logic lab=qn}
N 200 840 200 840 {lab=map}
C {devices/lab_pin.sym} 200 840 0 1 {name=p150 sig_type=std_logic lab=map}
N 240 870 240 870 {lab=s1as}
C {devices/lab_pin.sym} 240 870 0 0 {name=p151 sig_type=std_logic lab=s1as}
N 240 840 240 840 {lab=0}
C {devices/lab_pin.sym} 240 840 0 0 {name=p152 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 840 0 0 {name=mas2
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 810 460 810 {lab=qp}
C {devices/lab_pin.sym} 460 810 0 0 {name=p153 sig_type=std_logic lab=qp}
N 420 840 420 840 {lab=man}
C {devices/lab_pin.sym} 420 840 0 1 {name=p154 sig_type=std_logic lab=man}
N 460 870 460 870 {lab=s1as}
C {devices/lab_pin.sym} 460 870 0 0 {name=p155 sig_type=std_logic lab=s1as}
N 460 840 460 840 {lab=0}
C {devices/lab_pin.sym} 460 840 0 0 {name=p156 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 840 0 0 {name=mas3
w=11.25u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 810 680 810 {lab=qn}
C {devices/lab_pin.sym} 680 810 0 0 {name=p157 sig_type=std_logic lab=qn}
N 640 840 640 840 {lab=qp}
C {devices/lab_pin.sym} 640 840 0 1 {name=p158 sig_type=std_logic lab=qp}
N 680 870 680 870 {lab=s2as}
C {devices/lab_pin.sym} 680 870 0 0 {name=p159 sig_type=std_logic lab=s2as}
N 680 840 680 840 {lab=0}
C {devices/lab_pin.sym} 680 840 0 0 {name=p160 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 840 0 0 {name=mas4
w=11.25u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 810 900 810 {lab=qp}
C {devices/lab_pin.sym} 900 810 0 0 {name=p161 sig_type=std_logic lab=qp}
N 860 840 860 840 {lab=qn}
C {devices/lab_pin.sym} 860 840 0 1 {name=p162 sig_type=std_logic lab=qn}
N 900 870 900 870 {lab=s2as}
C {devices/lab_pin.sym} 900 870 0 0 {name=p163 sig_type=std_logic lab=s2as}
N 900 840 900 840 {lab=0}
C {devices/lab_pin.sym} 900 840 0 0 {name=p164 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 840 0 0 {name=mas5
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 810 1120 810 {lab=s1as}
C {devices/lab_pin.sym} 1120 810 0 0 {name=p165 sig_type=std_logic lab=s1as}
N 1080 840 1080 840 {lab=ckn}
C {devices/lab_pin.sym} 1080 840 0 1 {name=p166 sig_type=std_logic lab=ckn}
N 1120 870 1120 870 {lab=tas}
C {devices/lab_pin.sym} 1120 870 0 0 {name=p167 sig_type=std_logic lab=tas}
N 1120 840 1120 840 {lab=0}
C {devices/lab_pin.sym} 1120 840 0 0 {name=p168 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 960 0 0 {name=mas6
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 930 20 930 {lab=s2as}
C {devices/lab_pin.sym} 20 930 0 0 {name=p169 sig_type=std_logic lab=s2as}
N -20 960 -20 960 {lab=ckp}
C {devices/lab_pin.sym} -20 960 0 1 {name=p170 sig_type=std_logic lab=ckp}
N 20 990 20 990 {lab=tas}
C {devices/lab_pin.sym} 20 990 0 0 {name=p171 sig_type=std_logic lab=tas}
N 20 960 20 960 {lab=0}
C {devices/lab_pin.sym} 20 960 0 0 {name=p172 sig_type=std_logic lab=0}
C {devices/res.sym} 220 960 0 0 {name=rlu1p
value=1100.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 930 220 930 {lab=vdv}
C {devices/lab_pin.sym} 220 930 0 0 {name=p173 sig_type=std_logic lab=vdv}
N 220 990 220 990 {lab=u1p}
C {devices/lab_pin.sym} 220 990 0 0 {name=p174 sig_type=std_logic lab=u1p}
C {devices/res.sym} 440 960 0 0 {name=rlu1n
value=1100.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 930 440 930 {lab=vdv}
C {devices/lab_pin.sym} 440 930 0 0 {name=p175 sig_type=std_logic lab=vdv}
N 440 990 440 990 {lab=u1n}
C {devices/lab_pin.sym} 440 990 0 0 {name=p176 sig_type=std_logic lab=u1n}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 960 0 0 {name=mu11
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 930 680 930 {lab=u1n}
C {devices/lab_pin.sym} 680 930 0 0 {name=p177 sig_type=std_logic lab=u1n}
N 640 960 640 960 {lab=qp}
C {devices/lab_pin.sym} 640 960 0 1 {name=p178 sig_type=std_logic lab=qp}
N 680 990 680 990 {lab=tu1}
C {devices/lab_pin.sym} 680 990 0 0 {name=p179 sig_type=std_logic lab=tu1}
N 680 960 680 960 {lab=0}
C {devices/lab_pin.sym} 680 960 0 0 {name=p180 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 960 0 0 {name=mu12
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 930 900 930 {lab=u1p}
C {devices/lab_pin.sym} 900 930 0 0 {name=p181 sig_type=std_logic lab=u1p}
N 860 960 860 960 {lab=qn}
C {devices/lab_pin.sym} 860 960 0 1 {name=p182 sig_type=std_logic lab=qn}
N 900 990 900 990 {lab=tu1}
C {devices/lab_pin.sym} 900 990 0 0 {name=p183 sig_type=std_logic lab=tu1}
N 900 960 900 960 {lab=0}
C {devices/lab_pin.sym} 900 960 0 0 {name=p184 sig_type=std_logic lab=0}
C {devices/res.sym} 1100 960 0 0 {name=rlbmp
value=1000.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 1100 930 1100 930 {lab=vdv}
C {devices/lab_pin.sym} 1100 930 0 0 {name=p185 sig_type=std_logic lab=vdv}
N 1100 990 1100 990 {lab=mbp}
C {devices/lab_pin.sym} 1100 990 0 0 {name=p186 sig_type=std_logic lab=mbp}
C {devices/res.sym} 0 1080 0 0 {name=rlbmn
value=1000.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 1050 0 1050 {lab=vdv}
C {devices/lab_pin.sym} 0 1050 0 0 {name=p187 sig_type=std_logic lab=vdv}
N 0 1110 0 1110 {lab=mbn}
C {devices/lab_pin.sym} 0 1110 0 0 {name=p188 sig_type=std_logic lab=mbn}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1080 0 0 {name=mbm1
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1050 240 1050 {lab=mbn}
C {devices/lab_pin.sym} 240 1050 0 0 {name=p189 sig_type=std_logic lab=mbn}
N 200 1080 200 1080 {lab=qbn}
C {devices/lab_pin.sym} 200 1080 0 1 {name=p190 sig_type=std_logic lab=qbn}
N 240 1110 240 1110 {lab=s1bm}
C {devices/lab_pin.sym} 240 1110 0 0 {name=p191 sig_type=std_logic lab=s1bm}
N 240 1080 240 1080 {lab=0}
C {devices/lab_pin.sym} 240 1080 0 0 {name=p192 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1080 0 0 {name=mbm2
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1050 460 1050 {lab=mbp}
C {devices/lab_pin.sym} 460 1050 0 0 {name=p193 sig_type=std_logic lab=mbp}
N 420 1080 420 1080 {lab=qbp}
C {devices/lab_pin.sym} 420 1080 0 1 {name=p194 sig_type=std_logic lab=qbp}
N 460 1110 460 1110 {lab=s1bm}
C {devices/lab_pin.sym} 460 1110 0 0 {name=p195 sig_type=std_logic lab=s1bm}
N 460 1080 460 1080 {lab=0}
C {devices/lab_pin.sym} 460 1080 0 0 {name=p196 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 1080 0 0 {name=mbm3
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 1050 680 1050 {lab=mbn}
C {devices/lab_pin.sym} 680 1050 0 0 {name=p197 sig_type=std_logic lab=mbn}
N 640 1080 640 1080 {lab=mbp}
C {devices/lab_pin.sym} 640 1080 0 1 {name=p198 sig_type=std_logic lab=mbp}
N 680 1110 680 1110 {lab=s2bm}
C {devices/lab_pin.sym} 680 1110 0 0 {name=p199 sig_type=std_logic lab=s2bm}
N 680 1080 680 1080 {lab=0}
C {devices/lab_pin.sym} 680 1080 0 0 {name=p200 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1080 0 0 {name=mbm4
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1050 900 1050 {lab=mbp}
C {devices/lab_pin.sym} 900 1050 0 0 {name=p201 sig_type=std_logic lab=mbp}
N 860 1080 860 1080 {lab=mbn}
C {devices/lab_pin.sym} 860 1080 0 1 {name=p202 sig_type=std_logic lab=mbn}
N 900 1110 900 1110 {lab=s2bm}
C {devices/lab_pin.sym} 900 1110 0 0 {name=p203 sig_type=std_logic lab=s2bm}
N 900 1080 900 1080 {lab=0}
C {devices/lab_pin.sym} 900 1080 0 0 {name=p204 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1080 0 0 {name=mbm5
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1050 1120 1050 {lab=s1bm}
C {devices/lab_pin.sym} 1120 1050 0 0 {name=p205 sig_type=std_logic lab=s1bm}
N 1080 1080 1080 1080 {lab=u1p}
C {devices/lab_pin.sym} 1080 1080 0 1 {name=p206 sig_type=std_logic lab=u1p}
N 1120 1110 1120 1110 {lab=tbm}
C {devices/lab_pin.sym} 1120 1110 0 0 {name=p207 sig_type=std_logic lab=tbm}
N 1120 1080 1120 1080 {lab=0}
C {devices/lab_pin.sym} 1120 1080 0 0 {name=p208 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1200 0 0 {name=mbm6
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1170 20 1170 {lab=s2bm}
C {devices/lab_pin.sym} 20 1170 0 0 {name=p209 sig_type=std_logic lab=s2bm}
N -20 1200 -20 1200 {lab=u1n}
C {devices/lab_pin.sym} -20 1200 0 1 {name=p210 sig_type=std_logic lab=u1n}
N 20 1230 20 1230 {lab=tbm}
C {devices/lab_pin.sym} 20 1230 0 0 {name=p211 sig_type=std_logic lab=tbm}
N 20 1200 20 1200 {lab=0}
C {devices/lab_pin.sym} 20 1200 0 0 {name=p212 sig_type=std_logic lab=0}
C {devices/res.sym} 220 1200 0 0 {name=rlbsp
value=1000.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 1170 220 1170 {lab=vdv}
C {devices/lab_pin.sym} 220 1170 0 0 {name=p213 sig_type=std_logic lab=vdv}
N 220 1230 220 1230 {lab=qbp}
C {devices/lab_pin.sym} 220 1230 0 0 {name=p214 sig_type=std_logic lab=qbp}
C {devices/res.sym} 440 1200 0 0 {name=rlbsn
value=1000.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 1170 440 1170 {lab=vdv}
C {devices/lab_pin.sym} 440 1170 0 0 {name=p215 sig_type=std_logic lab=vdv}
N 440 1230 440 1230 {lab=qbn}
C {devices/lab_pin.sym} 440 1230 0 0 {name=p216 sig_type=std_logic lab=qbn}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 1200 0 0 {name=mbs1
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 1170 680 1170 {lab=qbn}
C {devices/lab_pin.sym} 680 1170 0 0 {name=p217 sig_type=std_logic lab=qbn}
N 640 1200 640 1200 {lab=mbp}
C {devices/lab_pin.sym} 640 1200 0 1 {name=p218 sig_type=std_logic lab=mbp}
N 680 1230 680 1230 {lab=s1bs}
C {devices/lab_pin.sym} 680 1230 0 0 {name=p219 sig_type=std_logic lab=s1bs}
N 680 1200 680 1200 {lab=0}
C {devices/lab_pin.sym} 680 1200 0 0 {name=p220 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1200 0 0 {name=mbs2
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1170 900 1170 {lab=qbp}
C {devices/lab_pin.sym} 900 1170 0 0 {name=p221 sig_type=std_logic lab=qbp}
N 860 1200 860 1200 {lab=mbn}
C {devices/lab_pin.sym} 860 1200 0 1 {name=p222 sig_type=std_logic lab=mbn}
N 900 1230 900 1230 {lab=s1bs}
C {devices/lab_pin.sym} 900 1230 0 0 {name=p223 sig_type=std_logic lab=s1bs}
N 900 1200 900 1200 {lab=0}
C {devices/lab_pin.sym} 900 1200 0 0 {name=p224 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1200 0 0 {name=mbs3
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1170 1120 1170 {lab=qbn}
C {devices/lab_pin.sym} 1120 1170 0 0 {name=p225 sig_type=std_logic lab=qbn}
N 1080 1200 1080 1200 {lab=qbp}
C {devices/lab_pin.sym} 1080 1200 0 1 {name=p226 sig_type=std_logic lab=qbp}
N 1120 1230 1120 1230 {lab=s2bs}
C {devices/lab_pin.sym} 1120 1230 0 0 {name=p227 sig_type=std_logic lab=s2bs}
N 1120 1200 1120 1200 {lab=0}
C {devices/lab_pin.sym} 1120 1200 0 0 {name=p228 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1320 0 0 {name=mbs4
w=7.50u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1290 20 1290 {lab=qbp}
C {devices/lab_pin.sym} 20 1290 0 0 {name=p229 sig_type=std_logic lab=qbp}
N -20 1320 -20 1320 {lab=qbn}
C {devices/lab_pin.sym} -20 1320 0 1 {name=p230 sig_type=std_logic lab=qbn}
N 20 1350 20 1350 {lab=s2bs}
C {devices/lab_pin.sym} 20 1350 0 0 {name=p231 sig_type=std_logic lab=s2bs}
N 20 1320 20 1320 {lab=0}
C {devices/lab_pin.sym} 20 1320 0 0 {name=p232 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1320 0 0 {name=mbs5
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1290 240 1290 {lab=s1bs}
C {devices/lab_pin.sym} 240 1290 0 0 {name=p233 sig_type=std_logic lab=s1bs}
N 200 1320 200 1320 {lab=u1n}
C {devices/lab_pin.sym} 200 1320 0 1 {name=p234 sig_type=std_logic lab=u1n}
N 240 1350 240 1350 {lab=tbs}
C {devices/lab_pin.sym} 240 1350 0 0 {name=p235 sig_type=std_logic lab=tbs}
N 240 1320 240 1320 {lab=0}
C {devices/lab_pin.sym} 240 1320 0 0 {name=p236 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1320 0 0 {name=mbs6
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1290 460 1290 {lab=s2bs}
C {devices/lab_pin.sym} 460 1290 0 0 {name=p237 sig_type=std_logic lab=s2bs}
N 420 1320 420 1320 {lab=u1p}
C {devices/lab_pin.sym} 420 1320 0 1 {name=p238 sig_type=std_logic lab=u1p}
N 460 1350 460 1350 {lab=tbs}
C {devices/lab_pin.sym} 460 1350 0 0 {name=p239 sig_type=std_logic lab=tbs}
N 460 1320 460 1320 {lab=0}
C {devices/lab_pin.sym} 460 1320 0 0 {name=p240 sig_type=std_logic lab=0}
C {devices/res.sym} 660 1320 0 0 {name=rlu2p
value=1100.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 1290 660 1290 {lab=vdv}
C {devices/lab_pin.sym} 660 1290 0 0 {name=p241 sig_type=std_logic lab=vdv}
N 660 1350 660 1350 {lab=u2p}
C {devices/lab_pin.sym} 660 1350 0 0 {name=p242 sig_type=std_logic lab=u2p}
C {devices/res.sym} 880 1320 0 0 {name=rlu2n
value=1100.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 1290 880 1290 {lab=vdv}
C {devices/lab_pin.sym} 880 1290 0 0 {name=p243 sig_type=std_logic lab=vdv}
N 880 1350 880 1350 {lab=u2n}
C {devices/lab_pin.sym} 880 1350 0 0 {name=p244 sig_type=std_logic lab=u2n}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1320 0 0 {name=mu21
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1290 1120 1290 {lab=u2n}
C {devices/lab_pin.sym} 1120 1290 0 0 {name=p245 sig_type=std_logic lab=u2n}
N 1080 1320 1080 1320 {lab=qbp}
C {devices/lab_pin.sym} 1080 1320 0 1 {name=p246 sig_type=std_logic lab=qbp}
N 1120 1350 1120 1350 {lab=tu2}
C {devices/lab_pin.sym} 1120 1350 0 0 {name=p247 sig_type=std_logic lab=tu2}
N 1120 1320 1120 1320 {lab=0}
C {devices/lab_pin.sym} 1120 1320 0 0 {name=p248 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1440 0 0 {name=mu22
w=5.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1410 20 1410 {lab=u2p}
C {devices/lab_pin.sym} 20 1410 0 0 {name=p249 sig_type=std_logic lab=u2p}
N -20 1440 -20 1440 {lab=qbn}
C {devices/lab_pin.sym} -20 1440 0 1 {name=p250 sig_type=std_logic lab=qbn}
N 20 1470 20 1470 {lab=tu2}
C {devices/lab_pin.sym} 20 1470 0 0 {name=p251 sig_type=std_logic lab=tu2}
N 20 1440 20 1440 {lab=0}
C {devices/lab_pin.sym} 20 1440 0 0 {name=p252 sig_type=std_logic lab=0}
C {devices/res.sym} 220 1440 0 0 {name=rlcmp
value=1250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 220 1410 220 1410 {lab=vdv}
C {devices/lab_pin.sym} 220 1410 0 0 {name=p253 sig_type=std_logic lab=vdv}
N 220 1470 220 1470 {lab=mcp}
C {devices/lab_pin.sym} 220 1470 0 0 {name=p254 sig_type=std_logic lab=mcp}
C {devices/res.sym} 440 1440 0 0 {name=rlcmn
value=1250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 440 1410 440 1410 {lab=vdv}
C {devices/lab_pin.sym} 440 1410 0 0 {name=p255 sig_type=std_logic lab=vdv}
N 440 1470 440 1470 {lab=mcn}
C {devices/lab_pin.sym} 440 1470 0 0 {name=p256 sig_type=std_logic lab=mcn}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 1440 0 0 {name=mcm1
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 1410 680 1410 {lab=mcn}
C {devices/lab_pin.sym} 680 1410 0 0 {name=p257 sig_type=std_logic lab=mcn}
N 640 1440 640 1440 {lab=qcn}
C {devices/lab_pin.sym} 640 1440 0 1 {name=p258 sig_type=std_logic lab=qcn}
N 680 1470 680 1470 {lab=s1cm}
C {devices/lab_pin.sym} 680 1470 0 0 {name=p259 sig_type=std_logic lab=s1cm}
N 680 1440 680 1440 {lab=0}
C {devices/lab_pin.sym} 680 1440 0 0 {name=p260 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1440 0 0 {name=mcm2
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1410 900 1410 {lab=mcp}
C {devices/lab_pin.sym} 900 1410 0 0 {name=p261 sig_type=std_logic lab=mcp}
N 860 1440 860 1440 {lab=qcp}
C {devices/lab_pin.sym} 860 1440 0 1 {name=p262 sig_type=std_logic lab=qcp}
N 900 1470 900 1470 {lab=s1cm}
C {devices/lab_pin.sym} 900 1470 0 0 {name=p263 sig_type=std_logic lab=s1cm}
N 900 1440 900 1440 {lab=0}
C {devices/lab_pin.sym} 900 1440 0 0 {name=p264 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1440 0 0 {name=mcm3
w=6.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1410 1120 1410 {lab=mcn}
C {devices/lab_pin.sym} 1120 1410 0 0 {name=p265 sig_type=std_logic lab=mcn}
N 1080 1440 1080 1440 {lab=mcp}
C {devices/lab_pin.sym} 1080 1440 0 1 {name=p266 sig_type=std_logic lab=mcp}
N 1120 1470 1120 1470 {lab=s2cm}
C {devices/lab_pin.sym} 1120 1470 0 0 {name=p267 sig_type=std_logic lab=s2cm}
N 1120 1440 1120 1440 {lab=0}
C {devices/lab_pin.sym} 1120 1440 0 0 {name=p268 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1560 0 0 {name=mcm4
w=6.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1530 20 1530 {lab=mcp}
C {devices/lab_pin.sym} 20 1530 0 0 {name=p269 sig_type=std_logic lab=mcp}
N -20 1560 -20 1560 {lab=mcn}
C {devices/lab_pin.sym} -20 1560 0 1 {name=p270 sig_type=std_logic lab=mcn}
N 20 1590 20 1590 {lab=s2cm}
C {devices/lab_pin.sym} 20 1590 0 0 {name=p271 sig_type=std_logic lab=s2cm}
N 20 1560 20 1560 {lab=0}
C {devices/lab_pin.sym} 20 1560 0 0 {name=p272 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1560 0 0 {name=mcm5
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1530 240 1530 {lab=s1cm}
C {devices/lab_pin.sym} 240 1530 0 0 {name=p273 sig_type=std_logic lab=s1cm}
N 200 1560 200 1560 {lab=u2p}
C {devices/lab_pin.sym} 200 1560 0 1 {name=p274 sig_type=std_logic lab=u2p}
N 240 1590 240 1590 {lab=tcm}
C {devices/lab_pin.sym} 240 1590 0 0 {name=p275 sig_type=std_logic lab=tcm}
N 240 1560 240 1560 {lab=0}
C {devices/lab_pin.sym} 240 1560 0 0 {name=p276 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1560 0 0 {name=mcm6
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1530 460 1530 {lab=s2cm}
C {devices/lab_pin.sym} 460 1530 0 0 {name=p277 sig_type=std_logic lab=s2cm}
N 420 1560 420 1560 {lab=u2n}
C {devices/lab_pin.sym} 420 1560 0 1 {name=p278 sig_type=std_logic lab=u2n}
N 460 1590 460 1590 {lab=tcm}
C {devices/lab_pin.sym} 460 1590 0 0 {name=p279 sig_type=std_logic lab=tcm}
N 460 1560 460 1560 {lab=0}
C {devices/lab_pin.sym} 460 1560 0 0 {name=p280 sig_type=std_logic lab=0}
C {devices/res.sym} 660 1560 0 0 {name=rlcsp
value=1250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 660 1530 660 1530 {lab=vdv}
C {devices/lab_pin.sym} 660 1530 0 0 {name=p281 sig_type=std_logic lab=vdv}
N 660 1590 660 1590 {lab=qcp}
C {devices/lab_pin.sym} 660 1590 0 0 {name=p282 sig_type=std_logic lab=qcp}
C {devices/res.sym} 880 1560 0 0 {name=rlcsn
value=1250.0
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 1530 880 1530 {lab=vdv}
C {devices/lab_pin.sym} 880 1530 0 0 {name=p283 sig_type=std_logic lab=vdv}
N 880 1590 880 1590 {lab=qcn}
C {devices/lab_pin.sym} 880 1590 0 0 {name=p284 sig_type=std_logic lab=qcn}
C {sg13g2_pr/sg13_lv_nmos.sym} 1100 1560 0 0 {name=mcs1
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 1120 1530 1120 1530 {lab=qcn}
C {devices/lab_pin.sym} 1120 1530 0 0 {name=p285 sig_type=std_logic lab=qcn}
N 1080 1560 1080 1560 {lab=mcp}
C {devices/lab_pin.sym} 1080 1560 0 1 {name=p286 sig_type=std_logic lab=mcp}
N 1120 1590 1120 1590 {lab=s1cs}
C {devices/lab_pin.sym} 1120 1590 0 0 {name=p287 sig_type=std_logic lab=s1cs}
N 1120 1560 1120 1560 {lab=0}
C {devices/lab_pin.sym} 1120 1560 0 0 {name=p288 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1680 0 0 {name=mcs2
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1650 20 1650 {lab=qcp}
C {devices/lab_pin.sym} 20 1650 0 0 {name=p289 sig_type=std_logic lab=qcp}
N -20 1680 -20 1680 {lab=mcn}
C {devices/lab_pin.sym} -20 1680 0 1 {name=p290 sig_type=std_logic lab=mcn}
N 20 1710 20 1710 {lab=s1cs}
C {devices/lab_pin.sym} 20 1710 0 0 {name=p291 sig_type=std_logic lab=s1cs}
N 20 1680 20 1680 {lab=0}
C {devices/lab_pin.sym} 20 1680 0 0 {name=p292 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 220 1680 0 0 {name=mcs3
w=6.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 240 1650 240 1650 {lab=qcn}
C {devices/lab_pin.sym} 240 1650 0 0 {name=p293 sig_type=std_logic lab=qcn}
N 200 1680 200 1680 {lab=qcp}
C {devices/lab_pin.sym} 200 1680 0 1 {name=p294 sig_type=std_logic lab=qcp}
N 240 1710 240 1710 {lab=s2cs}
C {devices/lab_pin.sym} 240 1710 0 0 {name=p295 sig_type=std_logic lab=s2cs}
N 240 1680 240 1680 {lab=0}
C {devices/lab_pin.sym} 240 1680 0 0 {name=p296 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1680 0 0 {name=mcs4
w=6.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1650 460 1650 {lab=qcp}
C {devices/lab_pin.sym} 460 1650 0 0 {name=p297 sig_type=std_logic lab=qcp}
N 420 1680 420 1680 {lab=qcn}
C {devices/lab_pin.sym} 420 1680 0 1 {name=p298 sig_type=std_logic lab=qcn}
N 460 1710 460 1710 {lab=s2cs}
C {devices/lab_pin.sym} 460 1710 0 0 {name=p299 sig_type=std_logic lab=s2cs}
N 460 1680 460 1680 {lab=0}
C {devices/lab_pin.sym} 460 1680 0 0 {name=p300 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 660 1680 0 0 {name=mcs5
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 680 1650 680 1650 {lab=s1cs}
C {devices/lab_pin.sym} 680 1650 0 0 {name=p301 sig_type=std_logic lab=s1cs}
N 640 1680 640 1680 {lab=u2n}
C {devices/lab_pin.sym} 640 1680 0 1 {name=p302 sig_type=std_logic lab=u2n}
N 680 1710 680 1710 {lab=tcs}
C {devices/lab_pin.sym} 680 1710 0 0 {name=p303 sig_type=std_logic lab=tcs}
N 680 1680 680 1680 {lab=0}
C {devices/lab_pin.sym} 680 1680 0 0 {name=p304 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1680 0 0 {name=mcs6
w=4.00u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1650 900 1650 {lab=s2cs}
C {devices/lab_pin.sym} 900 1650 0 0 {name=p305 sig_type=std_logic lab=s2cs}
N 860 1680 860 1680 {lab=u2p}
C {devices/lab_pin.sym} 860 1680 0 1 {name=p306 sig_type=std_logic lab=u2p}
N 900 1710 900 1710 {lab=tcs}
C {devices/lab_pin.sym} 900 1710 0 0 {name=p307 sig_type=std_logic lab=tcs}
N 900 1680 900 1680 {lab=0}
C {devices/lab_pin.sym} 900 1680 0 0 {name=p308 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 1680 0 0 {name=ccaip
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 1650 1100 1650 {lab=qcp}
C {devices/lab_pin.sym} 1100 1650 0 0 {name=p309 sig_type=std_logic lab=qcp}
N 1100 1710 1100 1710 {lab=x_ciip}
C {devices/lab_pin.sym} 1100 1710 0 0 {name=p310 sig_type=std_logic lab=x_ciip}
C {devices/res.sym} 0 1800 0 0 {name=rcaip
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 1770 0 1770 {lab=x_ciip}
C {devices/lab_pin.sym} 0 1770 0 0 {name=p311 sig_type=std_logic lab=x_ciip}
N 0 1830 0 1830 {lab=x_o2ip}
C {devices/lab_pin.sym} 0 1830 0 0 {name=p312 sig_type=std_logic lab=x_o2ip}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 1800 0 0 {name=xcaipp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 1830 240 1830 {lab=x_o2ip}
C {devices/lab_pin.sym} 240 1830 0 0 {name=p313 sig_type=std_logic lab=x_o2ip}
N 200 1800 200 1800 {lab=x_ciip}
C {devices/lab_pin.sym} 200 1800 0 1 {name=p314 sig_type=std_logic lab=x_ciip}
N 240 1770 240 1770 {lab=vcv}
C {devices/lab_pin.sym} 240 1770 0 0 {name=p315 sig_type=std_logic lab=vcv}
N 240 1800 240 1800 {lab=vcv}
C {devices/lab_pin.sym} 240 1800 0 0 {name=p316 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1800 0 0 {name=xcaipn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1770 460 1770 {lab=x_o2ip}
C {devices/lab_pin.sym} 460 1770 0 0 {name=p317 sig_type=std_logic lab=x_o2ip}
N 420 1800 420 1800 {lab=x_ciip}
C {devices/lab_pin.sym} 420 1800 0 1 {name=p318 sig_type=std_logic lab=x_ciip}
N 460 1830 460 1830 {lab=0}
C {devices/lab_pin.sym} 460 1830 0 0 {name=p319 sig_type=std_logic lab=0}
N 460 1800 460 1800 {lab=0}
C {devices/lab_pin.sym} 460 1800 0 0 {name=p320 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 1800 0 0 {name=ccain
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 1770 660 1770 {lab=qcn}
C {devices/lab_pin.sym} 660 1770 0 0 {name=p321 sig_type=std_logic lab=qcn}
N 660 1830 660 1830 {lab=x_ciin}
C {devices/lab_pin.sym} 660 1830 0 0 {name=p322 sig_type=std_logic lab=x_ciin}
C {devices/res.sym} 880 1800 0 0 {name=rcain
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 1770 880 1770 {lab=x_ciin}
C {devices/lab_pin.sym} 880 1770 0 0 {name=p323 sig_type=std_logic lab=x_ciin}
N 880 1830 880 1830 {lab=x_o2in}
C {devices/lab_pin.sym} 880 1830 0 0 {name=p324 sig_type=std_logic lab=x_o2in}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 1800 0 0 {name=xcainp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 1830 1120 1830 {lab=x_o2in}
C {devices/lab_pin.sym} 1120 1830 0 0 {name=p325 sig_type=std_logic lab=x_o2in}
N 1080 1800 1080 1800 {lab=x_ciin}
C {devices/lab_pin.sym} 1080 1800 0 1 {name=p326 sig_type=std_logic lab=x_ciin}
N 1120 1770 1120 1770 {lab=vcv}
C {devices/lab_pin.sym} 1120 1770 0 0 {name=p327 sig_type=std_logic lab=vcv}
N 1120 1800 1120 1800 {lab=vcv}
C {devices/lab_pin.sym} 1120 1800 0 0 {name=p328 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 1920 0 0 {name=xcainn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 1890 20 1890 {lab=x_o2in}
C {devices/lab_pin.sym} 20 1890 0 0 {name=p329 sig_type=std_logic lab=x_o2in}
N -20 1920 -20 1920 {lab=x_ciin}
C {devices/lab_pin.sym} -20 1920 0 1 {name=p330 sig_type=std_logic lab=x_ciin}
N 20 1950 20 1950 {lab=0}
C {devices/lab_pin.sym} 20 1950 0 0 {name=p331 sig_type=std_logic lab=0}
N 20 1920 20 1920 {lab=0}
C {devices/lab_pin.sym} 20 1920 0 0 {name=p332 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 1920 0 0 {name=xcxipp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 1950 240 1950 {lab=x_o2in}
C {devices/lab_pin.sym} 240 1950 0 0 {name=p333 sig_type=std_logic lab=x_o2in}
N 200 1920 200 1920 {lab=x_o2ip}
C {devices/lab_pin.sym} 200 1920 0 1 {name=p334 sig_type=std_logic lab=x_o2ip}
N 240 1890 240 1890 {lab=vcv}
C {devices/lab_pin.sym} 240 1890 0 0 {name=p335 sig_type=std_logic lab=vcv}
N 240 1920 240 1920 {lab=vcv}
C {devices/lab_pin.sym} 240 1920 0 0 {name=p336 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 1920 0 0 {name=xcxipn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 1890 460 1890 {lab=x_o2in}
C {devices/lab_pin.sym} 460 1890 0 0 {name=p337 sig_type=std_logic lab=x_o2in}
N 420 1920 420 1920 {lab=x_o2ip}
C {devices/lab_pin.sym} 420 1920 0 1 {name=p338 sig_type=std_logic lab=x_o2ip}
N 460 1950 460 1950 {lab=0}
C {devices/lab_pin.sym} 460 1950 0 0 {name=p339 sig_type=std_logic lab=0}
N 460 1920 460 1920 {lab=0}
C {devices/lab_pin.sym} 460 1920 0 0 {name=p340 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 1920 0 0 {name=xcxinp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 1950 680 1950 {lab=x_o2ip}
C {devices/lab_pin.sym} 680 1950 0 0 {name=p341 sig_type=std_logic lab=x_o2ip}
N 640 1920 640 1920 {lab=x_o2in}
C {devices/lab_pin.sym} 640 1920 0 1 {name=p342 sig_type=std_logic lab=x_o2in}
N 680 1890 680 1890 {lab=vcv}
C {devices/lab_pin.sym} 680 1890 0 0 {name=p343 sig_type=std_logic lab=vcv}
N 680 1920 680 1920 {lab=vcv}
C {devices/lab_pin.sym} 680 1920 0 0 {name=p344 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 1920 0 0 {name=xcxinn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 1890 900 1890 {lab=x_o2ip}
C {devices/lab_pin.sym} 900 1890 0 0 {name=p345 sig_type=std_logic lab=x_o2ip}
N 860 1920 860 1920 {lab=x_o2in}
C {devices/lab_pin.sym} 860 1920 0 1 {name=p346 sig_type=std_logic lab=x_o2in}
N 900 1950 900 1950 {lab=0}
C {devices/lab_pin.sym} 900 1950 0 0 {name=p347 sig_type=std_logic lab=0}
N 900 1920 900 1920 {lab=0}
C {devices/lab_pin.sym} 900 1920 0 0 {name=p348 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 1920 0 0 {name=ccbi
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 1890 1100 1890 {lab=x_o2ip}
C {devices/lab_pin.sym} 1100 1890 0 0 {name=p349 sig_type=std_logic lab=x_o2ip}
N 1100 1950 1100 1950 {lab=x_cbii}
C {devices/lab_pin.sym} 1100 1950 0 0 {name=p350 sig_type=std_logic lab=x_cbii}
C {devices/res.sym} 0 2040 0 0 {name=rcbi
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2010 0 2010 {lab=x_cbii}
C {devices/lab_pin.sym} 0 2010 0 0 {name=p351 sig_type=std_logic lab=x_cbii}
N 0 2070 0 2070 {lab=x_cyi}
C {devices/lab_pin.sym} 0 2070 0 0 {name=p352 sig_type=std_logic lab=x_cyi}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2040 0 0 {name=xcbip
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2070 240 2070 {lab=x_cyi}
C {devices/lab_pin.sym} 240 2070 0 0 {name=p353 sig_type=std_logic lab=x_cyi}
N 200 2040 200 2040 {lab=x_cbii}
C {devices/lab_pin.sym} 200 2040 0 1 {name=p354 sig_type=std_logic lab=x_cbii}
N 240 2010 240 2010 {lab=vcv}
C {devices/lab_pin.sym} 240 2010 0 0 {name=p355 sig_type=std_logic lab=vcv}
N 240 2040 240 2040 {lab=vcv}
C {devices/lab_pin.sym} 240 2040 0 0 {name=p356 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2040 0 0 {name=xcbin
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2010 460 2010 {lab=x_cyi}
C {devices/lab_pin.sym} 460 2010 0 0 {name=p357 sig_type=std_logic lab=x_cyi}
N 420 2040 420 2040 {lab=x_cbii}
C {devices/lab_pin.sym} 420 2040 0 1 {name=p358 sig_type=std_logic lab=x_cbii}
N 460 2070 460 2070 {lab=0}
C {devices/lab_pin.sym} 460 2070 0 0 {name=p359 sig_type=std_logic lab=0}
N 460 2040 460 2040 {lab=0}
C {devices/lab_pin.sym} 460 2040 0 0 {name=p360 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 2040 0 0 {name=xcvip
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 2070 680 2070 {lab=x_p0}
C {devices/lab_pin.sym} 680 2070 0 0 {name=p361 sig_type=std_logic lab=x_p0}
N 640 2040 640 2040 {lab=x_cyi}
C {devices/lab_pin.sym} 640 2040 0 1 {name=p362 sig_type=std_logic lab=x_cyi}
N 680 2010 680 2010 {lab=vcv}
C {devices/lab_pin.sym} 680 2010 0 0 {name=p363 sig_type=std_logic lab=vcv}
N 680 2040 680 2040 {lab=vcv}
C {devices/lab_pin.sym} 680 2040 0 0 {name=p364 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 2040 0 0 {name=xcvin
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2010 900 2010 {lab=x_p0}
C {devices/lab_pin.sym} 900 2010 0 0 {name=p365 sig_type=std_logic lab=x_p0}
N 860 2040 860 2040 {lab=x_cyi}
C {devices/lab_pin.sym} 860 2040 0 1 {name=p366 sig_type=std_logic lab=x_cyi}
N 900 2070 900 2070 {lab=0}
C {devices/lab_pin.sym} 900 2070 0 0 {name=p367 sig_type=std_logic lab=0}
N 900 2040 900 2040 {lab=0}
C {devices/lab_pin.sym} 900 2040 0 0 {name=p368 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 2040 0 0 {name=ccaibp
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2010 1100 2010 {lab=qcn}
C {devices/lab_pin.sym} 1100 2010 0 0 {name=p369 sig_type=std_logic lab=qcn}
N 1100 2070 1100 2070 {lab=x_ciibp}
C {devices/lab_pin.sym} 1100 2070 0 0 {name=p370 sig_type=std_logic lab=x_ciibp}
C {devices/res.sym} 0 2160 0 0 {name=rcaibp
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2130 0 2130 {lab=x_ciibp}
C {devices/lab_pin.sym} 0 2130 0 0 {name=p371 sig_type=std_logic lab=x_ciibp}
N 0 2190 0 2190 {lab=x_o2ibp}
C {devices/lab_pin.sym} 0 2190 0 0 {name=p372 sig_type=std_logic lab=x_o2ibp}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2160 0 0 {name=xcaibpp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2190 240 2190 {lab=x_o2ibp}
C {devices/lab_pin.sym} 240 2190 0 0 {name=p373 sig_type=std_logic lab=x_o2ibp}
N 200 2160 200 2160 {lab=x_ciibp}
C {devices/lab_pin.sym} 200 2160 0 1 {name=p374 sig_type=std_logic lab=x_ciibp}
N 240 2130 240 2130 {lab=vcv}
C {devices/lab_pin.sym} 240 2130 0 0 {name=p375 sig_type=std_logic lab=vcv}
N 240 2160 240 2160 {lab=vcv}
C {devices/lab_pin.sym} 240 2160 0 0 {name=p376 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2160 0 0 {name=xcaibpn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2130 460 2130 {lab=x_o2ibp}
C {devices/lab_pin.sym} 460 2130 0 0 {name=p377 sig_type=std_logic lab=x_o2ibp}
N 420 2160 420 2160 {lab=x_ciibp}
C {devices/lab_pin.sym} 420 2160 0 1 {name=p378 sig_type=std_logic lab=x_ciibp}
N 460 2190 460 2190 {lab=0}
C {devices/lab_pin.sym} 460 2190 0 0 {name=p379 sig_type=std_logic lab=0}
N 460 2160 460 2160 {lab=0}
C {devices/lab_pin.sym} 460 2160 0 0 {name=p380 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 2160 0 0 {name=ccaibn
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 2130 660 2130 {lab=qcp}
C {devices/lab_pin.sym} 660 2130 0 0 {name=p381 sig_type=std_logic lab=qcp}
N 660 2190 660 2190 {lab=x_ciibn}
C {devices/lab_pin.sym} 660 2190 0 0 {name=p382 sig_type=std_logic lab=x_ciibn}
C {devices/res.sym} 880 2160 0 0 {name=rcaibn
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 2130 880 2130 {lab=x_ciibn}
C {devices/lab_pin.sym} 880 2130 0 0 {name=p383 sig_type=std_logic lab=x_ciibn}
N 880 2190 880 2190 {lab=x_o2ibn}
C {devices/lab_pin.sym} 880 2190 0 0 {name=p384 sig_type=std_logic lab=x_o2ibn}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 2160 0 0 {name=xcaibnp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 2190 1120 2190 {lab=x_o2ibn}
C {devices/lab_pin.sym} 1120 2190 0 0 {name=p385 sig_type=std_logic lab=x_o2ibn}
N 1080 2160 1080 2160 {lab=x_ciibn}
C {devices/lab_pin.sym} 1080 2160 0 1 {name=p386 sig_type=std_logic lab=x_ciibn}
N 1120 2130 1120 2130 {lab=vcv}
C {devices/lab_pin.sym} 1120 2130 0 0 {name=p387 sig_type=std_logic lab=vcv}
N 1120 2160 1120 2160 {lab=vcv}
C {devices/lab_pin.sym} 1120 2160 0 0 {name=p388 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 2280 0 0 {name=xcaibnn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 2250 20 2250 {lab=x_o2ibn}
C {devices/lab_pin.sym} 20 2250 0 0 {name=p389 sig_type=std_logic lab=x_o2ibn}
N -20 2280 -20 2280 {lab=x_ciibn}
C {devices/lab_pin.sym} -20 2280 0 1 {name=p390 sig_type=std_logic lab=x_ciibn}
N 20 2310 20 2310 {lab=0}
C {devices/lab_pin.sym} 20 2310 0 0 {name=p391 sig_type=std_logic lab=0}
N 20 2280 20 2280 {lab=0}
C {devices/lab_pin.sym} 20 2280 0 0 {name=p392 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2280 0 0 {name=xcxibpp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2310 240 2310 {lab=x_o2ibn}
C {devices/lab_pin.sym} 240 2310 0 0 {name=p393 sig_type=std_logic lab=x_o2ibn}
N 200 2280 200 2280 {lab=x_o2ibp}
C {devices/lab_pin.sym} 200 2280 0 1 {name=p394 sig_type=std_logic lab=x_o2ibp}
N 240 2250 240 2250 {lab=vcv}
C {devices/lab_pin.sym} 240 2250 0 0 {name=p395 sig_type=std_logic lab=vcv}
N 240 2280 240 2280 {lab=vcv}
C {devices/lab_pin.sym} 240 2280 0 0 {name=p396 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2280 0 0 {name=xcxibpn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2250 460 2250 {lab=x_o2ibn}
C {devices/lab_pin.sym} 460 2250 0 0 {name=p397 sig_type=std_logic lab=x_o2ibn}
N 420 2280 420 2280 {lab=x_o2ibp}
C {devices/lab_pin.sym} 420 2280 0 1 {name=p398 sig_type=std_logic lab=x_o2ibp}
N 460 2310 460 2310 {lab=0}
C {devices/lab_pin.sym} 460 2310 0 0 {name=p399 sig_type=std_logic lab=0}
N 460 2280 460 2280 {lab=0}
C {devices/lab_pin.sym} 460 2280 0 0 {name=p400 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 2280 0 0 {name=xcxibnp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 2310 680 2310 {lab=x_o2ibp}
C {devices/lab_pin.sym} 680 2310 0 0 {name=p401 sig_type=std_logic lab=x_o2ibp}
N 640 2280 640 2280 {lab=x_o2ibn}
C {devices/lab_pin.sym} 640 2280 0 1 {name=p402 sig_type=std_logic lab=x_o2ibn}
N 680 2250 680 2250 {lab=vcv}
C {devices/lab_pin.sym} 680 2250 0 0 {name=p403 sig_type=std_logic lab=vcv}
N 680 2280 680 2280 {lab=vcv}
C {devices/lab_pin.sym} 680 2280 0 0 {name=p404 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 2280 0 0 {name=xcxibnn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2250 900 2250 {lab=x_o2ibp}
C {devices/lab_pin.sym} 900 2250 0 0 {name=p405 sig_type=std_logic lab=x_o2ibp}
N 860 2280 860 2280 {lab=x_o2ibn}
C {devices/lab_pin.sym} 860 2280 0 1 {name=p406 sig_type=std_logic lab=x_o2ibn}
N 900 2310 900 2310 {lab=0}
C {devices/lab_pin.sym} 900 2310 0 0 {name=p407 sig_type=std_logic lab=0}
N 900 2280 900 2280 {lab=0}
C {devices/lab_pin.sym} 900 2280 0 0 {name=p408 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 2280 0 0 {name=ccbib
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2250 1100 2250 {lab=x_o2ibp}
C {devices/lab_pin.sym} 1100 2250 0 0 {name=p409 sig_type=std_logic lab=x_o2ibp}
N 1100 2310 1100 2310 {lab=x_cbiib}
C {devices/lab_pin.sym} 1100 2310 0 0 {name=p410 sig_type=std_logic lab=x_cbiib}
C {devices/res.sym} 0 2400 0 0 {name=rcbib
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2370 0 2370 {lab=x_cbiib}
C {devices/lab_pin.sym} 0 2370 0 0 {name=p411 sig_type=std_logic lab=x_cbiib}
N 0 2430 0 2430 {lab=x_cyib}
C {devices/lab_pin.sym} 0 2430 0 0 {name=p412 sig_type=std_logic lab=x_cyib}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2400 0 0 {name=xcbibp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2430 240 2430 {lab=x_cyib}
C {devices/lab_pin.sym} 240 2430 0 0 {name=p413 sig_type=std_logic lab=x_cyib}
N 200 2400 200 2400 {lab=x_cbiib}
C {devices/lab_pin.sym} 200 2400 0 1 {name=p414 sig_type=std_logic lab=x_cbiib}
N 240 2370 240 2370 {lab=vcv}
C {devices/lab_pin.sym} 240 2370 0 0 {name=p415 sig_type=std_logic lab=vcv}
N 240 2400 240 2400 {lab=vcv}
C {devices/lab_pin.sym} 240 2400 0 0 {name=p416 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2400 0 0 {name=xcbibn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2370 460 2370 {lab=x_cyib}
C {devices/lab_pin.sym} 460 2370 0 0 {name=p417 sig_type=std_logic lab=x_cyib}
N 420 2400 420 2400 {lab=x_cbiib}
C {devices/lab_pin.sym} 420 2400 0 1 {name=p418 sig_type=std_logic lab=x_cbiib}
N 460 2430 460 2430 {lab=0}
C {devices/lab_pin.sym} 460 2430 0 0 {name=p419 sig_type=std_logic lab=0}
N 460 2400 460 2400 {lab=0}
C {devices/lab_pin.sym} 460 2400 0 0 {name=p420 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 2400 0 0 {name=xcvibp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 2430 680 2430 {lab=x_p2}
C {devices/lab_pin.sym} 680 2430 0 0 {name=p421 sig_type=std_logic lab=x_p2}
N 640 2400 640 2400 {lab=x_cyib}
C {devices/lab_pin.sym} 640 2400 0 1 {name=p422 sig_type=std_logic lab=x_cyib}
N 680 2370 680 2370 {lab=vcv}
C {devices/lab_pin.sym} 680 2370 0 0 {name=p423 sig_type=std_logic lab=vcv}
N 680 2400 680 2400 {lab=vcv}
C {devices/lab_pin.sym} 680 2400 0 0 {name=p424 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 2400 0 0 {name=xcvibn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2370 900 2370 {lab=x_p2}
C {devices/lab_pin.sym} 900 2370 0 0 {name=p425 sig_type=std_logic lab=x_p2}
N 860 2400 860 2400 {lab=x_cyib}
C {devices/lab_pin.sym} 860 2400 0 1 {name=p426 sig_type=std_logic lab=x_cyib}
N 900 2430 900 2430 {lab=0}
C {devices/lab_pin.sym} 900 2430 0 0 {name=p427 sig_type=std_logic lab=0}
N 900 2400 900 2400 {lab=0}
C {devices/lab_pin.sym} 900 2400 0 0 {name=p428 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 2400 0 0 {name=ccaqp
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2370 1100 2370 {lab=mcn}
C {devices/lab_pin.sym} 1100 2370 0 0 {name=p429 sig_type=std_logic lab=mcn}
N 1100 2430 1100 2430 {lab=x_ciqp}
C {devices/lab_pin.sym} 1100 2430 0 0 {name=p430 sig_type=std_logic lab=x_ciqp}
C {devices/res.sym} 0 2520 0 0 {name=rcaqp
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2490 0 2490 {lab=x_ciqp}
C {devices/lab_pin.sym} 0 2490 0 0 {name=p431 sig_type=std_logic lab=x_ciqp}
N 0 2550 0 2550 {lab=x_o2qp}
C {devices/lab_pin.sym} 0 2550 0 0 {name=p432 sig_type=std_logic lab=x_o2qp}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2520 0 0 {name=xcaqpp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2550 240 2550 {lab=x_o2qp}
C {devices/lab_pin.sym} 240 2550 0 0 {name=p433 sig_type=std_logic lab=x_o2qp}
N 200 2520 200 2520 {lab=x_ciqp}
C {devices/lab_pin.sym} 200 2520 0 1 {name=p434 sig_type=std_logic lab=x_ciqp}
N 240 2490 240 2490 {lab=vcv}
C {devices/lab_pin.sym} 240 2490 0 0 {name=p435 sig_type=std_logic lab=vcv}
N 240 2520 240 2520 {lab=vcv}
C {devices/lab_pin.sym} 240 2520 0 0 {name=p436 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2520 0 0 {name=xcaqpn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2490 460 2490 {lab=x_o2qp}
C {devices/lab_pin.sym} 460 2490 0 0 {name=p437 sig_type=std_logic lab=x_o2qp}
N 420 2520 420 2520 {lab=x_ciqp}
C {devices/lab_pin.sym} 420 2520 0 1 {name=p438 sig_type=std_logic lab=x_ciqp}
N 460 2550 460 2550 {lab=0}
C {devices/lab_pin.sym} 460 2550 0 0 {name=p439 sig_type=std_logic lab=0}
N 460 2520 460 2520 {lab=0}
C {devices/lab_pin.sym} 460 2520 0 0 {name=p440 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 2520 0 0 {name=ccaqn
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 2490 660 2490 {lab=mcp}
C {devices/lab_pin.sym} 660 2490 0 0 {name=p441 sig_type=std_logic lab=mcp}
N 660 2550 660 2550 {lab=x_ciqn}
C {devices/lab_pin.sym} 660 2550 0 0 {name=p442 sig_type=std_logic lab=x_ciqn}
C {devices/res.sym} 880 2520 0 0 {name=rcaqn
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 2490 880 2490 {lab=x_ciqn}
C {devices/lab_pin.sym} 880 2490 0 0 {name=p443 sig_type=std_logic lab=x_ciqn}
N 880 2550 880 2550 {lab=x_o2qn}
C {devices/lab_pin.sym} 880 2550 0 0 {name=p444 sig_type=std_logic lab=x_o2qn}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 2520 0 0 {name=xcaqnp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 2550 1120 2550 {lab=x_o2qn}
C {devices/lab_pin.sym} 1120 2550 0 0 {name=p445 sig_type=std_logic lab=x_o2qn}
N 1080 2520 1080 2520 {lab=x_ciqn}
C {devices/lab_pin.sym} 1080 2520 0 1 {name=p446 sig_type=std_logic lab=x_ciqn}
N 1120 2490 1120 2490 {lab=vcv}
C {devices/lab_pin.sym} 1120 2490 0 0 {name=p447 sig_type=std_logic lab=vcv}
N 1120 2520 1120 2520 {lab=vcv}
C {devices/lab_pin.sym} 1120 2520 0 0 {name=p448 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 2640 0 0 {name=xcaqnn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 2610 20 2610 {lab=x_o2qn}
C {devices/lab_pin.sym} 20 2610 0 0 {name=p449 sig_type=std_logic lab=x_o2qn}
N -20 2640 -20 2640 {lab=x_ciqn}
C {devices/lab_pin.sym} -20 2640 0 1 {name=p450 sig_type=std_logic lab=x_ciqn}
N 20 2670 20 2670 {lab=0}
C {devices/lab_pin.sym} 20 2670 0 0 {name=p451 sig_type=std_logic lab=0}
N 20 2640 20 2640 {lab=0}
C {devices/lab_pin.sym} 20 2640 0 0 {name=p452 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2640 0 0 {name=xcxqpp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2670 240 2670 {lab=x_o2qn}
C {devices/lab_pin.sym} 240 2670 0 0 {name=p453 sig_type=std_logic lab=x_o2qn}
N 200 2640 200 2640 {lab=x_o2qp}
C {devices/lab_pin.sym} 200 2640 0 1 {name=p454 sig_type=std_logic lab=x_o2qp}
N 240 2610 240 2610 {lab=vcv}
C {devices/lab_pin.sym} 240 2610 0 0 {name=p455 sig_type=std_logic lab=vcv}
N 240 2640 240 2640 {lab=vcv}
C {devices/lab_pin.sym} 240 2640 0 0 {name=p456 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2640 0 0 {name=xcxqpn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2610 460 2610 {lab=x_o2qn}
C {devices/lab_pin.sym} 460 2610 0 0 {name=p457 sig_type=std_logic lab=x_o2qn}
N 420 2640 420 2640 {lab=x_o2qp}
C {devices/lab_pin.sym} 420 2640 0 1 {name=p458 sig_type=std_logic lab=x_o2qp}
N 460 2670 460 2670 {lab=0}
C {devices/lab_pin.sym} 460 2670 0 0 {name=p459 sig_type=std_logic lab=0}
N 460 2640 460 2640 {lab=0}
C {devices/lab_pin.sym} 460 2640 0 0 {name=p460 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 2640 0 0 {name=xcxqnp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 2670 680 2670 {lab=x_o2qp}
C {devices/lab_pin.sym} 680 2670 0 0 {name=p461 sig_type=std_logic lab=x_o2qp}
N 640 2640 640 2640 {lab=x_o2qn}
C {devices/lab_pin.sym} 640 2640 0 1 {name=p462 sig_type=std_logic lab=x_o2qn}
N 680 2610 680 2610 {lab=vcv}
C {devices/lab_pin.sym} 680 2610 0 0 {name=p463 sig_type=std_logic lab=vcv}
N 680 2640 680 2640 {lab=vcv}
C {devices/lab_pin.sym} 680 2640 0 0 {name=p464 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 2640 0 0 {name=xcxqnn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2610 900 2610 {lab=x_o2qp}
C {devices/lab_pin.sym} 900 2610 0 0 {name=p465 sig_type=std_logic lab=x_o2qp}
N 860 2640 860 2640 {lab=x_o2qn}
C {devices/lab_pin.sym} 860 2640 0 1 {name=p466 sig_type=std_logic lab=x_o2qn}
N 900 2670 900 2670 {lab=0}
C {devices/lab_pin.sym} 900 2670 0 0 {name=p467 sig_type=std_logic lab=0}
N 900 2640 900 2640 {lab=0}
C {devices/lab_pin.sym} 900 2640 0 0 {name=p468 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 2640 0 0 {name=ccbq
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2610 1100 2610 {lab=x_o2qp}
C {devices/lab_pin.sym} 1100 2610 0 0 {name=p469 sig_type=std_logic lab=x_o2qp}
N 1100 2670 1100 2670 {lab=x_cbiq}
C {devices/lab_pin.sym} 1100 2670 0 0 {name=p470 sig_type=std_logic lab=x_cbiq}
C {devices/res.sym} 0 2760 0 0 {name=rcbq
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2730 0 2730 {lab=x_cbiq}
C {devices/lab_pin.sym} 0 2730 0 0 {name=p471 sig_type=std_logic lab=x_cbiq}
N 0 2790 0 2790 {lab=x_cyq}
C {devices/lab_pin.sym} 0 2790 0 0 {name=p472 sig_type=std_logic lab=x_cyq}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2760 0 0 {name=xcbqp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2790 240 2790 {lab=x_cyq}
C {devices/lab_pin.sym} 240 2790 0 0 {name=p473 sig_type=std_logic lab=x_cyq}
N 200 2760 200 2760 {lab=x_cbiq}
C {devices/lab_pin.sym} 200 2760 0 1 {name=p474 sig_type=std_logic lab=x_cbiq}
N 240 2730 240 2730 {lab=vcv}
C {devices/lab_pin.sym} 240 2730 0 0 {name=p475 sig_type=std_logic lab=vcv}
N 240 2760 240 2760 {lab=vcv}
C {devices/lab_pin.sym} 240 2760 0 0 {name=p476 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2760 0 0 {name=xcbqn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2730 460 2730 {lab=x_cyq}
C {devices/lab_pin.sym} 460 2730 0 0 {name=p477 sig_type=std_logic lab=x_cyq}
N 420 2760 420 2760 {lab=x_cbiq}
C {devices/lab_pin.sym} 420 2760 0 1 {name=p478 sig_type=std_logic lab=x_cbiq}
N 460 2790 460 2790 {lab=0}
C {devices/lab_pin.sym} 460 2790 0 0 {name=p479 sig_type=std_logic lab=0}
N 460 2760 460 2760 {lab=0}
C {devices/lab_pin.sym} 460 2760 0 0 {name=p480 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 2760 0 0 {name=xcvqp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 2790 680 2790 {lab=x_p1}
C {devices/lab_pin.sym} 680 2790 0 0 {name=p481 sig_type=std_logic lab=x_p1}
N 640 2760 640 2760 {lab=x_cyq}
C {devices/lab_pin.sym} 640 2760 0 1 {name=p482 sig_type=std_logic lab=x_cyq}
N 680 2730 680 2730 {lab=vcv}
C {devices/lab_pin.sym} 680 2730 0 0 {name=p483 sig_type=std_logic lab=vcv}
N 680 2760 680 2760 {lab=vcv}
C {devices/lab_pin.sym} 680 2760 0 0 {name=p484 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 2760 0 0 {name=xcvqn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2730 900 2730 {lab=x_p1}
C {devices/lab_pin.sym} 900 2730 0 0 {name=p485 sig_type=std_logic lab=x_p1}
N 860 2760 860 2760 {lab=x_cyq}
C {devices/lab_pin.sym} 860 2760 0 1 {name=p486 sig_type=std_logic lab=x_cyq}
N 900 2790 900 2790 {lab=0}
C {devices/lab_pin.sym} 900 2790 0 0 {name=p487 sig_type=std_logic lab=0}
N 900 2760 900 2760 {lab=0}
C {devices/lab_pin.sym} 900 2760 0 0 {name=p488 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 2760 0 0 {name=ccaqbp
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2730 1100 2730 {lab=mcp}
C {devices/lab_pin.sym} 1100 2730 0 0 {name=p489 sig_type=std_logic lab=mcp}
N 1100 2790 1100 2790 {lab=x_ciqbp}
C {devices/lab_pin.sym} 1100 2790 0 0 {name=p490 sig_type=std_logic lab=x_ciqbp}
C {devices/res.sym} 0 2880 0 0 {name=rcaqbp
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 2850 0 2850 {lab=x_ciqbp}
C {devices/lab_pin.sym} 0 2850 0 0 {name=p491 sig_type=std_logic lab=x_ciqbp}
N 0 2910 0 2910 {lab=x_o2qbp}
C {devices/lab_pin.sym} 0 2910 0 0 {name=p492 sig_type=std_logic lab=x_o2qbp}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 2880 0 0 {name=xcaqbpp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 2910 240 2910 {lab=x_o2qbp}
C {devices/lab_pin.sym} 240 2910 0 0 {name=p493 sig_type=std_logic lab=x_o2qbp}
N 200 2880 200 2880 {lab=x_ciqbp}
C {devices/lab_pin.sym} 200 2880 0 1 {name=p494 sig_type=std_logic lab=x_ciqbp}
N 240 2850 240 2850 {lab=vcv}
C {devices/lab_pin.sym} 240 2850 0 0 {name=p495 sig_type=std_logic lab=vcv}
N 240 2880 240 2880 {lab=vcv}
C {devices/lab_pin.sym} 240 2880 0 0 {name=p496 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 2880 0 0 {name=xcaqbpn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2850 460 2850 {lab=x_o2qbp}
C {devices/lab_pin.sym} 460 2850 0 0 {name=p497 sig_type=std_logic lab=x_o2qbp}
N 420 2880 420 2880 {lab=x_ciqbp}
C {devices/lab_pin.sym} 420 2880 0 1 {name=p498 sig_type=std_logic lab=x_ciqbp}
N 460 2910 460 2910 {lab=0}
C {devices/lab_pin.sym} 460 2910 0 0 {name=p499 sig_type=std_logic lab=0}
N 460 2880 460 2880 {lab=0}
C {devices/lab_pin.sym} 460 2880 0 0 {name=p500 sig_type=std_logic lab=0}
C {devices/capa.sym} 660 2880 0 0 {name=ccaqbn
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 660 2850 660 2850 {lab=mcn}
C {devices/lab_pin.sym} 660 2850 0 0 {name=p501 sig_type=std_logic lab=mcn}
N 660 2910 660 2910 {lab=x_ciqbn}
C {devices/lab_pin.sym} 660 2910 0 0 {name=p502 sig_type=std_logic lab=x_ciqbn}
C {devices/res.sym} 880 2880 0 0 {name=rcaqbn
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 880 2850 880 2850 {lab=x_ciqbn}
C {devices/lab_pin.sym} 880 2850 0 0 {name=p503 sig_type=std_logic lab=x_ciqbn}
N 880 2910 880 2910 {lab=x_o2qbn}
C {devices/lab_pin.sym} 880 2910 0 0 {name=p504 sig_type=std_logic lab=x_o2qbn}
C {sg13g2_pr/sg13_lv_pmos.sym} 1100 2880 0 0 {name=xcaqbnp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 1120 2910 1120 2910 {lab=x_o2qbn}
C {devices/lab_pin.sym} 1120 2910 0 0 {name=p505 sig_type=std_logic lab=x_o2qbn}
N 1080 2880 1080 2880 {lab=x_ciqbn}
C {devices/lab_pin.sym} 1080 2880 0 1 {name=p506 sig_type=std_logic lab=x_ciqbn}
N 1120 2850 1120 2850 {lab=vcv}
C {devices/lab_pin.sym} 1120 2850 0 0 {name=p507 sig_type=std_logic lab=vcv}
N 1120 2880 1120 2880 {lab=vcv}
C {devices/lab_pin.sym} 1120 2880 0 0 {name=p508 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 3000 0 0 {name=xcaqbnn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 20 2970 20 2970 {lab=x_o2qbn}
C {devices/lab_pin.sym} 20 2970 0 0 {name=p509 sig_type=std_logic lab=x_o2qbn}
N -20 3000 -20 3000 {lab=x_ciqbn}
C {devices/lab_pin.sym} -20 3000 0 1 {name=p510 sig_type=std_logic lab=x_ciqbn}
N 20 3030 20 3030 {lab=0}
C {devices/lab_pin.sym} 20 3030 0 0 {name=p511 sig_type=std_logic lab=0}
N 20 3000 20 3000 {lab=0}
C {devices/lab_pin.sym} 20 3000 0 0 {name=p512 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 3000 0 0 {name=xcxqbpp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 3030 240 3030 {lab=x_o2qbn}
C {devices/lab_pin.sym} 240 3030 0 0 {name=p513 sig_type=std_logic lab=x_o2qbn}
N 200 3000 200 3000 {lab=x_o2qbp}
C {devices/lab_pin.sym} 200 3000 0 1 {name=p514 sig_type=std_logic lab=x_o2qbp}
N 240 2970 240 2970 {lab=vcv}
C {devices/lab_pin.sym} 240 2970 0 0 {name=p515 sig_type=std_logic lab=vcv}
N 240 3000 240 3000 {lab=vcv}
C {devices/lab_pin.sym} 240 3000 0 0 {name=p516 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 3000 0 0 {name=xcxqbpn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 2970 460 2970 {lab=x_o2qbn}
C {devices/lab_pin.sym} 460 2970 0 0 {name=p517 sig_type=std_logic lab=x_o2qbn}
N 420 3000 420 3000 {lab=x_o2qbp}
C {devices/lab_pin.sym} 420 3000 0 1 {name=p518 sig_type=std_logic lab=x_o2qbp}
N 460 3030 460 3030 {lab=0}
C {devices/lab_pin.sym} 460 3030 0 0 {name=p519 sig_type=std_logic lab=0}
N 460 3000 460 3000 {lab=0}
C {devices/lab_pin.sym} 460 3000 0 0 {name=p520 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 3000 0 0 {name=xcxqbnp
w=1u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 3030 680 3030 {lab=x_o2qbp}
C {devices/lab_pin.sym} 680 3030 0 0 {name=p521 sig_type=std_logic lab=x_o2qbp}
N 640 3000 640 3000 {lab=x_o2qbn}
C {devices/lab_pin.sym} 640 3000 0 1 {name=p522 sig_type=std_logic lab=x_o2qbn}
N 680 2970 680 2970 {lab=vcv}
C {devices/lab_pin.sym} 680 2970 0 0 {name=p523 sig_type=std_logic lab=vcv}
N 680 3000 680 3000 {lab=vcv}
C {devices/lab_pin.sym} 680 3000 0 0 {name=p524 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 3000 0 0 {name=xcxqbnn
w=0.5u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 2970 900 2970 {lab=x_o2qbp}
C {devices/lab_pin.sym} 900 2970 0 0 {name=p525 sig_type=std_logic lab=x_o2qbp}
N 860 3000 860 3000 {lab=x_o2qbn}
C {devices/lab_pin.sym} 860 3000 0 1 {name=p526 sig_type=std_logic lab=x_o2qbn}
N 900 3030 900 3030 {lab=0}
C {devices/lab_pin.sym} 900 3030 0 0 {name=p527 sig_type=std_logic lab=0}
N 900 3000 900 3000 {lab=0}
C {devices/lab_pin.sym} 900 3000 0 0 {name=p528 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 3000 0 0 {name=ccbqb
value=50f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 2970 1100 2970 {lab=x_o2qbp}
C {devices/lab_pin.sym} 1100 2970 0 0 {name=p529 sig_type=std_logic lab=x_o2qbp}
N 1100 3030 1100 3030 {lab=x_cbiqb}
C {devices/lab_pin.sym} 1100 3030 0 0 {name=p530 sig_type=std_logic lab=x_cbiqb}
C {devices/res.sym} 0 3120 0 0 {name=rcbqb
value=50k
m=1
footprint=1206
device=resistor
sim_device=resistor
}
N 0 3090 0 3090 {lab=x_cbiqb}
C {devices/lab_pin.sym} 0 3090 0 0 {name=p531 sig_type=std_logic lab=x_cbiqb}
N 0 3150 0 3150 {lab=x_cyqb}
C {devices/lab_pin.sym} 0 3150 0 0 {name=p532 sig_type=std_logic lab=x_cyqb}
C {sg13g2_pr/sg13_lv_pmos.sym} 220 3120 0 0 {name=xcbqbp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 240 3150 240 3150 {lab=x_cyqb}
C {devices/lab_pin.sym} 240 3150 0 0 {name=p533 sig_type=std_logic lab=x_cyqb}
N 200 3120 200 3120 {lab=x_cbiqb}
C {devices/lab_pin.sym} 200 3120 0 1 {name=p534 sig_type=std_logic lab=x_cbiqb}
N 240 3090 240 3090 {lab=vcv}
C {devices/lab_pin.sym} 240 3090 0 0 {name=p535 sig_type=std_logic lab=vcv}
N 240 3120 240 3120 {lab=vcv}
C {devices/lab_pin.sym} 240 3120 0 0 {name=p536 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 440 3120 0 0 {name=xcbqbn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 460 3090 460 3090 {lab=x_cyqb}
C {devices/lab_pin.sym} 460 3090 0 0 {name=p537 sig_type=std_logic lab=x_cyqb}
N 420 3120 420 3120 {lab=x_cbiqb}
C {devices/lab_pin.sym} 420 3120 0 1 {name=p538 sig_type=std_logic lab=x_cbiqb}
N 460 3150 460 3150 {lab=0}
C {devices/lab_pin.sym} 460 3150 0 0 {name=p539 sig_type=std_logic lab=0}
N 460 3120 460 3120 {lab=0}
C {devices/lab_pin.sym} 460 3120 0 0 {name=p540 sig_type=std_logic lab=0}
C {sg13g2_pr/sg13_lv_pmos.sym} 660 3120 0 0 {name=xcvqbp
w=4u
l=0.13u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
N 680 3150 680 3150 {lab=x_p3}
C {devices/lab_pin.sym} 680 3150 0 0 {name=p541 sig_type=std_logic lab=x_p3}
N 640 3120 640 3120 {lab=x_cyqb}
C {devices/lab_pin.sym} 640 3120 0 1 {name=p542 sig_type=std_logic lab=x_cyqb}
N 680 3090 680 3090 {lab=vcv}
C {devices/lab_pin.sym} 680 3090 0 0 {name=p543 sig_type=std_logic lab=vcv}
N 680 3120 680 3120 {lab=vcv}
C {devices/lab_pin.sym} 680 3120 0 0 {name=p544 sig_type=std_logic lab=vcv}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 3120 0 0 {name=xcvqbn
w=2u
l=0.13u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
N 900 3090 900 3090 {lab=x_p3}
C {devices/lab_pin.sym} 900 3090 0 0 {name=p545 sig_type=std_logic lab=x_p3}
N 860 3120 860 3120 {lab=x_cyqb}
C {devices/lab_pin.sym} 860 3120 0 1 {name=p546 sig_type=std_logic lab=x_cyqb}
N 900 3150 900 3150 {lab=0}
C {devices/lab_pin.sym} 900 3150 0 0 {name=p547 sig_type=std_logic lab=0}
N 900 3120 900 3120 {lab=0}
C {devices/lab_pin.sym} 900 3120 0 0 {name=p548 sig_type=std_logic lab=0}
C {devices/capa.sym} 1100 3120 0 0 {name=cpl0
value=20f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 1100 3090 1100 3090 {lab=x_p0}
C {devices/lab_pin.sym} 1100 3090 0 0 {name=p549 sig_type=std_logic lab=x_p0}
N 1100 3150 1100 3150 {lab=0}
C {devices/lab_pin.sym} 1100 3150 0 0 {name=p550 sig_type=std_logic lab=0}
C {devices/capa.sym} 0 3240 0 0 {name=cpl1
value=20f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 0 3210 0 3210 {lab=x_p1}
C {devices/lab_pin.sym} 0 3210 0 0 {name=p551 sig_type=std_logic lab=x_p1}
N 0 3270 0 3270 {lab=0}
C {devices/lab_pin.sym} 0 3270 0 0 {name=p552 sig_type=std_logic lab=0}
C {devices/capa.sym} 220 3240 0 0 {name=cpl2
value=20f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 220 3210 220 3210 {lab=x_p2}
C {devices/lab_pin.sym} 220 3210 0 0 {name=p553 sig_type=std_logic lab=x_p2}
N 220 3270 220 3270 {lab=0}
C {devices/lab_pin.sym} 220 3270 0 0 {name=p554 sig_type=std_logic lab=0}
C {devices/capa.sym} 440 3240 0 0 {name=cpl3
value=20f
m=1
footprint=1206
device=capacitor
sim_device=capacitor
}
N 440 3210 440 3210 {lab=x_p3}
C {devices/lab_pin.sym} 440 3210 0 0 {name=p555 sig_type=std_logic lab=x_p3}
N 440 3270 440 3270 {lab=0}
C {devices/lab_pin.sym} 440 3270 0 0 {name=p556 sig_type=std_logic lab=0}
