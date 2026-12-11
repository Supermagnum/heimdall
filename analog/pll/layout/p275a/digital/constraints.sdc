# Area-run constraints for pll_dig.
# Every primary clock uses CLOCK_PERIOD (27.778 ns, the phase1l 36 MHz reference).
# fin (MMD prescaler, up to 2.2 GHz in the RTL) and f1 (band-cal counter) are not
# timing-closed at that rate; the period is relaxed so the resizer does not inflate area.
set clock_port div_clk
if { [info exists ::env(CLOCK_PORT)] } {
    set port_count [llength $::env(CLOCK_PORT)]
    if { $port_count > "0" } {
        set ::clock_port [lindex $::env(CLOCK_PORT) 0]
    }
}
set per $::env(CLOCK_PERIOD)

create_clock [get_ports $clock_port] -name $clock_port -period $per
foreach spec {fin clk_su clk_sd clk_cal f1} {
    if {$spec ne $clock_port} {
        create_clock [get_ports $spec] -name $spec -period $per
    }
}

set_clock_groups -asynchronous \
    -group [get_clocks $clock_port] \
    -group [get_clocks fin] \
    -group [get_clocks clk_su] \
    -group [get_clocks clk_sd] \
    -group [get_clocks clk_cal] \
    -group [get_clocks f1]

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
foreach pname {div_clk fin clk_su clk_sd clk_cal f1} {
    set p [get_ports $pname]
    set idx [lsearch $all_inputs_wo_clk $p]
    if {$idx >= 0} {
        set all_inputs_wo_clk [lreplace $all_inputs_wo_clk $idx $idx]
    }
}

set_input_delay $input_delay_value -clock [get_clocks $clock_port] $all_inputs_wo_clk
set_output_delay $output_delay_value -clock [get_clocks $clock_port] [all_outputs]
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
    [get_ports {div_clk fin clk_su clk_sd clk_cal f1}]

set cap_load [expr $::env(OUTPUT_CAP_LOAD) / 1000.0]
set_load $cap_load [all_outputs]
set_clock_uncertainty -setup $::env(CLOCK_UNCERTAINTY_CONSTRAINT) [all_clocks]
set_clock_uncertainty -hold 0.05 [all_clocks]
set_clock_transition $::env(CLOCK_TRANSITION_CONSTRAINT) [all_clocks]
set_timing_derate -early [expr 1-[expr $::env(TIME_DERATING_CONSTRAINT) / 100.0]]
set_timing_derate -late [expr 1+[expr $::env(TIME_DERATING_CONSTRAINT) / 100.0]]
set_propagated_clock [all_clocks]
