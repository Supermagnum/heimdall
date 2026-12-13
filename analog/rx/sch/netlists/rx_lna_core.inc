// rx_lna core — keep in sync with build_lna.py / rx_lna.sch
subckt rx_lna (rf_in rf_out vr_ana2 vbias vcas)
  ms (cas gate src 0) sg13_lv_nmos w=100u l=0.13u ng=20
  mc (drain vcas cas 0) sg13_lv_nmos w=100u l=0.13u ng=20
  ls (src 0) inductor l=1.5n
  cg (rf_in gate) capacitor c=50p
  rbias (gate vbias) resistor r=20k
  rload (vr_ana2 drain) resistor r=250
  cout (drain rf_out) capacitor c=10p
  rout_dc (rf_out 0) resistor r=10k
ends
