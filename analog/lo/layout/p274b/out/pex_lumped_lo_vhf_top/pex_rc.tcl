
crashbackups stop
drc off
gds read /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_vhf_top/lo_vhf_top.gds
load lo_vhf_top
select top cell
flatten lo_vhf_top_flat
load lo_vhf_top_flat
cellname delete lo_vhf_top
cellname rename lo_vhf_top_flat lo_vhf_top
select top cell
extract path /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_vhf_top
ext2spice lvs
extresist threshold 100
extresist mindelay 0
extresist minres 50
extract do resistance
extract do unique
extract all
ext2spice extresist on
ext2spice cthresh 0.01
ext2spice -p /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_vhf_top -o /foss/designs/analog/lo/layout/p274b/out/pex_lumped_lo_vhf_top/lo_vhf_top.pex.spice
quit -noprompt
