import google_sheets

# Get all properties
properties_data = google_sheets.get_properties_data()

print(f"Total properties: {len(properties_data)}")
print(f"\nFirst 5 properties:")
for i, prop in enumerate(properties_data[:5]):
    print(f"\nProperty {i+1}:")
    print(f"  Length: {len(prop)}")
    if len(prop) > 11:
        print(f"  Property ID (0): {prop[0]}")
        print(f"  Unit Status (10): '{prop[10]}'")
        print(f"  Occupancy Status (11): '{prop[11]}'")
        print(f"  Unit Status lower: '{str(prop[10]).strip().lower()}'")
        print(f"  Occupancy Status lower: '{str(prop[11]).strip().lower()}'")
    else:
        print(f"  Too short: {prop}")

# Count Rentable & Vacant
rentable_vacant = 0
for prop in properties_data:
    if len(prop) > 11:
        unit_status = str(prop[10]).strip().lower()
        occupancy_status = str(prop[11]).strip().lower()
        if unit_status == 'rentable' and occupancy_status == 'vacant':
            rentable_vacant += 1

print(f"\nTotal Rentable & Vacant properties: {rentable_vacant}")

# Show all unique values for Unit Status and Occupancy Status
unit_statuses = set()
occupancy_statuses = set()
for prop in properties_data:
    if len(prop) > 11:
        unit_statuses.add(str(prop[10]).strip().lower())
        occupancy_statuses.add(str(prop[11]).strip().lower())

print(f"\nUnique Unit Status values: {unit_statuses}")
print(f"Unique Occupancy Status values: {occupancy_statuses}")
