create_clock -name external -period 10.0
set_input_delay -max -clock external 1.0 [all_inputs]
set_output_delay -max -clock external 1.0 [all_outputs]
set_input_delay -min -clock external 0.0 [all_inputs]
set_output_delay -min -clock external 0.0 [all_outputs]
set_clock_uncertainty -setup -from [get_clocks external] -to [get_clocks external] 0.2
set_clock_uncertainty -hold -from [get_clocks external] -to [get_clocks external] 0.1
