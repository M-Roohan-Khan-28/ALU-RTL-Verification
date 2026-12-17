read_liberty $::env(LIB)
read_verilog mapped.v
link_design alu
create_clock -name virtual -period 10
set_input_delay 1 -clock virtual [all_inputs]
set_output_delay 1 -clock virtual [all_outputs]
set_input_transition 0.1 [all_inputs]
set_load 0.02 [all_outputs]
puts "PORTS [llength [all_inputs]] [llength [all_outputs]]"
check_setup -verbose
report_checks -path_delay max -group_path_count 10 -endpoint_path_count 1 -digits 4
report_worst_slack -max -digits 4
exit
