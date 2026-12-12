# Map electricity generation CSV columns to database columns
GENERATION_MAPPING = {
    "Start date": "start_time",
    "End date": "end_time",
    "Biomass [MWh] Calculated resolutions": "biomass_mwh",
    "Hydropower [MWh] Calculated resolutions": "hydropower_mwh",
    "Wind offshore [MWh] Calculated resolutions": "wind_offshore_mwh",
    "Wind onshore [MWh] Calculated resolutions": "wind_onshore_mwh",
    "Photovoltaics [MWh] Calculated resolutions": "photovoltaics_mwh",
    "Other renewable [MWh] Calculated resolutions": "other_renewable_mwh",
    "Nuclear [MWh] Calculated resolutions": "nuclear_mwh",
    "Lignite [MWh] Calculated resolutions": "lignite_mwh",
    "Hard coal [MWh] Calculated resolutions": "hard_coal_mwh",
    "Fossil gas [MWh] Calculated resolutions": "fossil_gas_mwh",
    "Hydro pumped storage [MWh] Calculated resolutions": "hydro_pumped_storage_mwh",
    "Other conventional [MWh] Calculated resolutions": "other_conventional_mwh"
}


# Map day-ahead price CSV columns to database columns
PRICE_MAPPING = {
    "Start date": "start_time",
    "End date": "end_time",
    "Germany/Luxembourg [€/MWh] Calculated resolutions": "germany_luxembourg_eur_mwh",
    "∅ DE/LU neighbours [€/MWh] Calculated resolutions": "de_lu_neighbours_avg_eur_mwh",
    "Belgium [€/MWh] Calculated resolutions": "belgium_eur_mwh",
    "Denmark 1 [€/MWh] Calculated resolutions": "denmark_1_eur_mwh",
    "Denmark 2 [€/MWh] Calculated resolutions": "denmark_2_eur_mwh",
    "France [€/MWh] Calculated resolutions": "france_eur_mwh",
    "Netherlands [€/MWh] Calculated resolutions": "netherlands_eur_mwh",
    "Norway 2 [€/MWh] Calculated resolutions": "norway_2_eur_mwh",
    "Austria [€/MWh] Calculated resolutions": "austria_eur_mwh",
    "Poland [€/MWh] Calculated resolutions": "poland_eur_mwh",
    "Sweden 4 [€/MWh] Calculated resolutions": "sweden_4_eur_mwh",
    "Switzerland [€/MWh] Calculated resolutions": "switzerland_eur_mwh",
    "Czech Republic [€/MWh] Calculated resolutions": "czech_republic_eur_mwh",
    "DE/AT/LU [€/MWh] Calculated resolutions": "de_at_lu_eur_mwh",
    "Northern Italy [€/MWh] Calculated resolutions": "northern_italy_eur_mwh",
    "Slovenia [€/MWh] Calculated resolutions": "slovenia_eur_mwh",
    "Hungary [€/MWh] Calculated resolutions": "hungary_eur_mwh"
}
