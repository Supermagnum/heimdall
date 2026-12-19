set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_core_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_tia_core_sch_netgen.spice]
lvs "$layout rx_tia_core" "$schem rx_tia_core" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_tia_core.log
