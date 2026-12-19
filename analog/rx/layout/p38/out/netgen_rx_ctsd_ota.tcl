set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_ctsd_ota_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/rx_ctsd_ota_sch_netgen.spice]
lvs "$layout rx_ctsd_ota" "$schem rx_ctsd_ota" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_rx_ctsd_ota.log
