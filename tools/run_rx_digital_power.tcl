# OpenROAD static power for a signed-off digital island (P3.0c).
# Env: ODB SPEF SDC LIB OUT_TXT CORNER DESIGN MODE
# MODE = rx (default) | default_activity

if {![info exists ::env(ODB)]} { error "ODB required" }
if {![info exists ::env(LIB)]} { error "LIB required" }
if {![info exists ::env(OUT_TXT)]} { error "OUT_TXT required" }

set mode rx
if {[info exists ::env(MODE)]} { set mode $::env(MODE) }

read_db $::env(ODB)
read_liberty $::env(LIB)

if {[info exists ::env(SPEF)] && $::env(SPEF) ne ""} {
  read_spef $::env(SPEF)
}
if {[info exists ::env(SDC)] && $::env(SDC) ne ""} {
  # Fallbacks for LibreLane env vars referenced by some SDCs.
  if {![info exists ::env(IO_DELAY_CONSTRAINT)]} { set ::env(IO_DELAY_CONSTRAINT) 20 }
  if {![info exists ::env(MAX_FANOUT_CONSTRAINT)]} { set ::env(MAX_FANOUT_CONSTRAINT) 10 }
  if {![info exists ::env(OUTPUT_CAP_LOAD)]} { set ::env(OUTPUT_CAP_LOAD) 33.5 }
  if {![info exists ::env(CLOCK_UNCERTAINTY_CONSTRAINT)]} { set ::env(CLOCK_UNCERTAINTY_CONSTRAINT) 0.25 }
  if {![info exists ::env(CLOCK_TRANSITION_CONSTRAINT)]} { set ::env(CLOCK_TRANSITION_CONSTRAINT) 0.15 }
  if {![info exists ::env(TIME_DERATING_CONSTRAINT)]} { set ::env(TIME_DERATING_CONSTRAINT) 5 }
  if {![info exists ::env(SYNTH_DRIVING_CELL)]} {
    # keep
  } else {
    set ::env(SYNTH_DRIVING_CELL) "sg13g2_buf_8/A"
  }
  if {![info exists ::env(CLOCK_PERIOD)]} { set ::env(CLOCK_PERIOD) 27.778 }
  source $::env(SDC)
}

# Propagate clocks for parasitics-aware switching where SPEF exists.
catch { set_propagated_clock [all_clocks] }

if {$mode eq "rx"} {
  # RX / lock mode: clocks free-running; data activity moderate on the
  # reference domain; f2 counter active (run). Bandcal start idle.
  # Activity is transitions per cycle of the named -clock.
  set_power_activity -global -activity 0.12 -duty 0.5
  set_power_activity -input -activity 0.05 -duty 0.5

  # Static enables / modes (no toggles).
  foreach p {rst_n run en_mash en_dither en_lock p3 load amp_manual lodiv_ramp_done} {
    if {[llength [get_ports -quiet $p]] > 0} {
      set_power_activity -input_ports [get_ports $p] -activity 0.0 -duty 1.0
    }
  }
  foreach p {start amp_high} {
    if {[llength [get_ports -quiet $p]] > 0} {
      set_power_activity -input_ports [get_ports $p] -activity 0.0 -duty 0.0
    }
  }

  # Fractional-N word / bandcal cnt: occasional updates at ref rate.
  if {[llength [get_ports -quiet n_frac*]] > 0} {
    set_power_activity -input_ports [get_ports n_frac*] -activity 0.02 -duty 0.5 -clock [lindex [get_clocks *] 0]
  }
  if {[llength [get_ports -quiet n_int*]] > 0} {
    set_power_activity -input_ports [get_ports n_int*] -activity 0.0 -duty 0.5
  }
  if {[llength [get_ports -quiet cnt*]] > 0} {
    set_power_activity -input_ports [get_ports cnt*] -activity 0.0 -duty 0.0
  }

  # phase1l RX: 1-bit ADC bits toggle; 16-bit bypass idle; TX I2S quiet.
  if {[llength [get_ports -quiet adc_bit_i]] > 0} {
    set_power_activity -input_ports [get_ports adc_bit_i] -activity 0.5 -duty 0.5 -clock [get_clocks clk]
  }
  if {[llength [get_ports -quiet adc_bit_q]] > 0} {
    set_power_activity -input_ports [get_ports adc_bit_q] -activity 0.5 -duty 0.5 -clock [get_clocks clk]
  }
  if {[llength [get_ports -quiet adc_valid]] > 0} {
    set_power_activity -input_ports [get_ports adc_valid] -activity 0.0 -duty 1.0
  }
  foreach p {adc_i adc_q} {
    if {[llength [get_ports -quiet $p]] > 0} {
      set_power_activity -input_ports [get_ports $p] -activity 0.0 -duty 0.0
    }
  }
  if {[llength [get_ports -quiet din]] > 0} {
    set_power_activity -input_ports [get_ports din] -activity 0.0 -duty 0.0
  }
  if {[llength [get_ports -quiet mosi]] > 0} {
    set_power_activity -input_ports [get_ports mosi] -activity 0.01 -duty 0.5 -clock [get_clocks sclk]
  }
  # Force TX clock-gate enable low / RX gate high when hierarchy exists.
  foreach pat {*/u_g_tx/en u_g_tx/en */u_g_tx/*/D} {
    set pins [get_pins -quiet $pat]
    if {[llength $pins] > 0} {
      set_power_activity -pins $pins -activity 0.0 -duty 0.0
    }
  }
  foreach pat {*/u_g_rx/en u_g_rx/en */u_g_run/en u_g_run/en} {
    set pins [get_pins -quiet $pat]
    if {[llength $pins] > 0} {
      set_power_activity -pins $pins -activity 0.0 -duty 1.0
    }
  }
} else {
  # LibreLane-like default: input activity 0.1 / duty 0.5
  set_power_activity -input -activity 0.1 -duty 0.5
}

set corner "typ"
if {[info exists ::env(CORNER)]} { set corner $::env(CORNER) }
set design "design"
if {[info exists ::env(DESIGN)]} { set design $::env(DESIGN) }

set out $::env(OUT_TXT)
set fp [open $out w]
puts $fp "# P3.0c OpenROAD report_power — $design / $corner / mode=$mode"
puts $fp "# ODB $::env(ODB)"
if {[info exists ::env(SPEF)]} { puts $fp "# SPEF $::env(SPEF)" }
puts $fp "# LIB $::env(LIB)"
puts $fp ""
close $fp

report_power -digits 6 >> $out
report_power -format json > [string map {.txt .json} $out]

# Also print a short console summary.
report_power -digits 4
exit
