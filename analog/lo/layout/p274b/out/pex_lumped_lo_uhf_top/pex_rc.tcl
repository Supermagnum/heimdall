
crashbackups stop
drc off
gds read /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_uhf_top/lo_uhf_top.gds
load lo_uhf_top
select top cell
flatten lo_uhf_top_flat
load lo_uhf_top_flat
cellname delete lo_uhf_top
cellname rename lo_uhf_top_flat lo_uhf_top
select top cell
extract path /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_uhf_top
ext2spice lvs
extresist threshold 100
extresist mindelay 0
extresist minres 50
extract do resistance
extract do unique
extract all
ext2spice extresist on
ext2spice cthresh 0.01
ext2spice -p /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_uhf_top -o /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_uhf_top/lo_uhf_top.pex.spice
quit -noprompt
