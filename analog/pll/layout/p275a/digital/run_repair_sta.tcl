# OpenROAD setup repair for one gate-level counter.
# Usage: openroad -exit run_repair_sta.tcl -log doesn't take args;
# the shell sets TOP, NL, SDC, RPT via environment by rewriting this file.
set tech_lef /foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef
set cell_lef /foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_stdcell.lef
set lib /foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_slow_1p08V_125C.lib

read_lef $tech_lef
read_lef $cell_lef
read_liberty $lib
read_verilog $::env(NL)
link_design $::env(TOP)
read_sdc $::env(SDC)
initialize_floorplan -die_area {0 0 160 160} -core_area {10 12 150 148} -site CoreSite
make_tracks
place_pins -hor_layers Metal3 -ver_layers Metal2
global_placement
set_wire_rc -signal -resistance 1e-4 -capacitance 2e-4
set_wire_rc -clock -resistance 5e-5 -capacitance 2e-4
estimate_parasitics -placement
repair_timing -setup
repair_timing -hold
estimate_parasitics -placement
puts "WNS_MAX [worst_slack -max]"
puts "WNS_MIN [worst_slack -min]"
report_checks -path_delay max -digits 4 -group_path_count 4 > $::env(RPT)
report_checks -path_delay min -digits 4 -group_path_count 4 >> $::env(RPT)
puts "REPAIR_DONE"
