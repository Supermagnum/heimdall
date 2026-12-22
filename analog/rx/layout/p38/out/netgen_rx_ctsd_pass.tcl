set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_ctsd_pass_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_ctsd_pass_sch_netgen.spice]
lvs "$layout rx_ctsd_pass" "$schem rx_ctsd_pass" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_ctsd_pass.log
