"""Map ORR 3114a's wide response to named entities at explicit reporting levels."""

import json

# Keys are ORR's source identifiers. Labels match the other tables where possible.
ENTITIES = {
    "national_great_britain": ("national", "Great Britain"),
    "national_england_and_wales": ("geography", "England and Wales"),
    "national_scotland": ("geography", "Scotland"),
    "sector_london_and_south_east": ("sector", "London and South East"),
    "sector_long_distance": ("sector", "Long distance"),
    "sector_regional_and_scotland": ("sector", "Regional and Scotland"),
    "franchised_avanti_west_coast": ("operator", "Avanti West Coast"),
    "franchised_c2c": ("operator", "c2c"),
    "franchised_caledonian_sleeper": ("operator", "Caledonian Sleeper"),
    "franchised_chiltern_railways": ("operator", "Chiltern Railways"),
    "franchised_crosscountry": ("operator", "CrossCountry"),
    "franchised_east_midlands_railway": ("operator", "East Midlands Railway"),
    "franchised_elizabeth_line": ("operator", "Elizabeth line"),
    "franchised_great_western_railway": ("operator", "Great Western Railway"),
    "franchised_greater_anglia": ("operator", "Greater Anglia"),
    "franchised_greater_thameslink_railway": ("operator", "Greater Thameslink Railway"),
    "franchised_london_north_eastern_railway": ("operator", "London North Eastern Railway"),
    "franchised_london_overground": ("operator", "London Overground"),
    "franchised_merseyrail": ("operator", "Merseyrail"),
    "franchised_northern_trains": ("operator", "Northern Trains"),
    "franchised_scotrail": ("operator", "ScotRail"),
    "franchised_south_western_railway": ("operator", "South Western Railway"),
    "franchised_southeastern": ("operator", "Southeastern"),
    "franchised_tfw_rail": ("operator", "TfW Rail"),
    "franchised_transpennine_express": ("operator", "TransPennine Express"),
    "franchised_west_midlands_trains": ("operator", "West Midlands Trains"),
    "open_access_grand_central": ("operator", "Grand Central"),
    "open_access_heathrow_express": ("operator", "Heathrow Express"),
    "open_access_hull_trains": ("operator", "Hull Trains"),
    "open_access_lumo_east_coast": ("operator", "Lumo (East Coast)"),
    "open_access_lumo_west_coast": ("operator", "Lumo (West Coast)"),
}


def observations(payload):
    rows = json.loads(payload)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of PPM periods")
    columns = {"time_period", *ENTITIES}
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != columns:
            raise ValueError("PPM columns changed; review the ORR entity mapping")
        period = row["time_period"]
        if not isinstance(period, str) or period in seen:
            raise ValueError(f"Invalid or repeated PPM period: {period!r}")
        seen.add(period)
        for column, (level, entity) in ENTITIES.items():
            yield period, level, entity, row[column]
