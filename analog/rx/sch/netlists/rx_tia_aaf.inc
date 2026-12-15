// rx_tia_core — pseudo-diff inverter TIA, switched Rf/Cf PGA
subckt rx_tia_core (inp inn outp outn vdd vss gain0 gain1)
  mp_p (outp inp vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=4
  mn_p (outp inp vss vss) sg13_lv_nmos w=20u l=0.5u ng=4
  mp_n (outn inn vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=4
  mn_n (outn inn vss vss) sg13_lv_nmos w=20u l=0.5u ng=4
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
  r0p (outp n0p) resistor r=2000
  r0n (outn n0n) resistor r=2000
  c0p (outp m0p) capacitor c=0.25p
  c0n (outn m0n) capacitor c=0.25p
  r6p (outp n6p) resistor r=1000
  r6n (outn n6n) resistor r=1000
  c6p (outp m6p) capacitor c=0.5p
  c6n (outn m6n) capacitor c=0.5p
  r12p (outp n12p) resistor r=650
  r12n (outn n12n) resistor r=650
  c12p (outp m12p) capacitor c=0.769p
  c12n (outn m12n) capacitor c=0.769p
  r24p (outp n24p) resistor r=300
  r24n (outn n24n) resistor r=300
  c24p (outp m24p) capacitor c=1.667p
  c24n (outn m24n) capacitor c=1.667p
  msw0rpn (n0p en00 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw0rpp (n0p en00b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw0rnn (n0n en00 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw0rnp (n0n en00b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw0cpn (m0p en00 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw0cpp (m0p en00b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw0cnn (m0n en00 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw0cnp (m0n en00b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw6rpn (n6p en01 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw6rpp (n6p en01b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw6rnn (n6n en01 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw6rnp (n6n en01b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw6cpn (m6p en01 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw6cpp (m6p en01b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw6cnn (m6n en01 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw6cnp (m6n en01b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw12rpn (n12p en10 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw12rpp (n12p en10b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw12rnn (n12n en10 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw12rnp (n12n en10b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw12cpn (m12p en10 inp vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw12cpp (m12p en10b inp vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw12cnn (m12n en10 inn vss) sg13_lv_nmos w=80u l=0.13u ng=8
  msw12cnp (m12n en10b inn vdd) sg13_lv_pmos w=80u l=0.13u ng=8
  msw24rpn (n24p en11 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw24rpp (n24p en11b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw24rnn (n24n en11 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw24rnp (n24n en11b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw24cpn (m24p en11 inp vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw24cpp (m24p en11b inp vdd) sg13_lv_pmos w=120u l=0.13u ng=12
  msw24cnn (m24n en11 inn vss) sg13_lv_nmos w=120u l=0.13u ng=12
  msw24cnp (m24n en11b inn vdd) sg13_lv_pmos w=120u l=0.13u ng=12
ends

// rx_aaf3 — 3× real-pole passive RC AAF (fc≈0.8 MHz)
subckt rx_aaf3 (inp inn outp outn vdd vss)
  rs1p (inp n1p) resistor r=200k
  rs1n (inn n1n) resistor r=200k
  c1p (n1p vss) capacitor c=1p
  c1n (n1n vss) capacitor c=1p
  rs2p (n1p n2p) resistor r=200k
  rs2n (n1n n2n) resistor r=200k
  c2p (n2p vss) capacitor c=1p
  c2n (n2n vss) capacitor c=1p
  rs3p (n2p outp) resistor r=200k
  rs3n (n2n outn) resistor r=200k
  c3p (outp vss) capacitor c=1p
  c3n (outn vss) capacitor c=1p
ends

// rx_tia_aaf — switched-Rf inverter TIA + passive AAF3
subckt rx_tia_aaf (inp inn outp outn vdd vss gain0 gain1)
  xtia (inp inn tp tn vdd vss gain0 gain1) rx_tia_core
  xaaf (tp tn outp outn vdd vss) rx_aaf3
ends

