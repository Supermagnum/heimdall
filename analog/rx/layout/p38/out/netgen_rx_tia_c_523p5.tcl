set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_c_523p5_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_c_523p5_sch_netgen.spice]
lvs "$layout rx_tia_c_523p5" "$schem rx_tia_c_523p5" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_tia_c_523p5.log
