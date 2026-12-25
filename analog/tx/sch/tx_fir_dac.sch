v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.4"}
C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=tx_fir_dac}
C {devices/iopin.sym} -240 0 0 0 {name=io1 lab=dac_i}
N -240 0 -240 0 {lab=dac_i}
C {devices/lab_pin.sym} -240 0 0 0 {name=p2 sig_type=std_logic lab=dac_i}
C {devices/iopin.sym} -240 -40 0 0 {name=io3 lab=dac_q}
N -240 -40 -240 -40 {lab=dac_q}
C {devices/lab_pin.sym} -240 -40 0 0 {name=p4 sig_type=std_logic lab=dac_q}
C {devices/iopin.sym} -240 -80 0 0 {name=io5 lab=clk}
N -240 -80 -240 -80 {lab=clk}
C {devices/lab_pin.sym} -240 -80 0 0 {name=p6 sig_type=std_logic lab=clk}
C {devices/iopin.sym} -240 -120 0 0 {name=io7 lab=ref_36}
N -240 -120 -240 -120 {lab=ref_36}
C {devices/lab_pin.sym} -240 -120 0 0 {name=p8 sig_type=std_logic lab=ref_36}
C {devices/iopin.sym} -240 -160 0 0 {name=io9 lab=reset_b}
N -240 -160 -240 -160 {lab=reset_b}
C {devices/lab_pin.sym} -240 -160 0 0 {name=p10 sig_type=std_logic lab=reset_b}
C {devices/iopin.sym} -240 -200 0 0 {name=io11 lab=vref}
N -240 -200 -240 -200 {lab=vref}
C {devices/lab_pin.sym} -240 -200 0 0 {name=p12 sig_type=std_logic lab=vref}
C {devices/iopin.sym} -240 -240 0 0 {name=io13 lab=vg}
N -240 -240 -240 -240 {lab=vg}
C {devices/lab_pin.sym} -240 -240 0 0 {name=p14 sig_type=std_logic lab=vg}
C {devices/iopin.sym} -240 -280 0 0 {name=io15 lab=vcas}
N -240 -280 -240 -280 {lab=vcas}
C {devices/lab_pin.sym} -240 -280 0 0 {name=p16 sig_type=std_logic lab=vcas}
C {devices/iopin.sym} -240 -320 0 0 {name=io17 lab=out_i}
N -240 -320 -240 -320 {lab=out_i}
C {devices/lab_pin.sym} -240 -320 0 0 {name=p18 sig_type=std_logic lab=out_i}
C {devices/iopin.sym} -240 -360 0 0 {name=io19 lab=out_in}
N -240 -360 -240 -360 {lab=out_in}
C {devices/lab_pin.sym} -240 -360 0 0 {name=p20 sig_type=std_logic lab=out_in}
C {devices/iopin.sym} -240 -400 0 0 {name=io21 lab=out_q}
N -240 -400 -240 -400 {lab=out_q}
C {devices/lab_pin.sym} -240 -400 0 0 {name=p22 sig_type=std_logic lab=out_q}
C {devices/iopin.sym} -240 -440 0 0 {name=io23 lab=out_qn}
N -240 -440 -240 -440 {lab=out_qn}
C {devices/lab_pin.sym} -240 -440 0 0 {name=p24 sig_type=std_logic lab=out_qn}
C {devices/iopin.sym} -240 -480 0 0 {name=io25 lab=vdd}
N -240 -480 -240 -480 {lab=vdd}
C {devices/lab_pin.sym} -240 -480 0 0 {name=p26 sig_type=std_logic lab=vdd}
C {devices/iopin.sym} -240 -520 0 0 {name=io27 lab=vss}
N -240 -520 -240 -520 {lab=vss}
C {devices/lab_pin.sym} -240 -520 0 0 {name=p28 sig_type=std_logic lab=vss}
C {tx_fir_bias.sym} 0 0 0 0 {name=xbias
}
N -80 -40 -80 -40 {lab=vref}
C {devices/lab_pin.sym} -80 -40 0 0 {name=p29 sig_type=std_logic lab=vref}
N -80 -24 -80 -24 {lab=ref_36}
C {devices/lab_pin.sym} -80 -24 0 0 {name=p30 sig_type=std_logic lab=ref_36}
N -80 -8 -80 -8 {lab=vg}
C {devices/lab_pin.sym} -80 -8 0 0 {name=p31 sig_type=std_logic lab=vg}
N -80 8 -80 8 {lab=vcas}
C {devices/lab_pin.sym} -80 8 0 0 {name=p32 sig_type=std_logic lab=vcas}
N -80 24 -80 24 {lab=vdd}
C {devices/lab_pin.sym} -80 24 0 0 {name=p33 sig_type=std_logic lab=vdd}
N -80 40 -80 40 {lab=vss}
C {devices/lab_pin.sym} -80 40 0 0 {name=p34 sig_type=std_logic lab=vss}
C {tx_fir_ch.sym} 280 -200 0 0 {name=xchi
}
N 200 -272 200 -272 {lab=dac_i}
C {devices/lab_pin.sym} 200 -272 0 0 {name=p35 sig_type=std_logic lab=dac_i}
N 200 -256 200 -256 {lab=clk}
C {devices/lab_pin.sym} 200 -256 0 0 {name=p36 sig_type=std_logic lab=clk}
N 200 -240 200 -240 {lab=ref_36}
C {devices/lab_pin.sym} 200 -240 0 0 {name=p37 sig_type=std_logic lab=ref_36}
N 200 -224 200 -224 {lab=reset_b}
C {devices/lab_pin.sym} 200 -224 0 0 {name=p38 sig_type=std_logic lab=reset_b}
N 200 -208 200 -208 {lab=vg}
C {devices/lab_pin.sym} 200 -208 0 0 {name=p39 sig_type=std_logic lab=vg}
N 200 -192 200 -192 {lab=vcas}
C {devices/lab_pin.sym} 200 -192 0 0 {name=p40 sig_type=std_logic lab=vcas}
N 200 -176 200 -176 {lab=sum_i}
C {devices/lab_pin.sym} 200 -176 0 0 {name=p41 sig_type=std_logic lab=sum_i}
N 200 -160 200 -160 {lab=sumn_i}
C {devices/lab_pin.sym} 200 -160 0 0 {name=p42 sig_type=std_logic lab=sumn_i}
N 200 -144 200 -144 {lab=vdd}
C {devices/lab_pin.sym} 200 -144 0 0 {name=p43 sig_type=std_logic lab=vdd}
N 200 -128 200 -128 {lab=vss}
C {devices/lab_pin.sym} 200 -128 0 0 {name=p44 sig_type=std_logic lab=vss}
C {tx_fir_ch.sym} 280 200 0 0 {name=xchq
}
N 200 128 200 128 {lab=dac_q}
C {devices/lab_pin.sym} 200 128 0 0 {name=p45 sig_type=std_logic lab=dac_q}
N 200 144 200 144 {lab=clk}
C {devices/lab_pin.sym} 200 144 0 0 {name=p46 sig_type=std_logic lab=clk}
N 200 160 200 160 {lab=ref_36}
C {devices/lab_pin.sym} 200 160 0 0 {name=p47 sig_type=std_logic lab=ref_36}
N 200 176 200 176 {lab=reset_b}
C {devices/lab_pin.sym} 200 176 0 0 {name=p48 sig_type=std_logic lab=reset_b}
N 200 192 200 192 {lab=vg}
C {devices/lab_pin.sym} 200 192 0 0 {name=p49 sig_type=std_logic lab=vg}
N 200 208 200 208 {lab=vcas}
C {devices/lab_pin.sym} 200 208 0 0 {name=p50 sig_type=std_logic lab=vcas}
N 200 224 200 224 {lab=sum_q}
C {devices/lab_pin.sym} 200 224 0 0 {name=p51 sig_type=std_logic lab=sum_q}
N 200 240 200 240 {lab=sumn_q}
C {devices/lab_pin.sym} 200 240 0 0 {name=p52 sig_type=std_logic lab=sumn_q}
N 200 256 200 256 {lab=vdd}
C {devices/lab_pin.sym} 200 256 0 0 {name=p53 sig_type=std_logic lab=vdd}
N 200 272 200 272 {lab=vss}
C {devices/lab_pin.sym} 200 272 0 0 {name=p54 sig_type=std_logic lab=vss}
C {tx_fir_filt.sym} 620 -280 0 0 {name=xfip
}
N 540 -304 540 -304 {lab=sum_i}
C {devices/lab_pin.sym} 540 -304 0 0 {name=p55 sig_type=std_logic lab=sum_i}
N 540 -288 540 -288 {lab=out_i}
C {devices/lab_pin.sym} 540 -288 0 0 {name=p56 sig_type=std_logic lab=out_i}
N 540 -272 540 -272 {lab=vdd}
C {devices/lab_pin.sym} 540 -272 0 0 {name=p57 sig_type=std_logic lab=vdd}
N 540 -256 540 -256 {lab=vss}
C {devices/lab_pin.sym} 540 -256 0 0 {name=p58 sig_type=std_logic lab=vss}
C {tx_fir_filt.sym} 620 -80 0 0 {name=xfin
}
N 540 -104 540 -104 {lab=sumn_i}
C {devices/lab_pin.sym} 540 -104 0 0 {name=p59 sig_type=std_logic lab=sumn_i}
N 540 -88 540 -88 {lab=out_in}
C {devices/lab_pin.sym} 540 -88 0 0 {name=p60 sig_type=std_logic lab=out_in}
N 540 -72 540 -72 {lab=vdd}
C {devices/lab_pin.sym} 540 -72 0 0 {name=p61 sig_type=std_logic lab=vdd}
N 540 -56 540 -56 {lab=vss}
C {devices/lab_pin.sym} 540 -56 0 0 {name=p62 sig_type=std_logic lab=vss}
C {tx_fir_filt.sym} 620 160 0 0 {name=xfqp
}
N 540 136 540 136 {lab=sum_q}
C {devices/lab_pin.sym} 540 136 0 0 {name=p63 sig_type=std_logic lab=sum_q}
N 540 152 540 152 {lab=out_q}
C {devices/lab_pin.sym} 540 152 0 0 {name=p64 sig_type=std_logic lab=out_q}
N 540 168 540 168 {lab=vdd}
C {devices/lab_pin.sym} 540 168 0 0 {name=p65 sig_type=std_logic lab=vdd}
N 540 184 540 184 {lab=vss}
C {devices/lab_pin.sym} 540 184 0 0 {name=p66 sig_type=std_logic lab=vss}
C {tx_fir_filt.sym} 620 360 0 0 {name=xfqn
}
N 540 336 540 336 {lab=sumn_q}
C {devices/lab_pin.sym} 540 336 0 0 {name=p67 sig_type=std_logic lab=sumn_q}
N 540 352 540 352 {lab=out_qn}
C {devices/lab_pin.sym} 540 352 0 0 {name=p68 sig_type=std_logic lab=out_qn}
N 540 368 540 368 {lab=vdd}
C {devices/lab_pin.sym} 540 368 0 0 {name=p69 sig_type=std_logic lab=vdd}
N 540 384 540 384 {lab=vss}
C {devices/lab_pin.sym} 540 384 0 0 {name=p70 sig_type=std_logic lab=vss}
