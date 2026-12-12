# Slow island. Reference-rate clocks at 27.778 ns. f2 (MMD counters) at 1/550 MHz.
set clock_port div_clk
if { [info exists ::env(CLOCK_PORT)] } {
    set port_count [llength $::env(CLOCK_PORT)]
    if { $port_count > "0" } {
        set ::clock_port [lindex $::env(CLOCK_PORT) 0]
    }
}
set per 27.778
set per_f2 1.818182

create_clock [get_ports $clock_port] -name $clock_port -period $per
foreach spec {clk_su clk_sd clk_cal} {
    if {$spec ne $clock_port} {
        create_clock [get_ports $spec] -name $spec -period $per
    }
}
create_clock [get_ports f2] -name f2 -period $per_f2

set_clock_groups -asynchronous \
    -group [get_clocks $clock_port] \
    -group [get_clocks clk_su] \
    -group [get_clocks clk_sd] \
    -group [get_clocks clk_cal] \
    -group [get_clocks f2]

set input_delay_value [expr $per * $::env(IO_DELAY_CONSTRAINT) / 100]
set output_delay_value [expr $per * $::env(IO_DELAY_CONSTRAINT) / 100]

set_max_fanout $::env(MAX_FANOUT_CONSTRAINT) [current_design]
if { [info exists ::env(MAX_TRANSITION_CONSTRAINT)] } {
    set_max_transition $::env(MAX_TRANSITION_CONSTRAINT) [current_design]
}
if { [info exists ::env(MAX_CAPACITANCE_CONSTRAINT)] } {
    set_max_capacitance $::env(MAX_CAPACITANCE_CONSTRAINT) [current_design]
}

set all_inputs_wo_clk [all_inputs]
foreach pname {div_clk f2 clk_su clk_sd clk_cal} {
    set p [get_ports $pname]
    set idx [lsearch $all_inputs_wo_clk $p]
    if {$idx >= 0} {
        set all_inputs_wo_clk [lreplace $all_inputs_wo_clk $idx $idx]
    }
}

set_input_delay $input_delay_value -clock [get_clocks $clock_port] $all_inputs_wo_clk
set_output_delay $output_delay_value -clock [get_clocks $clock_port] [all_outputs]
# mc is launched by f2 and must be valid within 0.9 ns (pll-topology section 9).
set_output_delay -clock [get_clocks f2] -max [expr $per_f2 - 0.900] [get_ports mc]
set_output_delay -clock [get_clocks f2] -min 0.0 [get_ports mc]
set_false_path -from [get_ports rst_n]

if { ![info exists ::env(SYNTH_CLK_DRIVING_CELL)] } {
    set ::env(SYNTH_CLK_DRIVING_CELL) $::env(SYNTH_DRIVING_CELL)
}
set_driving_cell \
    -lib_cell [lindex [split $::env(SYNTH_DRIVING_CELL) "/"] 0] \
    -pin [lindex [split $::env(SYNTH_DRIVING_CELL) "/"] 1] \
    $all_inputs_wo_clk
set_driving_cell \
    -lib_cell [lindex [split $::env(SYNTH_CLK_DRIVING_CELL) "/"] 0] \
    -pin [lindex [split $::env(SYNTH_CLK_DRIVING_CELL) "/"] 1] \
    [get_ports {div_clk f2 clk_su clk_sd clk_cal}]

set cap_load [expr $::env(OUTPUT_CAP_LOAD) / 1000.0]
set_load $cap_load [all_outputs]
set_clock_uncertainty -setup $::env(CLOCK_UNCERTAINTY_CONSTRAINT) [all_clocks]
set_clock_uncertainty -hold 0.05 [all_clocks]
# f2 is 550 MHz (1.818 ns). The LibreLane default setup uncertainty (~0.25 ns)
# is sized for the 36 MHz reference clocks and leaves only ~1.55 ns for logic;
# post-route WNS was −4.5 ps. Cap f2 uncertainty at 50 ps setup / 20 ps hold.
set_clock_uncertainty -setup 0.050 [get_clocks f2]
set_clock_uncertainty -hold 0.020 [get_clocks f2]
set_clock_transition $::env(CLOCK_TRANSITION_CONSTRAINT) [all_clocks]
set_timing_derate -early [expr 1-[expr $::env(TIME_DERATING_CONSTRAINT) / 100.0]]
set_timing_derate -late [expr 1+[expr $::env(TIME_DERATING_CONSTRAINT) / 100.0]]
set_propagated_clock [all_clocks]
