set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_n_120_0p13_12_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_n_120_0p13_12_sch_netgen.spice]
lvs "$layout rx_tia_n_120_0p13_12" "$schem rx_tia_n_120_0p13_12" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_tia_n_120_0p13_12.log
