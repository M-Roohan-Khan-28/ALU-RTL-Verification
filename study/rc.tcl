read_db routed.odb
extract_parasitics -ext_model_file $::env(P)/../../libs.tech/openlane/rules.openrcx.sky130A.nom.magic
write_spef routed.spef
puts "RC_SAVED"
exit
