// rx_tia_core — pseudo-diff starved 3-stage Miller TIA, switched Rf/Cf PGA (P3.7e)
subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)
  // replica bias I≈600 µA (R=1.25k)
  rref (vdd nref) resistor r=1.25k
  mref_n (nref nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=6
  mcopy_n (nbias_p nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=6
  mref_p (nbias_p nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=6
  cbp (nbias_p vss) capacitor c=2p
  cbn (nref vss) capacitor c=2p
  mpc_p_1 (ps_p_1 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=6
  mp_p_1 (m1_p inp ps_p_1 vdd) sg13_lv_pmos w=40u l=0.5u ng=6
  mn_p_1 (m1_p inp ns_p_1 vss) sg13_lv_nmos w=20u l=0.5u ng=6
  mnc_p_1 (ns_p_1 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=6
  mpc_p_2 (ps_p_2 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=1
  mp_p_2 (m2_p m1_p ps_p_2 vdd) sg13_lv_pmos w=40u l=0.5u ng=1
  mn_p_2 (m2_p m1_p ns_p_2 vss) sg13_lv_nmos w=20u l=0.5u ng=1
  mnc_p_2 (ns_p_2 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=1
  mpc_p_3 (ps_p_3 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=1
  mp_p_3 (outp m2_p ps_p_3 vdd) sg13_lv_pmos w=40u l=0.5u ng=1
  mn_p_3 (outp m2_p ns_p_3 vss) sg13_lv_nmos w=20u l=0.5u ng=1
  mnc_p_3 (ns_p_3 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=1
  cm_p (outp m2_p) capacitor c=8p
  mpc_n_1 (ps_n_1 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=6
  mp_n_1 (m1_n inn ps_n_1 vdd) sg13_lv_pmos w=40u l=0.5u ng=6
  mn_n_1 (m1_n inn ns_n_1 vss) sg13_lv_nmos w=20u l=0.5u ng=6
  mnc_n_1 (ns_n_1 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=6
  mpc_n_2 (ps_n_2 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=1
  mp_n_2 (m2_n m1_n ps_n_2 vdd) sg13_lv_pmos w=40u l=0.5u ng=1
  mn_n_2 (m2_n m1_n ns_n_2 vss) sg13_lv_nmos w=20u l=0.5u ng=1
  mnc_n_2 (ns_n_2 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=1
  mpc_n_3 (ps_n_3 nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=1
  mp_n_3 (outn m2_n ps_n_3 vdd) sg13_lv_pmos w=40u l=0.5u ng=1
  mn_n_3 (outn m2_n ns_n_3 vss) sg13_lv_nmos w=20u l=0.5u ng=1
  mnc_n_3 (ns_n_3 nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=1
  cm_n (outn m2_n) capacitor c=8p
  inv0p (gain0b gain0 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv0n (gain0b gain0 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  inv1p (gain1b gain1 vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1
  inv1n (gain1b gain1 vss vss) sg13_lv_nmos w=1u l=0.13u ng=1
  na00p1 (n00 gain0b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na00p2 (n00 gain1b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na00n1 (n00 gain0b mid00 vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na00n2 (mid00 gain1b vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i00p (en00 n00 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i00n (en00 n00 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i00bp (en00b en00 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i00bn (en00b en00 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na01p1 (n01 gain0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na01p2 (n01 gain1b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na01n1 (n01 gain0 mid01 vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na01n2 (mid01 gain1b vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i01p (en01 n01 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i01n (en01 n01 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i01bp (en01b en01 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i01bn (en01b en01 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na10p1 (n10 gain0b vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na10p2 (n10 gain1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na10n1 (n10 gain0b mid10 vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na10n2 (mid10 gain1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i10p (en10 n10 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i10n (en10 n10 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i10bp (en10b en10 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i10bn (en10b en10 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na11p1 (n11 gain0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na11p2 (n11 gain1 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  na11n1 (n11 gain0 mid11 vss) sg13_lv_nmos w=2u l=0.13u ng=1
  na11n2 (mid11 gain1 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i11p (en11 n11 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i11n (en11 n11 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  i11bp (en11b en11 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  i11bn (en11b en11 vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  r0p (outp n0p) resistor r=4000 noisy=1
  r0n (outn n0n) resistor r=4000 noisy=1
  c0p (outp m0p) capacitor c=66.31p
  c0n (outn m0n) capacitor c=66.31p
  r6p (outp n6p) resistor r=2000 noisy=1
  r6n (outn n6n) resistor r=2000 noisy=1
  c6p (outp m6p) capacitor c=132.6p
  c6n (outn m6n) capacitor c=132.6p
  r12p (outp n12p) resistor r=1000 noisy=1
  r12n (outn n12n) resistor r=1000 noisy=1
  c12p (outp m12p) capacitor c=265.3p
  c12n (outn m12n) capacitor c=265.3p
  r24p (outp n24p) resistor r=380 noisy=1
  r24n (outn n24n) resistor r=380 noisy=1
  c24p (outp m24p) capacitor c=698p
  c24n (outn m24n) capacitor c=698p
  msw0rpn (n0p en00 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw0rpp (n0p en00b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw0rnn (n0n en00 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw0rnp (n0n en00b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw0cpn (m0p en00 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw0cpp (m0p en00b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw0cnn (m0n en00 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw0cnp (m0n en00b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw6rpn (n6p en01 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw6rpp (n6p en01b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw6rnn (n6n en01 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw6rnp (n6n en01b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw6cpn (m6p en01 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw6cpp (m6p en01b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw6cnn (m6n en01 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw6cnp (m6n en01b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw12rpn (n12p en10 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw12rpp (n12p en10b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw12rnn (n12n en10 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw12rnp (n12n en10b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw12cpn (m12p en10 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw12cpp (m12p en10b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw12cnn (m12n en10 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw12cnp (m12n en10b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw24rpn (n24p en11 inp vss) sg13_lv_nmos w=200u l=0.13u ng=20
  msw24rpp (n24p en11b inp vdd) sg13_lv_pmos w=200u l=0.13u ng=20
  msw24rnn (n24n en11 inn vss) sg13_lv_nmos w=200u l=0.13u ng=20
  msw24rnp (n24n en11b inn vdd) sg13_lv_pmos w=200u l=0.13u ng=20
  msw24cpn (m24p en11 inp vss) sg13_lv_nmos w=200u l=0.13u ng=20
  msw24cpp (m24p en11b inp vdd) sg13_lv_pmos w=200u l=0.13u ng=20
  msw24cnn (m24n en11 inn vss) sg13_lv_nmos w=200u l=0.13u ng=20
  msw24cnp (m24n en11b inn vdd) sg13_lv_pmos w=200u l=0.13u ng=20
ends

// rx_aaf — 2× real-pole passive RC (fc≈0.8 MHz, low-R P3.4d)
subckt rx_aaf (inp inn outp outn vdd vss)
  rs1p (inp n1p) resistor r=2000 noisy=1
  rs1n (inn n1n) resistor r=2000 noisy=1
  c1p (n1p vss) capacitor c=99.47p
  c1n (n1n vss) capacitor c=99.47p
  rs2p (n1p outp) resistor r=2000 noisy=1
  rs2n (n1n outn) resistor r=2000 noisy=1
  c2p (outp vss) capacitor c=99.47p
  c2n (outn vss) capacitor c=99.47p
ends

// rx_tia_aaf — P3.7d starved3 + AAF2
subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)

  xtia (inp inn tp tn vdd vss gain0 gain1) rx_tia_core
  xaaf (tp tn outp outn vdd vss) rx_aaf
ends

