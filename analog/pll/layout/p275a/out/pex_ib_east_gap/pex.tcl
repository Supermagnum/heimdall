
crashbackups stop
drc off
gds read /foss/designs/analog/pll/layout/p275a/out/pex_ib_east_gap/ib_east_gap.gds
load ib_east_gap
select top cell
flatten ib_east_gap_flat
load ib_east_gap_flat
cellname delete ib_east_gap
cellname rename ib_east_gap_flat ib_east_gap
select top cell
extract path /foss/designs/analog/pll/layout/p275a/out/pex_ib_east_gap
extract do unique
extract all
ext2spice lvs
ext2spice cthresh 0
ext2spice -p /foss/designs/analog/pll/layout/p275a/out/pex_ib_east_gap -o /foss/designs/analog/pll/layout/p275a/out/pex_ib_east_gap/ib_east_gap.pex.spice
quit -noprompt
