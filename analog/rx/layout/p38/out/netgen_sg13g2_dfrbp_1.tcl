set layout [readnet spice /foss/designs/analog/rx/layout/p38/out/sg13g2_dfrbp_1_lay_netgen.spice]
set schem [readnet spice /foss/designs/analog/rx/layout/p38/out/sg13g2_dfrbp_1_sch_netgen.spice]
lvs "$layout sg13g2_dfrbp_1" "$schem sg13g2_dfrbp_1" /foss/pdks/ihp-sg13g2/libs.tech/netgen/ihp-sg13g2_setup.tcl /foss/designs/analog/rx/layout/p38/out/netgen_sg13g2_dfrbp_1.log
