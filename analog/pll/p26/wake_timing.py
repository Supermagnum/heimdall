"""Wake / bias-bypass / D22 amp-cal / VR_LO ramp timing shared by AFE sequencer RTL and P2.6 decks.

Keep equal to parameters in `rtl/afe/afe_seq.sv` and `rtl/afe/bandcal.sv`.
Counts are in reference-clock cycles (32 or 36 MHz). Absolute times use 36 MHz.
"""

F_REF_NOM = 36e6

# ≥ 6–7 τ of the tail bias RC when bypassed; spec minimum 0.4 µs.
# 36 cycles = 1.00 µs at 36 MHz (1.12 µs at 32 MHz).
BYPASS_CYCLES = 36
T_BYPASS = BYPASS_CYCLES / F_REF_NOM

# VR_LO reference-RC bypass (CMOS TG across Rref); same 36 cycles = 1.00 µs @ 36 MHz.
# Without bypass, Rref·Cref = 1 MΩ×50 pF → τ=50 µs (too slow for wake).
REF_BYPASS_CYCLES = 36
T_REF_BYPASS = REF_BYPASS_CYCLES / F_REF_NOM

# D15: start of stepped LO-current ramp after the bias bypass has opened.
LODIV_DELAY_CYCLES = 48
T_LODIV = LODIV_DELAY_CYCLES / F_REF_NOM

# VR_LO soft current ramp (sequencer-stepped, PVT-independent wall clock).
# 16 steps × 54 cycles = 864 cycles = 24.0 µs at 36 MHz (≥ 20 µs; 27.0 µs at 32 MHz).
RAMP_STEPS = 16
RAMP_CYCLES = 864
T_RAMP = RAMP_CYCLES / F_REF_NOM

# D22 amplitude SAR settle per bit (bypass closed); matches bandcal.AMP_SETTLE.
AMP_SETTLE_CYCLES = 36
AMP_BITS = 5
AMP_PHASES = 2  # pre-band + touch-up
AMP_CAL_CYCLES = AMP_PHASES * AMP_BITS * AMP_SETTLE_CYCLES  # 360
T_AMP_CAL = AMP_CAL_CYCLES / F_REF_NOM  # 10.00 µs at 36 MHz

# D20 band calibration (nearest-code): 1398 cycles = 38.83 µs at 36 MHz
BAND_CAL_CYCLES = 1398
T_BAND_CAL = BAND_CAL_CYCLES / F_REF_NOM

# Amp SAR can overlap the ramp; band SAR waits for lodiv_ramp_done.
# Worst: ramp starts at T_LODIV and finishes at T_LODIV+T_RAMP; amp ends at
# ~T_BYPASS + T_AMP_CAL/2 (pre-band only 5×36 = 180 cycles ≈ 5.0 µs after cal start).
# Extra wait before band ≈ max(0, T_RAMP − T_AMP_PRE).
T_AMP_PRE = (AMP_BITS * AMP_SETTLE_CYCLES) / F_REF_NOM  # 5.00 µs
T_RAMP_WAIT_EXTRA = max(0.0, T_RAMP - T_AMP_PRE)  # ≈ 19.0 µs if cal starts with ramp

# Combined cal while en_vco_tail_bp asserted
T_CAL_TOTAL = T_BAND_CAL + T_AMP_CAL + T_RAMP_WAIT_EXTRA  # ≈ 67.8 µs

# Prior wake without ramp wait: 109–130 µs. With ramp-wait extra ≈ +19 µs → 128–149 µs ≤ 150.
T_WAKE_MIN = 99e-6 + T_AMP_CAL + T_RAMP_WAIT_EXTRA
T_WAKE_MAX = 120e-6 + T_AMP_CAL + T_RAMP_WAIT_EXTRA
T_WAKE_LIMIT = 150e-6
