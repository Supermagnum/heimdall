# Two-port TopMetal1 line. Same stack, port direction and mesh family
# as sim/em/sg13-octagon-l2n0/palace_l2n0.py (gds2palace v0.8.2).
# Filled metals as in the tapped L2n0 run. Two samples: 3.12 and 4.20 GHz.
import os
import sys

workflow = os.environ["GDS2PALACE_WORKFLOW"]
sys.path.insert(0, workflow)
from gds2palace import *

gds_filename = sys.argv[1]
XML_filename = sys.argv[2]

preprocess_gds = True
merge_polygon_size = 0

script_path = utilities.get_script_path(__file__)
model_basename = "palace_lo_tm1_line"
sim_path = utilities.create_sim_path(script_path, model_basename, dirname="palace_model")
print("Simulation data directory:", sim_path)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

settings = {}
settings["unit"] = 1e-6
settings["margin"] = 150
settings["air_around"] = 50
settings["fstart"] = 3.12e9
settings["fstop"] = 4.20e9
settings["fstep"] = 1.08e9
settings["fdump"] = []
settings["adaptive_sweep"] = False
settings["refined_cellsize"] = float(os.environ.get("LO_CELL", "5"))
settings["cells_per_wavelength"] = 10
settings["meshsize_max"] = 70
settings["order"] = 2
settings["adaptive_mesh_iterations"] = 0
settings["filled_metals"] = True
settings["fill_factor_correction"] = True
settings["no_gui"] = True

simulation_ports = simulation_setup.all_simulation_ports()
simulation_ports.add_port(simulation_setup.simulation_port(
    portnumber=1, voltage=1, port_Z0=50, source_layernum=201,
    from_layername="SUBGND", to_layername="TopMetal1", direction="z"))
simulation_ports.add_port(simulation_setup.simulation_port(
    portnumber=2, voltage=1, port_Z0=50, source_layernum=202,
    from_layername="SUBGND", to_layername="TopMetal1", direction="z"))

materials_list, dielectrics_list, metals_list = stackup_reader.read_substrate(XML_filename)
layernumbers = metals_list.getlayernumbers()
layernumbers.extend(simulation_ports.portlayers)
allpolygons = gds_reader.read_gds(
    gds_filename, layernumbers, purposelist=[0], metals_list=metals_list,
    preprocess=preprocess_gds, merge_polygon_size=merge_polygon_size)

settings["simulation_ports"] = simulation_ports
settings["materials_list"] = materials_list
settings["dielectrics_list"] = dielectrics_list
settings["metals_list"] = metals_list
settings["layernumbers"] = layernumbers
settings["allpolygons"] = allpolygons
settings["sim_path"] = sim_path
settings["model_basename"] = model_basename

excite_ports = simulation_ports.all_active_excitations()
config_name, data_dir = simulation_setup.create_palace(excite_ports, settings)
print("CONFIG", config_name)
print("DATA_DIR", data_dir)
