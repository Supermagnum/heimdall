// rx_tia_core P3.7f — fixed Rf=10000 Cf=19.89p topo=fdmiller
subckt rx_tia_core (inp inn outp outn vdd vss)
  // FD Miller PMOS-in telescopic + PMOS-CS2 crossed; I≈400 µA
  rref (vdd nref) resistor r=1.875k
  mref_n (nref nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=32
  mcopy_n (nbias_p nref vss vss) sg13_lv_nmos w=20u l=1.0u ng=32
  mref_p (nbias_p nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=32
  mptail (ptail nbias_p vdd vdd) sg13_lv_pmos w=40u l=1.0u ng=32
  mp_p (d1 inp ptail vdd) sg13_lv_pmos w=40u l=0.5u ng=32
  mp_n (d2 inn ptail vdd) sg13_lv_pmos w=40u l=0.5u ng=32
  mnc_p (d1 ncas s1p vss) sg13_lv_nmos w=20u l=0.5u ng=32
  mnc_n (d2 ncas s1n vss) sg13_lv_nmos w=20u l=0.5u ng=32
  mn_l1 (s1p vcmfb1 vss vss) sg13_lv_nmos w=20u l=0.5u ng=32
  mn_l2 (s1n vcmfb1 vss vss) sg13_lv_nmos w=20u l=0.5u ng=32
  rcas_h (vdd ncas) resistor r=30k
  rcas_l (ncas vss) resistor r=40k
  mp2_p (outp d2 vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=2
  mp2_n (outn d1 vdd vdd) sg13_lv_pmos w=40u l=0.5u ng=2
  mn2_p (outp vcmfb2 vss vss) sg13_lv_nmos w=20u l=0.5u ng=2
  mn2_n (outn vcmfb2 vss vss) sg13_lv_nmos w=20u l=0.5u ng=2
  rm_p (outp cmn_p) resistor r=500
  cm_p (cmn_p d2) capacitor c=12p
  rm_n (outn cmn_n) resistor r=500
  cm_n (cmn_n d1) capacitor c=12p
  rs1_p (d1 cms1) resistor r=40k
  rs1_n (d2 cms1) resistor r=40k
  rs2_p (outp cms2) resistor r=40k
  rs2_n (outn cms2) resistor r=40k
  rdiv_h (vdd vcmref) resistor r=34k
  rdiv_l (vcmref vss) resistor r=20k
  mref_c (nbias_c nbias_c vss vss) sg13_lv_nmos w=4u l=1.0u ng=1
  rbias_c (vdd nbias_c) resistor r=60k
  mct1 (ct1 nbias_c vss vss) sg13_lv_nmos w=4u l=0.5u ng=1
  me1p (n1p cms1 ct1 vss) sg13_lv_nmos w=4u l=0.5u ng=1
  me1n (n1n vcmref ct1 vss) sg13_lv_nmos w=4u l=0.5u ng=1
  mp1d (n1p n1p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1
  mp1m (n1n n1p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1
  rcm1 (n1n vcmfb1) resistor r=1k
  cc1 (vcmfb1 vss) capacitor c=2p
  mct2 (ct2 nbias_c vss vss) sg13_lv_nmos w=4u l=0.5u ng=1
  me2p (n2p cms2 ct2 vss) sg13_lv_nmos w=4u l=0.5u ng=1
  me2n (n2n vcmref ct2 vss) sg13_lv_nmos w=4u l=0.5u ng=1
  mp2d (n2p n2p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1
  mp2m (n2n n2p vdd vdd) sg13_lv_pmos w=4u l=0.5u ng=1
  rcm2 (n2n vcmfb2) resistor r=1k
  cc2 (vcmfb2 vss) capacitor c=2p
  rfp (outp inp) resistor r=10000 noisy=1
  rfn (outn inn) resistor r=10000 noisy=1
  cfp (outp inp) capacitor c=19.89p
  cfn (outn inn) capacitor c=19.89p
ends

