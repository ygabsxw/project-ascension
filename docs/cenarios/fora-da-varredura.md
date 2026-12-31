# Peças fora da varredura de blocos aleatórios

`audit_scenarios.py` confere os 164 NBT das 43 famílias. O jogo usa 308 NBT. Os outros 144 são 6 da Fase 17 e 138 da Fase 19.

Nenhum passa pelo sorteio antigo: `integrate_structure()` só é chamado em `tools/generate_structures.py:3322` e `:3549`. A Fase 17 (`generate_phase17_space`) e a Fase 19 (`tools/structures_p19/`) colocam cada máquina em coordenada fixa. A auditoria de cenários não cobre essas peças.

## Colocações à mão que um jogador pode estranhar

Lidas no NBT. Não foram alteradas. A decisão é de autoria, não de sorteio.

| Peça | O que há |
|---|---|
| `asteroid_mining_rig` | oxygen_distributor, drive, computer_normal, millstone, enrichment_chamber |
| `deep_space_observatory` | oxygen_distributor, solar_panel, crafting_unit, drive, computer_advanced, monitor_advanced |
| `orbital_relay_satellite` | oxygen_distributor, solar_panel, drive, computer_advanced, disk_drive |
| `p19_aether_rift_observatory` | arcane_pedestal ×9, imbuement_chamber, scribes_table, source_jar ×2, mana_pool, mana_spreader |
| `p19_aether_sky_observatory` | source_jar ×2 |
| `p19_directorate_council` | drive ×4, computer_advanced, monitor_advanced ×14 |
| `p19_end_containment` | arcane_pedestal ×4, scribes_table, computer_normal ×2 |
| `p19_link_lab` | computer_normal, monitor_normal, depot, cleaning_station, fossil_cleaner |
| `p19_nexus_automation_foundry` | crafting_unit ×2, drive ×8, energy_acceptor, inscriber, molecular_assembler ×2, pattern_provider, computer_advanced ×2, computer_normal, monitor_advanced ×3, depot ×7, mechanical_press ×2, assembler_block, foundry_block, pulverizer_block, crafting_grid, disk_drive ×8, grid, machine_casing ×12 |
| `p19_polar_seed_vault` | capacitor_lv ×2, cleaning_station, display_block, dna_extractor, dna_sequencer, dna_storage ×6, dna_synthesizer, embryonic_machine |
| `p19_sea_abyssal_lab_research` | drive, computer_advanced, oxygene_diffuser, sonar, fossil_cleaner ×2 |
| `p19_sea_icebreaker` | computer_normal ×2, monitor_normal ×2, fluid_tank ×18, ballast_tank ×6, sonar, submarine_propeller ×2, fossil_cleaner ×2, basic_energy_cube ×2, basic_fluid_tank |
| `p19_terra_deep_dish` | drive, computer_normal ×3, monitor_normal ×8, capacitor_lv ×2 |

## Todas as peças

| Peça | Equipamentos do catálogo |
|---|---|
| `asteroid_mining_rig` | oxygen_distributor, drive, computer_normal, millstone, enrichment_chamber |
| `deep_space_observatory` | oxygen_distributor, solar_panel, crafting_unit, drive, computer_advanced, monitor_advanced |
| `lunar_emergency_bunker` | energizer, oxygen_distributor, oxygen_loader, solar_panel, fuel_loader, computer_normal |
| `orbital_fuel_refinery` | cryo_freezer, fuel_refinery, oxygen_distributor, oxygen_loader, fuel_loader |
| `orbital_relay_satellite` | oxygen_distributor, solar_panel, drive, computer_advanced, disk_drive |
| `orbital_shipyard_berth` | energizer, oxygen_loader, crafting_unit, computer_advanced, metallurgic_infuser |
| `p19_aether_rift_observatory` | arcane_pedestal ×9, imbuement_chamber, scribes_table, source_jar ×2, mana_pool, mana_spreader |
| `p19_aether_sky_observatory` | source_jar ×2 |
| `p19_city_mangrove_clinic` | nenhum |
| `p19_city_rail_viaduct` | nenhum |
| `p19_city_rescue_hq` | nenhum |
| `p19_city_sports_ground` | computer_normal ×3, fluid_tank ×12, mechanical_pump, capacitor_lv ×2 |
| `p19_city_steel_mill` | computer_normal ×2 |
| `p19_city_viaduct_signal` | semaphore ×2 |
| `p19_city_viaduct_station` | nenhum |
| `p19_desert_oasis` | computer_normal ×2, fluid_tank ×14, mechanical_pump ×2 |
| `p19_directorate_containment` | capacitor_lv ×5 |
| `p19_directorate_council` | drive ×4, computer_advanced, monitor_advanced ×14 |
| `p19_directorate_site_zero` | computer_advanced, monitor_advanced ×2 |
| `p19_end_containment` | arcane_pedestal ×4, scribes_table, computer_normal ×2 |
| `p19_end_outpost` | computer_normal ×2, capacitor_lv |
| `p19_genesis_coast_labs` | computer_normal, monitor_normal ×4, capacitor_lv, dna_storage ×2, feeder ×7, fossil_cleaner ×2, basic_fluid_tank ×6 |
| `p19_genesis_safari_lodge` | computer_normal, monitor_normal, capacitor_lv, feeder ×9, basic_fluid_tank ×2 |
| `p19_genesis_secret_bunker` | computer_advanced, computer_normal, monitor_advanced ×5, monitor_normal ×2, capacitor_mv, dna_assembler, dna_digitizer, dna_processor ×2, dna_storage ×2, fossil_cleaner ×2, basic_energy_cube ×3, basic_fluid_tank ×4 |
| `p19_genesis_valley_reserve` | computer_normal, monitor_normal, capacitor_lv, basic_fluid_tank ×2 |
| `p19_genesis_valley_reserve_field` | basin, millstone, feeder ×9 |
| `p19_genesis_valley_reserve_rock` | feeder ×9 |
| `p19_genesis_valley_reserve_walk` | nenhum |
| `p19_helios_collider` | computer_normal ×7, monitor_normal, mechanical_pump ×4, coil_lv ×3, coil_mv ×3, machine_casing ×8 |
| `p19_helios_injector` | computer_normal, coil_mv ×5 |
| `p19_helios_ring` | nenhum |
| `p19_helios_thermal_plant` | encased_fan, fluid_tank ×3, flywheel, gearbox, capacitor_lv ×2, capacitor_mv ×3 |
| `p19_helios_thermal_plant_coal` | chute ×4, gearbox, buffer ×4 |
| `p19_helios_thermal_plant_tower` | mechanical_pump |
| `p19_helios_wind_ridge` | computer_normal ×2, capacitor_lv ×3, capacitor_mv ×6 |
| `p19_industry_oil_rail_terminal` | computer_normal, depot, gearbox ×3, mechanical_press, oil_barrel ×4, buffer, semaphore ×2, steel_distillation_controller |
| `p19_industry_quarry` | chute ×2, encased_fan, gearbox, mechanical_pump, millstone ×2 |
| `p19_industry_recycling_yard` | computer_normal ×3, basin, depot, mechanical_press, millstone, capacitor_lv ×3 |
| `p19_link_beacon` | depot, gearbox |
| `p19_link_coast` | depot ×2 |
| `p19_link_dish` | computer_normal, depot |
| `p19_link_dock` | depot, mechanical_pump |
| `p19_link_farm` | depot ×2 |
| `p19_link_genesis` | depot ×2 |
| `p19_link_industrial` | depot ×2 |
| `p19_link_lab` | computer_normal, monitor_normal, depot, cleaning_station, fossil_cleaner |
| `p19_link_mill` | depot, millstone |
| `p19_link_pad` | depot, encased_fan |
| `p19_link_power` | depot, heat_generator |
| `p19_link_reserve` | depot, feeder |
| `p19_link_rural` | depot ×2 |
| `p19_link_school` | computer_normal, depot |
| `p19_link_science` | depot ×2 |
| `p19_link_silo` | depot, millstone |
| `p19_link_town` | depot ×2 |
| `p19_link_works` | depot, crusher |
| `p19_link_yard` | depot, gearbox |
| `p19_nether_basalt_relay` | computer_normal ×3, capacitor_lv ×2 |
| `p19_nether_geothermal` | computer_normal, fluid_tank ×36, flywheel, capacitor_lv ×3 |
| `p19_nexus_archive_library` | computer_normal ×8, fluid_tank ×12, mechanical_pump, capacitor_lv ×3 |
| `p19_nexus_automation_foundry` | crafting_unit ×2, drive ×8, energy_acceptor, inscriber, molecular_assembler ×2, pattern_provider, computer_advanced ×2, computer_normal, monitor_advanced ×3, depot ×7, mechanical_press ×2, assembler_block, foundry_block, pulverizer_block, crafting_grid, disk_drive ×8, grid, machine_casing ×12 |
| `p19_polar_seed_vault` | capacitor_lv ×2, cleaning_station, display_block, dna_extractor, dna_sequencer, dna_storage ×6, dna_synthesizer, embryonic_machine |
| `p19_sea_abyssal_lab` | computer_normal, sonar, air_compressor |
| `p19_sea_abyssal_lab_dock` | computer_normal, mechanical_press, ballast_tank ×2, pump_controller, sonar, submarine_propeller, energized_smelter, docking_connector |
| `p19_sea_abyssal_lab_dorm` | nenhum |
| `p19_sea_abyssal_lab_power` | fluid_tank ×6, mechanical_pump ×2, oxygene_diffuser, pump_controller, capacitor_lv ×3, radiator ×35, basic_chemical_tank ×3, basic_energy_cube ×3, heat_generator ×3 |
| `p19_sea_abyssal_lab_research` | drive, computer_advanced, oxygene_diffuser, sonar, fossil_cleaner ×2 |
| `p19_sea_abyssal_ruins` | sonar, basic_fluid_tank ×2, air_compressor |
| `p19_sea_dome_settlement` | monitor_normal ×3, sonar, basic_fluid_tank, air_compressor |
| `p19_sea_dome_settlement_farm` | basin, depot, mechanical_mixer, mechanical_press, millstone, basic_fluid_tank |
| `p19_sea_dome_settlement_homes` | nenhum |
| `p19_sea_dome_settlement_market` | submarine_propeller |
| `p19_sea_icebreaker` | computer_normal ×2, monitor_normal ×2, fluid_tank ×18, ballast_tank ×6, sonar, submarine_propeller ×2, fossil_cleaner ×2, basic_energy_cube ×2, basic_fluid_tank |
| `p19_sea_marina` | computer_normal, fluid_tank ×5, mechanical_pump, buoy ×4 |
| `p19_sea_nodule_mine` | computer_normal, basin, depot, mechanical_pump ×2, millstone, oxygene_diffuser, sonar, air_compressor |
| `p19_sea_passenger_ferry` | sonar, basic_fluid_tank ×2 |
| `p19_sea_reef_station` | computer_normal, fluid_tank ×2, mechanical_pump |
| `p19_sea_shipyard` | computer_normal, depot ×2, gearbox ×3, mechanical_press ×2, capacitor_mv, basic_fluid_tank ×2 |
| `p19_sea_tanker_wreck` | computer_normal, monitor_normal, fluid_tank ×8, mechanical_pump ×3, capacitor_lv ×2 |
| `p19_small_diver_cache` | basic_fluid_tank ×2, air_compressor |
| `p19_small_diver_cache_b` | basic_fluid_tank |
| `p19_small_diver_cache_c` | sonar, submarine_propeller |
| `p19_small_downed_aircraft` | altitude_sensor |
| `p19_small_downed_aircraft_b` | altitude_sensor |
| `p19_small_downed_aircraft_c` | altitude_sensor |
| `p19_small_fishing_pier` | buoy |
| `p19_small_fishing_pier_b` | nenhum |
| `p19_small_fishing_pier_c` | nenhum |
| `p19_small_genesis_hide` | nenhum |
| `p19_small_genesis_hide_b` | nenhum |
| `p19_small_genesis_hide_c` | nenhum |
| `p19_small_prospect_mine` | depot |
| `p19_small_prospect_mine_b` | computer_normal, depot, millstone, capacitor_lv |
| `p19_small_prospect_mine_c` | computer_normal, fluid_tank ×2, mechanical_pump |
| `p19_small_radio_hut` | computer_normal, capacitor_lv ×2 |
| `p19_small_radio_hut_b` | computer_normal, capacitor_lv |
| `p19_small_radio_hut_c` | computer_normal ×2, capacitor_lv ×2 |
| `p19_small_rail_halt` | track_station |
| `p19_small_rail_halt_b` | chute ×4, track_signal, buffer ×4 |
| `p19_small_rail_halt_c` | chute, fluid_tank, mechanical_pump |
| `p19_small_ranger_post` | computer_normal, capacitor_lv |
| `p19_small_ranger_post_b` | computer_normal, capacitor_lv |
| `p19_small_ranger_post_c` | computer_normal, capacitor_lv |
| `p19_small_sea_marker` | basic_fluid_tank |
| `p19_small_sea_marker_b` | basic_fluid_tank |
| `p19_small_sea_marker_c` | sonar, buoy |
| `p19_small_stranded_convoy` | headlight ×2, depot, mechanical_press |
| `p19_small_stranded_convoy_b` | headlight ×8 |
| `p19_small_stranded_convoy_c` | headlight ×2, fluid_tank, mechanical_pump |
| `p19_small_trail_shelter` | computer_normal, capacitor_lv |
| `p19_small_trail_shelter_b` | computer_normal, capacitor_lv |
| `p19_small_trail_shelter_c` | computer_normal, capacitor_lv |
| `p19_small_water_works` | fluid_tank ×2, mechanical_pump |
| `p19_small_water_works_b` | fluid_tank ×2, mechanical_pump |
| `p19_small_water_works_c` | computer_normal, fluid_tank ×6, mechanical_pump |
| `p19_space_europa_drill` | coal_generator, compressor, cryo_freezer, energizer, oxygen_distributor, oxygen_loader, water_pump, computer_normal ×3, monitor_normal ×6, capacitor_mv, basic_energy_cube, basic_fluid_tank |
| `p19_space_glacio_shaft` | cryo_freezer ×3, energizer, oxygen_distributor, computer_normal ×6, monitor_normal ×9, basic_energy_cube, basic_fluid_tank |
| `p19_space_io_forge` | energizer, oxygen_distributor, oxygen_loader, computer_normal, monitor_normal ×2, capacitor_mv ×3, basic_fluid_tank ×2, heat_generator, turbine_casing ×132, turbine_vent ×32 |
| `p19_space_lunar_farside` | energizer, oxygen_distributor, oxygen_loader, monitor_advanced ×3 |
| `p19_space_lunar_heritage` | oxygen_distributor, oxygen_loader, environment_detector, computer_normal |
| `p19_space_mars_crew` | energizer, oxygen_distributor, oxygen_loader, computer_normal |
| `p19_space_mars_fuel` | energizer, fuel_refinery, oxygen_distributor, water_pump, fluid_tank ×24, basic_fluid_tank ×2 |
| `p19_space_mars_hangar` | computer_normal, depot ×2 |
| `p19_space_mars_ice_mine` | oxygen_distributor, oxygen_loader, basic_fluid_tank ×2, crusher, heat_generator |
| `p19_space_mars_spaceport` | oxygen_distributor, oxygen_loader, computer_advanced, monitor_advanced ×2 |
| `p19_space_mercury_crawler` | energizer, oxygen_distributor, computer_normal ×3, monitor_normal ×4, capacitor_mv ×3 |
| `p19_space_orbit_debris` | computer_normal, monitor_normal, fluid_tank ×4 |
| `p19_space_orbit_debris_b` | computer_normal, monitor_normal ×2 |
| `p19_space_orbit_ring` | energizer, oxygen_loader, water_pump, computer_advanced, computer_normal ×2, monitor_normal ×4, depot, capacitor_mv ×2, basic_chemical_tank ×2 |
| `p19_space_orbit_solar_array` | energizer, oxygen_distributor, oxygen_loader, solar_panel ×6, computer_normal, monitor_normal ×2, capacitor_mv ×4, turbine_casing ×72, turbine_vent ×16 |
| `p19_space_phobos_outpost` | energizer, oxygen_distributor, oxygen_loader, computer_normal, monitor_normal ×2, basic_energy_cube |
| `p19_space_titan_extractor` | compressor, energizer, oxygen_distributor, oxygen_loader, basic_energy_cube, basic_fluid_tank ×3 |
| `p19_space_venus_vault` | energizer, oxygen_distributor, oxygen_loader, water_pump, basic_fluid_tank |
| `p19_survey_camp` | cutting_board |
| `p19_terra_alpine_village` | computer_normal ×2, gearbox |
| `p19_terra_alpine_village_b` | computer_normal ×2, gearbox |
| `p19_terra_deep_dish` | drive, computer_normal ×3, monitor_normal ×8, capacitor_lv ×2 |
| `p19_terra_roadside_stop` | nenhum |
| `p19_terra_rural_airfield` | computer_normal ×2, depot ×2, mechanical_press, mechanical_pump, capacitor_lv |
| `p19_terra_university` | computer_normal |
| `p19_terra_weather_station` | computer_normal, capacitor_lv ×2 |
| `p19_university_hall` | nenhum |
| `p19_university_housing` | nenhum |
| `p19_university_labs` | computer_normal ×5 |
