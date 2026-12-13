# P3.0d — OpenROAD power from VCD (+ optional SRAM liberty).
# Env: ODB SPEF SDC LIB [LIB_SRAM] VCD [VCD_SCOPE] OUT_TXT DESIGN CORNER
#      [BEGIN_NS] [END_NS]  — integer VCD time ticks (see $timescale)

if {![info exists ::env(ODB)]} { error "ODB" }
if {![info exists ::env(LIB)]} { error "LIB" }
if {![info exists ::env(VCD)]} { error "VCD" }
if {![info exists ::env(OUT_TXT)]} { error "OUT_TXT" }

read_db $::env(ODB)
read_liberty $::env(LIB)
if {[info exists ::env(LIB_SRAM)] && $::env(LIB_SRAM) ne ""} {
  if {[catch {read_liberty $::env(LIB_SRAM)} err]} {
    puts "WARN SRAM liberty: $err"
  }
}
if {[info exists ::env(SPEF)] && $::env(SPEF) ne ""} {
  read_spef $::env(SPEF)
}
if {[info exists ::env(SDC)] && $::env(SDC) ne ""} {
  if {![info exists ::env(IO_DELAY_CONSTRAINT)]} { set ::env(IO_DELAY_CONSTRAINT) 20 }
  if {![info exists ::env(MAX_FANOUT_CONSTRAINT)]} { set ::env(MAX_FANOUT_CONSTRAINT) 10 }
  if {![info exists ::env(OUTPUT_CAP_LOAD)]} { set ::env(OUTPUT_CAP_LOAD) 33.5 }
  if {![info exists ::env(CLOCK_UNCERTAINTY_CONSTRAINT)]} { set ::env(CLOCK_UNCERTAINTY_CONSTRAINT) 0.25 }
  if {![info exists ::env(CLOCK_TRANSITION_CONSTRAINT)]} { set ::env(CLOCK_TRANSITION_CONSTRAINT) 0.15 }
  if {![info exists ::env(TIME_DERATING_CONSTRAINT)]} { set ::env(TIME_DERATING_CONSTRAINT) 5 }
  if {![info exists ::env(SYNTH_DRIVING_CELL)]} { set ::env(SYNTH_DRIVING_CELL) "sg13g2_buf_8/A" }
  if {![info exists ::env(CLOCK_PERIOD)]} { set ::env(CLOCK_PERIOD) 27.778 }
  catch { source $::env(SDC) }
}
catch { set_propagated_clock [all_clocks] }

set vcd_args {}
# Icarus dumps the DUT as the VCD root scope (= design top). OpenSTA needs
# -scope <top> so pin names match the loaded design.
if {[info exists ::env(VCD_SCOPE)] && $::env(VCD_SCOPE) ne ""} {
  lappend vcd_args -scope $::env(VCD_SCOPE)
}
if {[info exists ::env(BEGIN_NS)] && $::env(BEGIN_NS) ne ""} {
  lappend vcd_args -begin_time $::env(BEGIN_NS)
}
if {[info exists ::env(END_NS)] && $::env(END_NS) ne ""} {
  lappend vcd_args -end_time $::env(END_NS)
}
puts "read_vcd $vcd_args $::env(VCD)"
eval read_vcd $vcd_args $::env(VCD)

set out $::env(OUT_TXT)
set fp [open $out w]
puts $fp "# P3.0d OpenROAD report_power from VCD"
puts $fp "# DESIGN $::env(DESIGN) CORNER $::env(CORNER)"
puts $fp "# VCD $::env(VCD)"
puts $fp "# SCOPE $::env(VCD_SCOPE)"
puts $fp ""
close $fp

report_power -digits 6 >> $out
report_power -format json > [string map {.txt .json} $out]

# Named cells if present (SRAM).
foreach pat {u_fir.u_ram.u_ram *u_ram*} {
  set cs [get_cells -quiet $pat]
  if {[llength $cs] > 0} {
    set fp [open $out a]
    puts $fp "\n## instances $pat\n"
    close $fp
    if {[catch {report_power -instances $cs -digits 6 >> $out} err]} {
      puts "WARN report_power -instances: $err"
    }
  }
}

report_power -digits 4
exit
