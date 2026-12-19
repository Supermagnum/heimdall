set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_p_200_0p13_20_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_p_200_0p13_20_sch_netgen.spice]
lvs "$layout rx_tia_p_200_0p13_20" "$schem rx_tia_p_200_0p13_20" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_tia_p_200_0p13_20.log
