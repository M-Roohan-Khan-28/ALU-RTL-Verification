# Research floorplan, signal routing only. No power grid or signoff.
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
global_placement -density 0.55
detailed_placement
check_placement -verbose
write_def placed.def
global_route -guide_file signals.guide
detailed_route -output_drc violations.rpt -droute_end_iter 15
write_def routed.def
write_db routed.odb
report_wire_length -detailed_route -summary
puts "ROUTER_VIOLATIONS [detailed_route_num_drvs]"
puts "SIGNAL_ROUTE_COMPLETE"
exit
