# Exploratory ALU block. Unchanged 10 ns virtual clock and pin assumptions.
set p $::env(P)
read_lef $p/techlef/sky130_fd_sc_hd__nom.tlef
read_lef $p/lef/sky130_fd_sc_hd.lef
read_liberty $p/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog mapped.v
link_design alu
create_clock -name virtual -period 10
set_input_delay 1 -clock virtual [all_inputs]
set_output_delay 1 -clock virtual [all_outputs]
set_input_transition 0.1 [all_inputs]
set_load 0.02 [all_outputs]
initialize_floorplan -die_area {0 0 70 70} -core_area {6 6 64 64} -site unithd
make_tracks
set_wire_rc -signal -layer met2
set_routing_layers -signal met1-met4
place_pins -hor_layers met3 -ver_layers met2
tapcell -distance 13 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1
add_global_connection -net VDD -inst_pattern {.*} -pin_pattern {^(VPWR|VPB)$} -power
add_global_connection -net VSS -inst_pattern {.*} -pin_pattern {^(VGND|VNB)$} -ground
global_connect
set_voltage_domain -name CORE -power VDD -ground VSS
define_pdn_grid -name blockgrid -voltage_domains CORE -pins {met4 met5}
add_pdn_stripe -grid blockgrid -layer met1 -width 0.48 -followpins
foreach layer {met4 met5} {
    add_pdn_stripe -grid blockgrid -layer $layer -width 1.6 -spacing 1.7 -pitch 25 -offset 9
}
add_pdn_connect -grid blockgrid -layers {met1 met4}
add_pdn_connect -grid blockgrid -layers {met4 met5}
pdngen
global_placement -density 0.55
detailed_placement
check_placement -verbose
global_route -guide_file signals.guide
detailed_route -output_drc violations.rpt -droute_end_iter 15
puts "ROUTER_VIOLATIONS [detailed_route_num_drvs]"
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
global_connect
check_placement -verbose
write_def powered.def
write_db powered.odb
foreach net {VDD VSS} {
    check_power_grid -net $net -error_file $net.rpt
    puts "GRID_CHECKED $net"
}
puts POWER_ROUTE_COMPLETE
exit
