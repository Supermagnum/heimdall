set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_aaf_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_aaf_sch_netgen.spice]
lvs "$layout rx_aaf" "$schem rx_aaf" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_aaf.log
