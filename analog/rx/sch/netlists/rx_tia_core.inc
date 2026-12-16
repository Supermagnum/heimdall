// rx_tia_core P3.7e — fixed Rf=4000 Cf=66.31p topo=starved3
subckt rx_tia_core (inp inn outp outn vdd vss)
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
  rfp (outp inp) resistor r=4000 noisy=1
  rfn (outn inn) resistor r=4000 noisy=1
  cfp (outp inp) capacitor c=66.31p
  cfn (outn inn) capacitor c=66.31p
ends

